#!/usr/bin/env bash
# Integration tests for an ephemeral, owned kind cluster only.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PATH="$ROOT/scripts:$HOME/.local/bin:$PATH"
for tool in docker kind kubectl jq openssl python3 curl; do
  command -v "$tool" >/dev/null || { echo "Missing integration prerequisite: $tool"; exit 2; }
done
# Bootstrap refuses to overwrite an existing cluster or private state.
scripts/lab-up
trap 'kind delete cluster --name ks-lab >/dev/null 2>&1 || true' EXIT
scripts/fetch-calico
scripts/install-calico --reviewed
k apply -f modules/00-ubuntu-lab/smoke.yaml
k -n ks-smoke wait --for=condition=Ready pod/client --timeout=180s
k -n ks-smoke exec client -- id
k -n ks-smoke exec client -- nslookup kubernetes.default.svc.cluster.local
k delete namespace ks-smoke --wait=true
k apply -f modules/04-rbac/namespace.yaml
k apply -f modules/04-rbac/least-privilege.yaml
scripts/test-rbac
k apply -f modules/09-etcd-encryption/namespace.yaml
k -n ks-etcd create secret generic proof --from-literal=demo=synthetic-only
scripts/check-etcd-encryption
k apply -f modules/10-network-policy/workloads.yaml
k -n ks-network wait --for=condition=Ready pod --all --timeout=180s
k -n ks-network exec unapproved -- wget -qO- -T 5 http://web:8080
k apply -f modules/10-network-policy/default-deny.yaml
k apply -f modules/10-network-policy/dns.yaml
k apply -f modules/10-network-policy/allow-web.yaml
# Policy propagation is asynchronous. Retry the bounded verification, never weaken policy.
network_ok=false
for attempt in 1 2 3 4 5; do
  if scripts/test-network; then network_ok=true; break; fi
  sleep 2
done
$network_ok || { echo 'FAIL: NetworkPolicy tests'; exit 1; }
k apply -f modules/12-admission-policy/namespace.yaml
k apply -f modules/12-admission-policy/policy.yaml
k apply --dry-run=server -f modules/12-admission-policy/good.yaml
# VAP activation can be asynchronous; rejection must be policy-specific.
policy_ok=false
for attempt in 1 2 3 4 5; do
  if output=$(k apply --dry-run=server -f modules/12-admission-policy/negative-dry-run-only.yaml 2>&1); then
    sleep 2
  elif grep -q 'owner label required' <<< "$output"; then
    policy_ok=true
    break
  else
    echo "$output"; exit 1
  fi
done
$policy_ok || { echo 'FAIL: owner policy did not reject fixture'; exit 1; }
k apply -f modules/17-api-audit/identity.yaml
k -n ks-audit create configmap audit-probe --from-literal=sample=safe
k -n ks-audit get configmap audit-probe --as=system:serviceaccount:ks-audit:viewer -o name
if output=$(k -n ks-audit delete configmap audit-probe --as=system:serviceaccount:ks-audit:viewer 2>&1); then
  echo 'FAIL: unauthorized delete succeeded'; exit 1
fi
grep -q Forbidden <<< "$output"
audit_ok=false
for attempt in 1 2 3 4 5; do
  if scripts/audit-summary ks-audit | jq -es 'any(.[]; .verb == "delete" and .code == 403)' >/dev/null; then
    audit_ok=true; break
  fi
  sleep 2
done
$audit_ok || { echo 'FAIL: denied delete audit record missing'; exit 1; }
k apply -f modules/28-capstone/platform.yaml
k apply -f modules/28-capstone/workloads.yaml
k apply -f modules/28-capstone/network.yaml
k -n ks-capstone rollout status deployment/web --timeout=180s
capstone_ok=false
for attempt in 1 2 3 4 5; do
  if scripts/test-capstone; then capstone_ok=true; break; fi
  sleep 2
done
$capstone_ok || { echo 'FAIL: capstone tests'; exit 1; }
echo 'PASS: live kind smoke, RBAC, encrypted etcd record, NetworkPolicy, CEL admission, audit denial and capstone'
