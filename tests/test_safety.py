"""Behavioral safety regression tests. These use mocks, never a Kubernetes cluster."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TemporaryLab(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "lab"
        (self.root / "scripts").mkdir(parents=True)
        (self.root / ".private").mkdir()
        (self.root / "bin").mkdir()
        self.env = dict(os.environ)
        self.env["PATH"] = str(self.root / "bin") + os.pathsep + self.env["PATH"]
        self.env["KUBECONFIG"] = "/unrelated/production-config"
        self.env["CALL_LOG"] = str(self.root / "calls.json")
        for name in ("k", "test-network", "lab-up"):
            shutil.copy2(ROOT / "scripts" / name, self.root / "scripts" / name)
        shutil.copytree(ROOT / "cluster", self.root / "cluster")

    def tearDown(self):
        self.tmp.cleanup()

    def script(self, name, content):
        p = self.root / "bin" / name
        p.write_text(content)
        p.chmod(0o755)

    def configure(self):
        (self.root / ".private/kubeconfig").write_text("synthetic configuration\n")

    def run_script(self, name, *args):
        return subprocess.run([str(self.root / "scripts" / name), *args], env=self.env,
                              capture_output=True, text=True, timeout=15)


class WrapperGuards(TemporaryLab):
    def setUp(self):
        super().setUp()
        self.configure()
        self.script("kubectl", """#!/usr/bin/env python3
import os, sys, json
from pathlib import Path
Path(os.environ['CALL_LOG']).write_text(json.dumps({'args':sys.argv[1:], 'config':os.environ.get('KUBECONFIG')}))
print('mock kubectl')
""")

    def test_fixed_context_and_environment_ignore_production_config(self):
        p = self.run_script("k", "get", "pods", "-n", "ks-demo")
        self.assertEqual(p.returncode, 0, p.stderr)
        call = json.loads((self.root / "calls.json").read_text())
        self.assertEqual(call["args"][:2], [f"--kubeconfig={self.root}/.private/kubeconfig", "--context=kind-ks-lab"])
        self.assertEqual(call["config"], str(self.root / ".private/kubeconfig"))

    def test_connection_and_credential_overrides_rejected_without_invocation(self):
        for arg in ("--context=prod", "--server=https://example.invalid", "-shttps://example.invalid",
                    "-s", "--kubeconfig=/tmp/other", "--cluster=prod", "--token=synthetic",
                    "--client-key=/tmp/test", "--client-certificate=/tmp/test",
                    "--certificate-authority=/tmp/test", "--tls-server-name=other",
                    "--username=test", "--password=synthetic", "--insecure-skip-tls-verify"):
            with self.subTest(arg=arg):
                p = self.run_script("k", arg, "get", "pods")
                self.assertEqual(p.returncode, 2)
                self.assertNotIn("synthetic", p.stderr)
                self.assertFalse((self.root / "calls.json").exists())

    def test_empty_or_missing_namespace_rejected(self):
        for args in (("get", "pods", "-n", ""), ("get", "pods", "--namespace="),
                     ("get", "pods", "-n="), ("get", "pods", "-n"),
                     ("get", "pods", "-n", "--all-namespaces")):
            with self.subTest(args=args):
                self.assertEqual(self.run_script("k", *args).returncode, 2)
                self.assertFalse((self.root / "calls.json").exists())

    def test_kubeconfig_write_rejected_and_read_allowed(self):
        self.assertEqual(self.run_script("k", "config", "set-cluster", "prod").returncode, 2)
        self.assertEqual(self.run_script("k", "-n", "ks-test", "config", "set-cluster", "prod").returncode, 2)
        self.assertEqual(self.run_script("k", "--as", "lab-reader", "config", "set-cluster", "prod").returncode, 2)
        self.assertEqual(self.run_script("k", "get", "configmap", "config").returncode, 0)
        self.assertEqual(self.run_script("k", "config", "current-context").returncode, 0)

    def test_remote_exec_arguments_preserved(self):
        p = self.run_script("k", "exec", "client", "--", "echo", "--context=test")
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_missing_or_symlinked_config_rejected(self):
        p = self.root / ".private/kubeconfig"
        p.unlink()
        self.assertEqual(self.run_script("k", "get", "pods").returncode, 2)
        other = self.root / "other"
        other.write_text("synthetic")
        p.symlink_to(other)
        self.assertEqual(self.run_script("k", "get", "pods").returncode, 2)


class NetworkAssertions(TemporaryLab):
    def setUp(self):
        super().setUp()
        self.configure()
        self.script("kubectl", """#!/usr/bin/env python3
import os, sys
args=sys.argv[1:]
mode=os.environ.get('TEST_MODE','policy-timeout')
if 'get' in args and 'svc' in args: print('10.96.0.25')
elif 'wait' in args: print('condition met')
elif 'nslookup' in args:
    if mode=='dns-failed': sys.exit(1)
    print('10.96.0.25')
