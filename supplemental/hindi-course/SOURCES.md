# Official reading और आगे का अभ्यास

यहाँ topic के अनुसार primary references हैं। Installation या production change से पहले अपने cluster version और platform की documentation मिलाएँ। पढ़ाई का क्रम हर सप्ताह के प्रयोग के साथ रखें।

## 01–02 • Setup और architecture

- [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/) और [Docker group privileges](https://docs.docker.com/engine/install/linux-postinstall/)
- [Minikube setup](https://minikube.sigs.k8s.io/docs/start/), [releases](https://github.com/kubernetes/minikube/releases), [kubectl](https://minikube.sigs.k8s.io/docs/commands/kubectl/) और [Calico](https://minikube.sigs.k8s.io/docs/handbook/network_policy/)
- [Kubernetes components](https://kubernetes.io/docs/concepts/overview/components/), [API access](https://kubernetes.io/docs/concepts/security/controlling-access/) और [security checklist](https://kubernetes.io/docs/concepts/security/security-checklist/)

## 03–05 • Identity, workload और traffic

- [RBAC good practices](https://kubernetes.io/docs/concepts/security/rbac-good-practices/), [authorization](https://kubernetes.io/docs/reference/access-authn-authz/rbac/), [service accounts](https://kubernetes.io/docs/concepts/security/service-accounts/) और [resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/)
- [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/), [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/), [securityContext](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) और [Linux kernel protections](https://kubernetes.io/docs/concepts/security/linux-kernel-security-constraints/)
- [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/), [Service](https://kubernetes.io/docs/concepts/services-networking/service/) और [Istio security](https://istio.io/latest/docs/concepts/security/)

## 06–08 • Secrets, governance और builds

- [Secrets](https://kubernetes.io/docs/concepts/configuration/secret/), [good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/), [volumes](https://kubernetes.io/docs/concepts/storage/volumes/) और [encryption at rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)
- [ValidatingAdmissionPolicy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/), [admission controllers](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/), [Kyverno](https://kyverno.io/docs/), [Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/howto/) और [custom resources](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/)
- [Trivy installation](https://trivy.dev/docs/latest/getting-started/installation/), [Sigstore verification](https://docs.sigstore.dev/cosign/verifying/verify/), [SLSA tracks](https://slsa.dev/spec/v1.2/tracks), [Helm template](https://helm.sh/docs/helm/helm_template/) और [OpenGitOps](https://opengitops.dev/)

## 09–12 • Detection, recovery और governance

- [Kubernetes auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/), [logging](https://kubernetes.io/docs/concepts/cluster-administration/logging/), [Falco rules](https://falco.org/docs/rules/basic-elements/) और [EKS incident response](https://docs.aws.amazon.com/eks/latest/best-practices/incident-response-and-forensics.html)
- [Securing a cluster](https://kubernetes.io/docs/tasks/administer-cluster/securing-a-cluster/), [kubelet security](https://kubernetes.io/docs/reference/access-authn-authz/kubelet-authn-authz/), [kubeadm certificates](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/), [version skew](https://kubernetes.io/releases/version-skew-policy/) और [etcd recovery](https://etcd.io/docs/v3.6/op-guide/recovery/)
- [Multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/), [AWS EKS identity](https://docs.aws.amazon.com/eks/latest/best-practices/identity-and-access-management.html), [GKE Workload Identity](https://cloud.google.com/kubernetes-engine/docs/concepts/workload-identity), [AKS Workload ID](https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview) और [GPU scheduling](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/)
- [CIS Kubernetes Benchmark](https://www.cisecurity.org/benchmark/kubernetes), [kube-bench](https://github.com/aquasecurity/kube-bench), [AICPA SOC](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2) और [PCI SSC standards](https://www.pcisecuritystandards.org/document_library/)
- [CNCF curriculum](https://github.com/cncf/curriculum) से exam objectives और version जाँचें। यह guide self-study के लिए है, exam या production certification का दावा नहीं।
