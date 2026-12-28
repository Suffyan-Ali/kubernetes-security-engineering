# Compliance, multi-tenancy, cloud और AI workloads

**उद्देश्य** सवाल केवल यह नहीं कि कौन-सा tool लगा है। हर control का owner, evidence, अगली review date और fail होने पर action तय होना चाहिए।

## CIS और continuous compliance

1. Kubernetes version और distribution पहचानें। उसी platform का CIS benchmark चुनें। Managed service के provider-owned checks अलग दर्ज करें।
2. kube-bench host configuration जाँचने में मदद कर सकता है। इसे node files की संवेदनशील access लग सकती है। Approved staging या dedicated assessment setup में ही चलाएँ। Kubescape जैसे tools के cluster permissions भी review करें।
3. Automated और manual checks अलग रखें। FAIL, UNKNOWN और NOT APPLICABLE को PASS में न मिलाएँ। Exceptions के लिए owner, compensating control और expiry रखें।
4. Scan result के साथ finding severity, reachable exposure, affected workloads और business impact जोड़ें। Remediation के बाद retest करें।

```bash
cp -n production/review.csv notes/local-review.csv
./bin/lab k get ns --show-labels
./bin/lab k -n ksec-demo get rolebinding,networkpolicy,resourcequota
./bin/check all
```

Local evidence से RBAC, PSA, policies और Secret mount वाले rows भरें। Production KMS और recovery जैसे rows UNKNOWN रहने दें। **SOC 2** में applicable Trust Services Criteria और audit period के अनुसार records रखें। **PCI DSS** में payment data रखने, process करने, transmit करने या उसकी सुरक्षा को प्रभावित करने वाली systems का scope तय करें। अगर network separation से scope घटाया है तो उसकी effectiveness verify करें। यह lab कोई compliance certificate नहीं देती।

## Cloud responsibilities

| Platform | Identity path | अलग से क्या review करें |
|---|---|---|
| AWS EKS | human access के लिए IAM और cluster access, Pods के लिए EKS Pod Identity या IRSA | endpoint access, API audit, IMDS, security groups, KMS, EBS snapshots |
| GKE | Google identities और Workload Identity Federation for GKE | node service account, network configuration, Cloud Audit Logs, storage keys |
| AKS | Microsoft Entra ID और Workload ID | private access, Azure RBAC या Kubernetes RBAC, diagnostic logs, Key Vault |
| Self-managed | OIDC, certificates और explicit roles | control plane HA, etcd recovery, OS updates, PKI और monitoring पूरी तरह operator के दायरे में हो सकते हैं |

**Practice** एक app को केवल एक storage bucket पढ़नी है। अलग ServiceAccount, identity trust में exact namespace और subject, read-only intended prefix, short credentials और cloud audit record का design बनाएँ। दूसरे bucket पर authorization denial का approved test तय करें। Node role की broad fallback permissions भी जाँचें।

## Tenant और privacy design

दो टीमों के लिए अलग namespaces, groups, quotas, service accounts, default-deny policies, storage credentials, logs और backup access तय करें। Tenant को namespace security labels या अपने access labels बिना review बदलने न दें। Highly untrusted tenants के लिए अलग cluster या account चुनें। Data residency में storage, cache, logs, telemetry, snapshots, replicas, support access और disaster recovery region शामिल करें।

## AI और GPU security extension

एक inference API model store से weights पढ़ती है और GPU पर चलती है। Training jobs को write access अलग रखें। नीचे की checklist को अपनी architecture notes में भरें।

- **Model origin** approved registry, exact model revision, trusted signatures और checksums। अनजान model code और unsafe deserialization बंद रखें। Build container और model artifact दोनों अलग जाँचें।
- **GPU** driver और device plugin privileged हो सकते हैं। Dedicated node pool, reviewed plugin permissions और supported drivers रखें। GPU limit और यदि दिया हो तो बराबर request, namespace quota और job concurrency budget तय करें।
- **Isolation** GPU sharing, time-slicing या device partitioning की guarantees vendor documentation से मिलाएँ। केवल GPU allocation को confidentiality boundary न मानें।
- **API** authentication, per-tenant authorization, request size, rate limit, token budget, queue और timeout लागू करें। Backend database और tool permissions को user scope से अलग न होने दें।
- **Privacy** prompt, completion, embedding, training data और cache में tenant boundary रखें। Raw prompts को default logs में न डालें। Prompt injection और tool misuse के लिए application checks भी जरूरी हैं।

**Interview** कोई Pod GPU का 100% इस्तेमाल कर रहा है। क्या यह attack है? पहले approved job, usage window, deployment image, processes और destinations की तुलना करें। Training के समय यह expected हो सकता है।
