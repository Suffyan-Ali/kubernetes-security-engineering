# 00 · Ubuntu workstation and isolated lab

**Level:** Foundation | **Suggested time:** 4 hours

## Concepts and subtopics

Kubernetes security begins before you create a cluster. Protect the workstation that owns cluster-admin credentials. Understand Ubuntu package updates, user identity, file modes, Linux kernel, container runtime, cgroups, networking and TLS. Docker Engine manages the local containers; kind runs Kubernetes nodes inside them. This is a simulation, not a production control plane or a strong boundary against hostile code. Docker daemon access is equivalent to powerful host privileges.

Use Ubuntu 22.04/24.04 LTS or a supported newer release, preferably in a disposable VM. Recommended hardware: 4 CPU cores, 12–16 GB RAM, 40 GB free disk; 8 GB may work for the core labs with optional tools stopped. Review your host routes to avoid overlap with pod CIDR 10.244.0.0/16 and service CIDR 10.96.0.0/16. Do not use company credentials, production kubeconfigs, public IP exposure or real secrets. Do not change host firewall, AppArmor or Docker daemon settings merely to make a demo work.

The reference set pins kind v0.33.0, Kubernetes v1.36.4 (node image digest), Calico v3.33.1. These are a reproducibility starting point, not an evergreen patch recommendation. Check support and advisories at the linked official sources. The lab starts with audit and encryption enabled so later modules can inspect these features without risky live API-server edits.

## Files in this module

