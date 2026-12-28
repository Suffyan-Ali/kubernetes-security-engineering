# 01 · Architecture, trust boundaries and threat modeling

**Level:** Foundation | **Suggested time:** 4 hours

## Concepts and subtopics

Understand the control plane (API server, etcd, scheduler, controllers), worker node (kubelet, container runtime, CNI, CSI), admission chain, namespaces, workloads, Secrets, services and ingress. API server mediates desired state; controllers reconcile; kubelet realizes Pod specs. etcd is the authoritative datastore. A namespace is a logical scope, not a hard security boundary. 

The request path is TLS → authentication (who) → authorization (may they) → admission (is the requested object acceptable) → validation/storage → reconciliation. Audit is a parallel record of selected API activity. Threat modeling maps assets, trust boundaries, threats and mitigations. Use STRIDE (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege), attack surface inventory, CIA (confidentiality, integrity, availability), defense in depth, least privilege and zero trust. Distinguish preventive, detective, responsive and recovery controls. Study the 4 Cs: cloud, cluster, container and code.

## Files in this module

- `threat-map.md` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Map your cluster without reading secret values:
```bash
k get nodes -o wide
k get pods -n kube-system -o wide
k get services -A
k api-resources --namespaced=true
k api-resources --namespaced=false
k get namespaces
k get clusterrolebindings
k get networkpolicy -A
k get --raw='/readyz?verbose'
```
Draw four trust boundaries (laptop/API, API/etcd, worker/control-plane, workload/network). Use the sample inventory and risk register; identify owner, control, residual risk, verification and review date. Do not collect full resources that include credentials. Run baseline `k auth can-i get pods -n default`; this is the admin, so expect yes. Contrast with a nonexistent unprivileged ServiceAccount identity: `k auth can-i get pods -n default --as=system:serviceaccount:default:unassigned`; expect no in an unmodified lab.

## Controlled attack scenario, misconfiguration and remediation

Scenario: a workload identity becomes overly privileged and reads business data. Map the trust boundary, capability, likely impact and controls without executing credential theft. Prevent with scoped RBAC, token isolation, policy, segmentation and alerts. Mistake: assume namespaces isolate all traffic and identities; prove each boundary separately.

## Troubleshooting

If a command returns Forbidden, verify the caller and verb/namespace instead of switching blindly to admin. If discovery fails, check TLS, API readiness, kubeconfig and client/server versions. If the baseline answers differ, inventory bindings and investigate.

## Industry use case and production recommendations

A platform team owns a threat register across the cloud perimeter, API, nodes, workload identity and software supply chain. Review it with app owners during onboarding, deployment and incidents. Model confidentiality, integrity and availability separately; log security decisions and prioritize based on reachability, privilege and business impact.

## Interview and scenario-based Q&A

**Q1. What does etcd store?**  
Kubernetes API state, including Secret objects. Protect endpoint, credentials, storage and backups.

**Q2. Authentication vs authorization vs admission?**  
Identity, access decision, and object validation/mutation respectively.

**Q3. Is namespace isolation sufficient for hostile tenants?**  
No. Shared nodes, API, identities, storage, and network need additional controls; use separate clusters for strong isolation.

**Q4. An API request is authenticated but denied. Where investigate?**  
Check authorization first; if authorized but rejected, inspect admission policy and schema errors.

## Assignment and evidence

Fill five risk entries covering control plane, node, image, credentials and network. Attach a hand-drawn diagram or Mermaid diagram and describe three independent controls.

Document in `evidence/01-threat-model/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

Keep the files and notes. Remove only lab-created resources if applicable; never apply this lesson to an existing workplace cluster.

## Further reading

- https://kubernetes.io/docs/concepts/architecture/
- https://kubernetes.io/docs/concepts/security/
- https://kubernetes.io/docs/concepts/security/security-checklist/
