# 15 production interview scenarios

पहले बिना उत्तर देखे 60 seconds बोलें। जवाब का क्रम रखें — symptom, जाँच, सुरक्षित बदलाव, proof और rollback।

### 1. Support को Pods और logs देखने हैं। क्या देंगे?

Namespace का Role और RoleBinding। Pods के लिए get/list/watch और pods/log के लिए get। Exec, attach, delete और secrets नहीं। Logs की sensitivity review करें। दोनों तरह के permission tests करें।

### 2. RBAC से एक grant हटाया लेकिन access बाकी है। क्यों?

अन्य bindings, group memberships, ClusterRoleBindings और दूसरे authorizers की जाँच करें। RBAC में explicit deny rule नहीं। Effective access को सही identity के साथ दोबारा जाँचें।

### 3. Restricted label के बाद rollout क्यों रुका?

Deployment और ReplicaSet events पढ़ें। Missing securityContext, init containers, capabilities और volume type देखें। Image या manifest ठीक करके dry-run और rollout करें। पूरे namespace की protection न हटाएँ।

### 4. Application को /tmp पर write चाहिए। क्या करेंगे?

Root filesystem read-only रखें। केवल उस path पर सीमित emptyDir दें। UID/GID, size limit, temporary data sensitivity और memory use जाँचें। Application और write test दोहराएँ।

### 5. Default-deny लगाने के बाद DNS बंद है। क्या जाँचेंगे?

Source selector, CoreDNS namespace और labels, TCP/UDP 53, NodeLocal DNS तथा CNI routing देखें। केवल required destination allow करें। IP और DNS अलग test करें।

### 6. Guest web तक पहुँचता है जबकि approved-only rule मौजूद है।

सभी matching policies और labels देखें। दूसरा allow rule permissions जोड़ सकता है। CNI enforcement और actual endpoints जाँचें। Fresh guest connection और approved path से retest करें।

### 7. Secret rotate किया लेकिन app पुरानी value इस्तेमाल कर रही है।

Environment, subPath और normal volume में अंतर देखें। Propagation और application reload जाँचें। नई credential का authenticated smoke test करके पुरानी revoke करें। Raw value console पर न दिखाएँ।

### 8. CI ने image pass की लेकिन admission ने रोक दी।

Exact digest, registry path, certificate issuer, signer, attestation, policy और architecture manifest मिलाएँ। Reviewed build को ही दोबारा promote करें। Verification बंद न करें।

### 9. Webhook outage ने valid deployments रोक दिए।

Service endpoints, certificates, DNS, network paths, latency, timeout और failurePolicy जाँचें। Approved recovery path अपनाएँ। पहले known-good webhook restore करें और allow/deny दोनों tests दोहराएँ।

### 10. कोई ServiceAccount पहली बार Secrets list कर रहा है।

Audit identity, verb, namespace, response, associated deployment और RBAC changes मिलाएँ। Unapproved grant हो तो authorized containment, credential review और evidence retention करें।

### 11. Signed image से unexpected process शुरू हुआ।

Signature को runtime behavior का proof न मानें। Process tree, mounted volumes, init containers, config, digest और network events जाँचें। Incident procedure के तहत isolate और trusted rebuild करें।

### 12. Node cordon करने के बाद भी traffic चल रहा है।

Cordon नए सामान्य scheduling को सीमित करता है। Running Pods का traffic अलग controls से isolate करना पड़ता है। Untrusted node होने पर infrastructure-level controls और replacement योजना देखें।

### 13. Snapshot है। क्या disaster recovery तैयार है?

अभी restore proof चाहिए। Snapshot integrity, KMS access, certificates, compatible version, volume backups, external dependencies और measured RPO/RTO की जाँच करें।

### 14. एक namespace को दूसरे tenant से अलग कैसे सिद्ध करेंगे?

दो test identities से API permissions, network paths, storage, logs, backups और quotas verify करें। Shared kernel के residual risk को documented architecture decision से जोड़ें।

### 15. GPU usage बहुत बढ़ गई। पहला action क्या होगा?

Scheduled training, requests, model version, identity, usage window और network destinations की तुलना करें। Evidence के आधार पर capacity issue या incident response चुनें। केवल GPU percentage पर workload बंद न करें।
