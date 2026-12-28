# Tool map: what to learn, why and when

Core lab needs only Docker, kind, kubectl, Python 3/PyYAML, OpenSSL, curl, jq and Calico. Everything else is deliberately optional until you understand the native controls. Install only approved compatible versions, verify checksums/signatures and record them in templates/tool-lock.tsv. Do not install every tool at once on a laptop.

| Layer | Primary tools | Why | Official entry point |
|---|---|---|---|
| Local cluster | kind, Docker, kubectl | Lifecycle, isolated API and verification | https://kind.sigs.k8s.io/docs/user/quick-start/ |
| VM/production setup | kubeadm, containerd, CRI-O, crictl | Node and component operations | https://kubernetes.io/docs/setup/production-environment/ |
| Network | Calico, Cilium, Hubble | Policy enforcement and flow visibility | https://docs.tigera.io/calico/latest/ ; https://docs.cilium.io/ |
| API policy | PSA, CEL VAP, Kyverno, Gatekeeper | Prevent unsafe manifests | https://kyverno.io/docs/ ; https://open-policy-agent.github.io/gatekeeper/website/docs/ |
| PKI/identity | OpenSSL, cert-manager, SPIRE | Certificates and workload identity | https://cert-manager.io/docs/ ; https://spiffe.io/docs/ |
| Secret custody | Vault, external-secrets, CSI, SOPS, Sealed Secrets, KMS | External credential custody and Git protection | https://external-secrets.io/ ; https://secrets-store-csi-driver.sigs.k8s.io/ ; https://getsops.io/ |
| Image / dependency | Trivy, Grype, Syft, Dependency-Track | Scan, SBOM and CVE triage | https://trivy.dev/docs/latest/ ; https://github.com/anchore/syft |
| Artifact trust | Cosign, in-toto, SLSA | Signed digest/provenance | https://docs.sigstore.dev/ ; https://slsa.dev/ |
| CI / IaC | kubeconform, kube-linter, Checkov, Semgrep, Gitleaks | Static validation and secure SDLC | https://github.com/yannh/kubeconform ; https://github.com/stackrox/kube-linter ; https://www.checkov.io/ |
| GitOps | Argo CD, Flux, Helm, Kustomize | Controlled reconciliation/promotion | https://argo-cd.readthedocs.io/ ; https://fluxcd.io/ |
| Runtime | Falco, Tetragon, gVisor, Kata | Detect behavior or sandbox | https://falco.org/docs/ ; https://tetragon.io/docs/ ; https://gvisor.dev/ ; https://katacontainers.io/ |
| Observability | Prometheus/Grafana, Loki, Fluent Bit, Elastic, OpenTelemetry | Alerting and metadata correlation | https://prometheus.io/docs/ ; https://opentelemetry.io/docs/ |
| Compliance | kube-bench, Kubescape, CIS, OpenSCAP | Posture and host baseline | https://github.com/aquasecurity/kube-bench ; https://kubescape.io/docs/ |
| Mesh/Gateway | Istio, Linkerd, Gateway API/Envoy Gateway | Identity, mTLS and L7 controls | https://istio.io/latest/docs/ ; https://gateway-api.sigs.k8s.io/ |
| Backup | etcdctl/etcdutl, Velero, CSI snapshots | Restore API objects/data | https://etcd.io/docs/ ; https://velero.io/docs/ |
| Cloud | AWS EKS, GKE, AKS identity and security services | Managed-service responsibility | https://docs.aws.amazon.com/eks/latest/best-practices/security.html |
| AI | NVIDIA GPU Operator, device plugins, model registry and serving policy | GPU/data/model isolation and trust | https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/ |

## Optional platform progression
1. Native Kubernetes controls first; confirm behavior with real positive and negative tests.
2. Static scanning and artifact/signature tools on local files/images.
3. Add one policy engine in a separate staging cluster; test scoped report and enforcement.
4. Add observability/runtime tools on a compatible isolated VM; validate sensor and log pipeline.
5. Add secret manager, mesh/Gateway, managed identity and backup integration, one at a time in an approved sandbox.
6. Research official CKS curriculum and practice CKA fundamentals first. Certification is useful but not the same as operating a secured production service; verify current exam requirements from https://training.linuxfoundation.org/certification/certified-kubernetes-security-specialist/.
