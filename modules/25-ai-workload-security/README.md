# 25 · AI/ML and GPU workload security on Kubernetes

**Level:** Expert | **Suggested time:** 6 hours

## Concepts and subtopics

AI platforms add models, datasets, checkpoints, GPU devices, notebook servers, model-serving gateways, model registries and pipelines to the Kubernetes attack surface. Protect data access, model integrity, training/inference identity, tenant isolation, supply chain of base models/weights and dependencies, output/log sensitive data, notebook auth, network egress and model endpoint rate limits. Never load untrusted serialized model artifacts that can execute code; prefer vetted safer formats and signed artifact provenance, hash verification and sandboxed validation. Control GPU operator/device plugin privileges, driver/firmware patching, runtimeClass, node pools, GPU quota and scheduling, workload identity, data locality, encryption of datasets/checkpoints, private registry/model store, secure model serving ingress/mTLS, request validation and monitoring. GPU sharing mechanisms (time slicing, MPS, MIG) differ in partitioning and isolation; do not assume time slicing is a security boundary. Separate high-sensitivity tenants or dedicated GPUs/nodes where required. AI-specific risks include data poisoning, malicious model file, model extraction, prompt injection/tool abuse, token cost abuse, data leakage and insecure inference APIs; Kubernetes controls infrastructure, not all model behavior. OWASP GenAI risk guidance and model eval/red teaming complement platform security.

## Files in this module

- `mock-inference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `policies.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `gpu-pod-reference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

No GPU needed for core lab. Treat a simple local HTTP service as a mock inference endpoint:
```bash
D=modules/25-ai-workload-security
k apply -f "$D/mock-inference.yaml"
k -n ks-ai wait --for=condition=Ready pod --all --timeout=150s
k apply -f "$D/policies.yaml"
k -n ks-ai exec approved -- wget -qO- -T 3 http://web:8080
IP="$(k -n ks-ai get svc web -o jsonpath='{.spec.clusterIP}')"
k -n ks-ai exec unapproved -- wget -qO- -T 3 "http://$IP:8080"
k -n ks-ai describe resourcequota gpu-budget
k get nodes -o json | jq -r '.items[] | [.metadata.name, (.status.allocatable["nvidia.com/gpu"] // "none")] | @tsv'
```
Expect approved access (security-lab-ok), unapproved failure and no GPU allocatable. GPU quota object is accepted even without device plugin. GPU request reference is for inspection ONLY; on a dedicated authorized GPU staging cluster with supported NVIDIA GPU Operator/device plugin, reviewed driver/operator privileges, trusted images and protected scheduling labels, test quota and scheduling. Do not apply reference Pod on this laptop or assume a GPU sensor/driver works. Inspect `k get ds -A`, device plugin logs, and allocatable GPU in GPU staging. Add model hash/signature verification in CI and request authentication/rate-limiting above service.

## Controlled attack scenario, misconfiguration and remediation

A malicious model file, notebook with broad IAM, unrestricted egress or unauthorized inference client can expose assets. Use only local mock service allow/deny tests; do not run untrusted model files, adversarial payloads or prompt attacks. Risk assessment includes model artifact provenance and identity scope, plus protection against cost/availability abuse.

## Troubleshooting

GPU Pod Pending: device plugin and driver readiness, allocatable GPUs, exact extended resource, quota, taints/selectors, runtime handler and compatibility. Model serving 403/503: check gateway identity/policy, service endpoints, NetworkPolicy and readiness; do not expose public inference endpoint to debug. Data access denied: check workload identity, dataset scope and secret mount. Monitor GPU utilization and request error/latency.

## Industry use case and production recommendations

Use dedicated GPU node pools for trust tiers, GPU quota and approved operators, isolated training jobs and inference APIs, data/model registry least privileges, model artifact verification and SBOM/provenance, encrypted checkpoint/data storage, workload identity and policy-controlled egress. AI gateway authentication, request size/rate, redacted logging and model-specific security evaluation complement Kubernetes. Design for reproducibility and responsible data governance.

## Interview and scenario-based Q&A

**Q1. Does GPU scheduling guarantee security isolation?**  
No. Device allocation is not complete security isolation; sharing mode, drivers, nodes and tenancy matter.

**Q2. Why sign model artifacts?**  
To verify provenance and integrity before loading; also validate file format and trusted source.

**Q3. How prevent AI workloads accessing all data buckets?**  
Dedicated workload identity with scoped cloud permissions and dataset policy, plus network restrictions and audit.

**Q4. Inference Pod Pending even with GPU quota?**  
Quota allows reservation, not actual GPU availability. Check device plugin, allocatable, placement and request.

## Assignment and evidence

Design a secure AI inference platform for two tenants with model provenance, GPU quota, dataset identity, network flow, gateway access, logging and incident response. Produce the mock isolation evidence.

Document in `evidence/25-ai-workload-security/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-ai.

## Further reading

- https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/
- https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/
- https://genai.owasp.org/
- https://kubernetes.io/docs/concepts/security/multi-tenancy/
