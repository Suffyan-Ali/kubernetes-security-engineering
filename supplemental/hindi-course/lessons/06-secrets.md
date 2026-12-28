# Secrets, encryption और secure storage

**स्थिति** app को एक file पढ़नी है। उसे Kubernetes से सारे Secrets list करने की जरूरत नहीं है। हम सिर्फ random practice data इस्तेमाल करेंगे।

## Local exercise

```bash
cat bin/demo-secret
./bin/demo-secret
./bin/lab k apply -f manifests/04-secrets/30-reader.yaml
./bin/check secret
./bin/lab k -n ksec-demo exec mounted-demo -- stat -c '%a %u %g %n' /run/demo/sample
./bin/lab k auth can-i get secrets --as=system:serviceaccount:ksec-demo:web-sa -n ksec-demo
```

Script temporary file में random sample रखती है। `umask 077` दूसरे local users के पढ़ने का जोखिम घटाता है। Script खत्म होने पर file हटती है। Server-side apply के जरिए Secret बनता है। YAML में कोई secret value नहीं। `defaultMode: 288` decimal में octal 0440 है। fsGroup 10001 से application group को read permission मिलती है। Mounted file का actual mode और ownership जाँचें।

**Expected** sample non-empty है। API permission `no` है। Kubelet द्वारा Secret volume उपलब्ध कराना और app द्वारा Secret API पढ़ना अलग हैं। इसलिए Pod creation और service account selection को भी सीमित रखें।

## बिना value दिखाए rotation देखें

```bash
./bin/lab k -n ksec-demo exec mounted-demo -- readlink /run/demo/..data
./bin/demo-secret
./bin/lab k -n ksec-demo get secret sample-only -o custom-columns=NAME:.metadata.name,VERSION:.metadata.resourceVersion
./bin/lab k -n ksec-demo exec mounted-demo -- readlink /run/demo/..data
```

आखिरी readlink थोड़ी देर बाद दोहराएँ। Linux Secret volume implementation में ..data target बदल सकता है। यह एक diagnostic है। यह application द्वारा नया credential इस्तेमाल करने का अंतिम प्रमाण नहीं। Volume update में समय लग सकता है। Environment variables के लिए restart और subPath mounts के लिए अलग rollout plan चाहिए। असली rotation में नया credential दें, app reload और health जाँचें, तभी पुराना credential revoke करें।

## Protection की चार परतें

- **In transit** API, etcd peers और service traffic पर verified TLS। mTLS दोनों तरफ identity verify करता है।
- **At rest** Base64 कोई गोपनीयता नहीं देता। Upstream defaults और managed service settings अलग हो सकती हैं। API server encryption configuration, KMS v2 या provider evidence जाँचें। पहले के records के rewrite और verification की योजना बनाएँ।
- **In use** केवल जरूरी container में mount करें। Environment dump, shell history, logs और debug access सीमित करें। Workload identity और short-lived projected tokens में केवल जरूरी audience रखें।
- **Storage** CSI controller की IAM permissions, encrypted StorageClass, reclaim policy, snapshots, backups और restore access देखें। PVC का ReadWriteOnce किसी एक process की पहचान नहीं है। Node का hostPath या Docker socket mount app को न दें।

## Production exercise

Secret को Git में रखे बिना source, identity, sync mechanism, rotation interval, revoke path और evidence की table बनाएं। External Secrets जैसे sync controller की copy Kubernetes Secret बन सकती है। CSI direct mount में भी sync configuration जाँचें। KMS उपलब्ध न होने पर read/write behavior को staging में test करें। Last decryption key हटाने से पहले old backups की recovery सुनिश्चित करें।

**Interview** किसी user को Secret get की अनुमति नहीं है। क्या वह हर परिस्थिति में Secret से दूर है? नहीं। Pod creation, exec, logs, privileged nodes या backup access जैसी दूसरी permissions भी data तक पहुँच दे सकती हैं।