- `smoke.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

### 1. Create your project
Install Git if needed (`sudo apt update && sudo apt install -y git`), then clone into a new empty project location:
```bash
mkdir -p "$HOME/Projects"
git clone https://github.com/Suffyan-Ali/kubernetes-security-engineering.git "$HOME/Projects/kubernetes-security-engineering"
cd "$HOME/Projects/kubernetes-security-engineering"
ls -la
find . -maxdepth 2 -type d | sort
```
If you already cloned this repository, use that working directory rather than cloning over it. Read the root README and docs/version-baseline.md before bootstrapping.

### 2. Check Ubuntu and install prerequisites
```bash
cat /etc/os-release
uname -m
free -h
df -h .
ip route
sudo apt update
sudo apt install -y ca-certificates curl git jq openssl unzip python3 python3-yaml
```
Install Docker Engine from https://docs.docker.com/engine/install/ubuntu/ (verify the vendor repository key and supported release). Follow documented post-install steps; if enabling non-root Docker access, recognize the privilege implications and log in again. Test:
```bash
docker info
docker run --rm hello-world
mkdir -p "$HOME/.local/bin"
export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"
scripts/install-client
kubectl version --client
```
Download the kind Linux binary matching your architecture from the pinned official release at https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0. Verify its upstream checksum/signature where available, rename to kind, and install it locally:
```bash
# Run in the repo; set KIND_FILE to the verified downloaded binary.
KIND_FILE="$HOME/Downloads/kind-linux-amd64" # arm64 users change this
install -m 0755 "$KIND_FILE" "$HOME/.local/bin/kind"
kind version
```
Record provenance and hashes in templates/tool-lock.tsv, then copy the filled file to evidence (never put tokens there).

### 3. Build the cluster
Review cluster/kind-config.yaml.template, cluster/audit-policy.yaml, cluster/calico-installation.yaml, cluster/versions.env, cluster/source-checksums.sha256 and the scripts. The Calico download must match the committed checksums before installation; these checksums pin bytes rather than authenticate a signer. The bootstrap creates a random encryption key and separate kubeconfig in .private with restricted permissions. Do not open or share the key.
```bash
scripts/lab-up
k get nodes
scripts/fetch-calico
less .private/calico/tigera-operator.yaml
less .private/calico/v3_projectcalico_org.yaml
cat cluster/calico-installation.yaml
scripts/install-calico --reviewed
scripts/lab-status
k wait --for=condition=Available deployment/coredns -n kube-system --timeout=300s
k get --raw='/readyz'
stat -c '%a %n' .private/kubeconfig .private/encryption.yaml
```
If version/CRD installation fails, consult the pinned Calico docs. Check the Pod CIDR and host routes before creating the cluster. Expect 2 Ready nodes, healthy CoreDNS and API readyz, both private files mode 600. Calico operator requires elevated infrastructure permissions; review its RBAC and images. Never run unknown install scripts.

### 4. Smoke test
```bash
k apply -f modules/00-ubuntu-lab/smoke.yaml
k -n ks-smoke wait --for=condition=Ready pod/client --timeout=120s
k -n ks-smoke exec client -- id
k -n ks-smoke exec client -- nslookup kubernetes.default.svc.cluster.local
k delete namespace ks-smoke
```
Expect nonzero UID, successful DNS, and namespace deletion. The clone already contains Git history. Before recording changes, run `git status --short` and `git check-ignore .private/kubeconfig`. Confirm private files are excluded, stage only reviewed source files, and use a meaningful commit message.

## Controlled attack scenario, misconfiguration and remediation

An engineer accidentally points kubectl at production. Use the included k wrapper and a local kubeconfig; do not merge the lab into ~/.kube/config. If you accidentally connect to another cluster, stop immediately. Simulate the guard by running `k --context=other get pods`; expect refusal. Check `git check-ignore .private/kubeconfig` before any commit.

## Troubleshooting

Docker permissions: check docker info and membership; don't chmod its socket 777. NotReady: inspect k get events -A --sort-by=.metadata.creationTimestamp; k get pods -A; k describe nodes. For early bootstrap issues inspect kind export logs .private/kind-logs --name ks-lab (files may contain sensitive details). ImagePullBackOff: inspect DNS/proxy/registry reachability, architecture and image tag. Disk pressure: df -h and docker system df; never prune unrelated images blindly. API flags errors: read kind logs and compare kubeadm v1beta4 schema. Do not regenerate an existing cluster encryption key. If reinstalling, delete only ks-lab and securely archive the private files.

## Industry use case and production recommendations

An enterprise uses separate nonproduction accounts, hardened jump hosts or identity-aware access, device controls, minimal administrator privileges, immutable images and version-managed infrastructure. kind intentionally has containerized nodes, single etcd and API server, no provider IAM, no independent kernel, no production-grade availability. For actual node hardening use isolated Ubuntu VMs and kubeadm or a supported managed cluster.

## Interview and scenario-based Q&A

**Q1. What is the difference between Docker, containerd, kind and Kubernetes?**  
Docker runs the outer node containers. containerd runs workloads inside those nodes. Kubernetes schedules and reconciles workloads; kind is a disposable Kubernetes cluster tool.

**Q2. Why separate kubeconfig?**  
To avoid sending privileged API operations to the wrong cluster and to isolate lab credentials.

**Q3. Why pin a node image digest?**  
It selects immutable content instead of relying on a mutable tag; authenticity and scanning still matter.

**Q4. Nodes are NotReady right after creation. Is this a breach?**  
Not necessarily. With default CNI disabled, nodes require a working CNI. Check conditions, operator logs, routes and events.

## Assignment and evidence

Create your project and one initial report. Record tool versions, capacity, cluster readiness, kubeconfig mode, smoke test and context-override rejection. Do not proceed until all core checks pass.

Document in `evidence/00-ubuntu-lab/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

Delete only ks-smoke. Keep the cluster for later labs. At the end of the course, scripts/lab-down --delete-ks-lab destroys the local cluster; private files remain.

## Further reading

- https://kind.sigs.k8s.io/docs/user/quick-start/
- https://kind.sigs.k8s.io/docs/user/configuration/
- https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/
- https://docs.tigera.io/calico/latest/getting-started/kubernetes/kind
- https://docs.tigera.io/calico/latest/getting-started/kubernetes/requirements
- https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0
