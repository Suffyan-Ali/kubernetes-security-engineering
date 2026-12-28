"""Negative regression tests for the selected static security checks."""
import copy
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("manifest_check", ROOT / "scripts/check-manifests.py")
validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validator)


class ManifestRegression(unittest.TestCase):
    def setUp(self):
        doc = validator.load_documents((ROOT / "modules/06-pod-security/secure.yaml").read_text())[0]
        self.pod = copy.deepcopy(doc["spec"])

    def test_secure_baseline_passes(self):
        self.assertEqual(validator.check_pod(self.pod), [])

    def test_duplicate_security_context_is_rejected(self):
        with self.assertRaises(Exception):
            validator.load_documents("spec:\n  securityContext: {runAsNonRoot: true}\n  securityContext: {runAsNonRoot: false}\n")

    def test_container_root_override_fails(self):
        self.pod["containers"][0]["securityContext"]["runAsUser"] = 0
        self.assertTrue(validator.check_pod(self.pod))

    def test_container_unconfined_override_fails(self):
        self.pod["containers"][0]["securityContext"]["seccompProfile"] = {"type": "Unconfined"}
        self.assertTrue(validator.check_pod(self.pod))

    def test_capability_addition_fails(self):
        self.pod["containers"][0]["securityContext"]["capabilities"]["add"] = ["SYS_ADMIN"]
        self.assertTrue(validator.check_pod(self.pod))

    def test_host_path_fails(self):
        self.pod["volumes"] = [{"name": "host", "hostPath": {"path": "/tmp"}}]
        self.assertTrue(validator.check_pod(self.pod))

    def test_insecure_init_container_fails(self):
        init = copy.deepcopy(self.pod["containers"][0])
        init["name"] = "setup"
        init["securityContext"]["privileged"] = True
        self.pod["initContainers"] = [init]
        self.assertTrue(validator.check_pod(self.pod))

    def test_missing_container_baseline_fails(self):
        self.pod["containers"][0].pop("securityContext")
        self.assertTrue(validator.check_pod(self.pod))


if __name__ == "__main__":
    unittest.main()
