# Production control plane, nodes और disaster recovery

**मुख्य अंतर** Minikube सीखने की single-node environment है। इसमें high availability, cloud firewall, real KMS या production backup साबित नहीं होते। यह lesson review और recovery planning के लिए है।

## अपने lab में read-only inventory

```bash
./bin/lab k version
./bin/lab k get --raw='/readyz'
./bin/lab k get nodes -o custom-columns='NODE:.metadata.name,KUBELET:.status.nodeInfo.kubeletVersion,OS:.status.nodeInfo.osImage,RUNTIME:.status.nodeInfo.containerRuntimeVersion'
./bin/lab k -n kube-system get pods -o wide
./bin/lab k get storageclass
./bin/lab k get csr
./bin/lab k get pdb -A
```

**Expected** readyz में ok। कुछ resources में No resources found ठीक है। Ready API यह नहीं बताती कि etcd private, audit logs enabled या backups restorable हैं। `production/review.csv` में unavailable evidence को UNKNOWN लिखें।

## Component review

| हिस्सा | configuration review | proof |
|---|---|---|
| API server | private या restricted endpoint, CA और TLS, OIDC, MFA at IdP, least privilege, audit, admission | network rules, auth settings, denied request, audit receipt |
| etcd | API servers और approved operators तक पहुँच, client और peer mTLS, encrypted disk, resource encryption | access list, health, key inventory, restore proof |
| Controller manager और scheduler | authenticated endpoints, limited reachability, credential rotation, leader election | approved settings और health |
| Kubelet | anonymous off, Webhook authorization, read-only port disabled, server cert validation, client rotation | effective config, firewall और certificate inventory |
| Node authorization | Node authorizer और NodeRestriction, CSR का नियंत्रित approval | identity और node label controls |
| Worker | supported OS, patch policy, restricted SSH, AppArmor/SELinux, audit, no public runtime socket | inventory और replacement record |
| DNS, CNI और CSI | restricted service accounts, reviewed privileged agents, version और network dependencies | addon owner और compatibility tests |

NodeRestriction protected labels को trusted administrator से manage कराएँ। केवल taint से unauthorized workload रुकने की गारंटी नहीं मिलती। Tolerations और node selectors भी policy से review करें। Untrusted workloads के लिए dedicated nodes, sandbox runtime या अलग cluster evaluate करें।

## Certificate और patch planning

किसी **kubeadm-managed control-plane host** पर authorized operator के लिए `sudo kubeadm certs check-expiration` read-only inventory देता है। इसे Ubuntu client या managed control plane पर चलाना अपेक्षित नहीं। External CA और kubelet rotation को अलग जाँचें। Expiry से पहले owner, alert, renewal rehearsal, restart dependency और rollback तय करें। PKI private keys और admin.conf सुरक्षित रखें।

Version inventory को Kubernetes support windows और version skew policy से मिलाएँ। APIs के removals, CRDs, storage drivers, service mesh, admission policies और Pod Security version का staging test करें। Worker maintenance से पहले extra capacity, replicas, PodDisruptionBudget और local data review करें। Cordon और planned drain के बाद node replacement और smoke tests का record रखें। PDB केवल कुछ voluntary disruptions सीमित करता है।

## Recovery tabletop

एक fictitious service के लिए RPO 15 मिनट और RTO 60 मिनट तय करें। RPO अधिकतम स्वीकार्य data loss है। RTO service recovery का लक्ष्य है। आखिरी restorable copy 09:30 की है। Incident 10:00 पर और service 10:42 पर वापस आई। **Result** 30 मिनट data gap के कारण RPO fail। 42 मिनट में service आने से RTO pass, अगर application data भी verify हुआ हो।

Backup में etcd snapshot, configuration, PKI, encryption keys या KMS recovery access, Git source और volume data के अलग dependency records रखें। etcd अकेले PVC data वापस नहीं लाता। Isolated restore में snapshot integrity, compatible tools, revision handling, controllers, decryption और app consistency जाँचें। पूरी rehearsal `production/runbooks.md` में है।

**Interview** क्या managed Kubernetes में security provider की पूरी जिम्मेदारी है? नहीं। Provider की boundary contract से तय होती है। Customer की IAM, RBAC, workload, networking, data और audit configuration की जिम्मेदारी बनी रहती है।