elif 'exec' in args and 'wget' in args:
    if 'approved' in args:
        if mode=='service-down': sys.exit(1)
        print('security-lab-ok')
    elif 'unapproved' in args:
        if mode=='no-policy': print('security-lab-ok')
        elif mode=='exec-error': print('error: unable to upgrade connection',file=sys.stderr); sys.exit(1)
        elif mode=='refused': print('wget: connection refused',file=sys.stderr); sys.exit(1)
        else: print('wget: download timed out',file=sys.stderr); sys.exit(1)
""")

    def test_timeout_with_healthy_approved_and_dns_paths_passes(self):
        p = self.run_script("test-network")
        self.assertEqual(p.returncode, 0, p.stdout+p.stderr)
        self.assertIn("HTTP timed out", p.stdout)

    def test_open_network_is_failure(self):
        self.env["TEST_MODE"] = "no-policy"
        p = self.run_script("test-network")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("unapproved traffic succeeded", p.stdout)

    def test_down_service_is_not_policy_success(self):
        self.env["TEST_MODE"] = "service-down"
        self.assertNotEqual(self.run_script("test-network").returncode, 0)

    def test_exec_transport_error_is_inconclusive(self):
        self.env["TEST_MODE"] = "exec-error"
        p = self.run_script("test-network")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("INCONCLUSIVE", p.stdout)

    def test_connection_refused_is_not_claimed_as_deny(self):
        self.env["TEST_MODE"] = "refused"
        p = self.run_script("test-network")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("INCONCLUSIVE", p.stdout)

    def test_dns_failure_is_not_policy_success(self):
        self.env["TEST_MODE"] = "dns-failed"
        self.assertNotEqual(self.run_script("test-network").returncode, 0)

    def test_other_namespace_is_rejected(self):
        self.assertEqual(self.run_script("test-network", "production").returncode, 2)


class BootstrapGuards(TemporaryLab):
    def setUp(self):
        super().setUp()
        for command in ("docker", "kubectl", "openssl", "curl"):
            self.script(command, "#!/usr/bin/env bash\nexit 0\n")
        self.script("kind", """#!/usr/bin/env python3
import os, sys
from pathlib import Path
args=sys.argv[1:]
if args==['version']: print('kind v0.33.0 go1.test linux/amd64')
elif args==['get','clusters']:
    if os.environ.get('KIND_LIST_FAIL')=='1': sys.exit(1)
    if os.environ.get('EXISTING_CLUSTER')=='1': print('ks-lab')
elif args[:2]==['create','cluster']:
    Path(args[args.index('--kubeconfig')+1]).write_text('synthetic test kubeconfig')
""")

    def test_existing_cluster_prevents_key_generation(self):
        self.env["EXISTING_CLUSTER"] = "1"
        p = self.run_script("lab-up")
        self.assertEqual(p.returncode, 2)
        self.assertFalse((self.root / ".private/encryption.yaml").exists())

    def test_cluster_inventory_failure_stops_bootstrap(self):
        self.env["KIND_LIST_FAIL"] = "1"
        p = self.run_script("lab-up")
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse((self.root / ".private/encryption.yaml").exists())

    def test_existing_key_is_not_overwritten(self):
        key = self.root / ".private/encryption.yaml"
        key.write_text("existing synthetic key fixture")
        p = self.run_script("lab-up")
        self.assertEqual(p.returncode, 2)
        self.assertEqual(key.read_text(), "existing synthetic key fixture")

    def test_generated_private_configuration_and_key_shape(self):
        import base64
        import yaml
        p = self.run_script("lab-up")
        self.assertEqual(p.returncode, 0, p.stdout+p.stderr)
        private = self.root / ".private"
        value = yaml.safe_load((private / "encryption.yaml").read_text())
        key = value["resources"][0]["providers"][0]["aescbc"]["keys"][0]["secret"]
        self.assertEqual(len(base64.b64decode(key,validate=True)), 32)
        for filename in ("encryption.yaml", "kubeconfig", "kind.yaml"):
            self.assertEqual((private / filename).stat().st_mode & 0o777, 0o600)
        self.assertEqual(private.stat().st_mode & 0o777, 0o700)
        rendered = (private / "kind.yaml").read_text()
        self.assertNotIn("__AUDIT_POLICY__", rendered)
        self.assertIn("127.0.0.1", rendered)
        self.assertNotIn(key, p.stdout+p.stderr)


class StaticRepositoryChecks(unittest.TestCase):
    def test_bash_syntax(self):
        for path in sorted((ROOT / "scripts").iterdir()):
            if path.is_file() and path.read_text().startswith("#!/usr/bin/env bash"):
                with self.subTest(script=path.name):
                    p = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
                    self.assertEqual(p.returncode, 0, p.stderr)

    def test_manifest_baseline(self):
        p = subprocess.run([os.sys.executable, str(ROOT / "scripts/check-manifests.py")], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout+p.stderr)


if __name__ == "__main__":
    unittest.main()
