# 24 · Managed Kubernetes security: AWS EKS, GKE and AKS

**Level:** Expert | **Suggested time:** 7 hours

## Concepts and subtopics

Shared responsibility: provider secures managed control-plane infrastructure and service availability according to its contract; customer secures IAM, network, workloads, node configuration/patching as applicable, data, admission, secrets, logging and addons. For AWS EKS, study EKS access entries and IAM authentication, RBAC, private endpoint and public access CIDRs, VPC CNI policy support and security groups, EKS Pod Identity / IRSA trust, IMDS restriction, ECR security, KMS key policy, CloudTrail/control-plane logs, GuardDuty EKS monitoring, node IAM and managed node groups/Fargate, load balancer exposure and VPC endpoints. GKE: IAM and Kubernetes RBAC, private clusters, Workload Identity Federation, Binary Authorization, Shielded nodes, logging, GKE Sandbox. AKS: Entra ID, Azure RBAC/Kubernetes RBAC, Azure Workload Identity, private API, Key Vault CSI, Defender for Containers and Azure Policy. Features depend on provider type/version; verify official documentation and enabled settings. Cloud IAM and Kubernetes RBAC are distinct but integrated. Avoid test costs; no cloud provisioning by default.

## Files in this module

- `provider-matrix.csv` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Core exercise: local comparison and design:
```bash
k auth whoami
k get nodes -o custom-columns=NAME:.metadata.name,PROVIDER:.spec.providerID
k get serviceaccount -A
k get services -A
```
No provider identity is expected for kind. Fill provider matrix. Optional read-only EKS assessment only if you own an approved sandbox AWS account and AWS CLI configured with read-only role:
```bash
aws sts get-caller-identity
# Set EKS_CLUSTER and AWS_REGION to your approved sandbox values
aws eks describe-cluster --name "$EKS_CLUSTER" --region "$AWS_REGION" --query 'cluster.{version:version,endpointConfig:resourcesVpcConfig,logging:logging,access:accessConfig,encryption:encryptionConfig}'
aws eks list-access-entries --cluster-name "$EKS_CLUSTER" --region "$AWS_REGION"
aws eks list-pod-identity-associations --cluster-name "$EKS_CLUSTER" --region "$AWS_REGION"
```
Provider API support and IAM permission vary; do not overwrite kubeconfig for a workplace cluster. Review endpoints, logs, access entries and key settings; absence of a field is not automatically an issue (provider defaults change). Optional GKE/AKS read-only describe/show using official CLI and explicitly selected project/subscription and test cluster. Do not create paid services without budget. Workload identity IAM trust: restrict service account namespace/name and cloud role actions; tests include allowed specific resource and denied unrelated resource via safe provider sandbox.

## Controlled attack scenario, misconfiguration and remediation

Cloud workload has broad node instance credentials or publicly reachable API. Assess metadata isolation, node IAM role, endpoint and access entries; prevent with workload identity, least privilege, private network and provider guardrails. Use no external credential extraction or metadata probing in lab. Public endpoint alone isn't proof of insecure authentication, but assess exposure and need.

## Troubleshooting

Cloud API AccessDenied: inspect role trust, IAM policies, session, region, resource and provider identity agent. Kubernetes Forbidden: RBAC/effective identity mapping. Workload cannot get cloud identity: inspect SA association/annotations, audience, trust and agent. Endpoint private: verify VPN/bastion or approved path, no public enablement just to troubleshoot.

## Industry use case and production recommendations

Infrastructure as code, separate cloud accounts/projects per environment, private endpoint and network controls, managed KMS, cloud audit and security findings, least node/workload IAM, registry scanning, immutable node pools, managed upgrades and backup plan. Establish cloud/customer RACI and test controls in staging. Managed services may implement default encryption differently; inspect current service documentation.

## Interview and scenario-based Q&A

**Q1. IAM vs RBAC in EKS?**  
IAM authenticates or grants AWS permissions; access entries and Kubernetes authorization govern Kubernetes API access; workload IAM governs cloud APIs.

**Q2. Why workload identity?**  
Short-lived scoped cloud credentials replace static secrets and broad node roles.

**Q3. Does provider secure workload YAML?**  
No. Customer generally owns application RBAC, network, Secrets and admission.

**Q4. Private endpoint prevents all attacks?**  
No. It reduces exposure but compromised identities/workloads and supply-chain risks remain.

## Assignment and evidence

Create an EKS enterprise design with least privilege service identity, network boundaries, audit, KMS, ECR and DR. Compare GKE/AKS equivalent controls and shared responsibility.

Document in `evidence/24-managed-cloud/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

Keep the files and notes. Remove only lab-created resources if applicable; never apply this lesson to an existing workplace cluster.

## Further reading

- https://docs.aws.amazon.com/eks/latest/best-practices/security.html
- https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html
- https://cloud.google.com/kubernetes-engine/docs/concepts/security-overview
- https://learn.microsoft.com/en-us/azure/aks/concepts-security
