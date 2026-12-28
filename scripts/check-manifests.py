#!/usr/bin/env python3
"""Offline training checks. Not a Kubernetes schema or live acceptance validator."""
import sys
from pathlib import Path
try:
    import yaml
except ImportError:
    raise SystemExit("Install PyYAML (Ubuntu: sudo apt install python3-yaml)")


class UniqueKeysLoader(yaml.SafeLoader):
    """Fail on duplicate mapping keys instead of silently keeping the last value."""


def unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise yaml.constructor.ConstructorError(
                "mapping", node.start_mark, f"duplicate key: {key}", key_node.start_mark)
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeysLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def load_documents(text):
    return list(yaml.load_all(text, Loader=UniqueKeysLoader))


def check_pod(spec):
    issues = []
    ps = spec.get("securityContext", {})
    if (spec.get("automountServiceAccountToken") is not False
            or ps.get("runAsNonRoot") is not True
            or ps.get("runAsUser") == 0
            or ps.get("seccompProfile", {}).get("type") != "RuntimeDefault"):
        issues.append("pod security baseline missing")
    containers = (spec.get("containers", []) + spec.get("initContainers", [])
                  + spec.get("ephemeralContainers", []))
    if not spec.get("containers"):
        issues.append("no application containers")
    for container in containers:
        sec = container.get("securityContext", {})
        if (sec.get("privileged")
                or sec.get("allowPrivilegeEscalation") is not False
                or sec.get("readOnlyRootFilesystem") is not True
                or "ALL" not in sec.get("capabilities", {}).get("drop", [])
                or sec.get("capabilities", {}).get("add")
                or sec.get("runAsUser") == 0
                or sec.get("runAsNonRoot") is False
                or sec.get("seccompProfile", {}).get("type", "RuntimeDefault") != "RuntimeDefault"):
            issues.append(f"container baseline missing or overridden: {container.get('name', '?')}")
    if (any(spec.get(x) for x in ("hostPID", "hostIPC", "hostNetwork"))
            or any("hostPath" in v for v in spec.get("volumes", []))):
        issues.append("host access requested")
    return issues


def main(root=None):
    root = root or Path(__file__).resolve().parents[1]
    paths = sorted((root / "modules").rglob("*.yaml")) + sorted((root / "cluster").glob("*.yaml"))
    issues = []
    documents = normal_pods = negative = 0
    for path in paths:
        label = str(path.relative_to(root))
        try:
            data = load_documents(path.read_text())
        except Exception as exc:
            issues.append(f"{label}: {exc}")
            continue
        for doc in data:
            documents += 1
            if not isinstance(doc, dict):
                issues.append(f"{label}: expected YAML mapping")
                continue
            # Chart values are parsed but are not Kubernetes API resources.
            if "kind" not in doc and "apiVersion" not in doc:
                continue
            if not isinstance(doc.get("kind"), str) or not isinstance(doc.get("apiVersion"), str):
                issues.append(f"{label}: missing apiVersion/kind")
                continue
            if doc["kind"] not in {"Pod", "Deployment"}:
                continue
            if "negative-dry-run-only" in path.name:
                negative += 1
                continue
            if "reference" in path.name:
                continue
            normal_pods += 1
            try:
                spec = doc["spec"] if doc["kind"] == "Pod" else doc["spec"]["template"]["spec"]
                issues.extend(f"{label}: {issue}" for issue in check_pod(spec))
            except (KeyError, TypeError, AttributeError) as exc:
                issues.append(f"{label}: malformed Pod spec: {exc}")
    # The kind config template embeds kubeadm YAML; parse both layers explicitly.
    template = root / "cluster/kind-config.yaml.template"
    if template.exists():
        try:
            config = load_documents(template.read_text())[0]
            for node in config.get("nodes", []):
                for patch in node.get("kubeadmConfigPatches", []):
                    load_documents(patch)
        except Exception as exc:
            issues.append(f"cluster/kind-config.yaml.template: {exc}")
    print(f"Parsed {len(paths)} YAML files, {documents} documents; checked {normal_pods} app Pod templates; skipped {negative} negative Pod fixtures.")
    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print("PASS: duplicate-key checks, template parse and selected security fields. Run server dry-runs and live tests separately.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
