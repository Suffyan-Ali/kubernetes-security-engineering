# Linux से Kubernetes तक security कैसे काम करती है

**मिसाल** एक support engineer Pod देखना चाहता है। दूसरा request ग्राहक का है जो web service खोलना चाहता है। पहले का फैसला API authentication और authorization करते हैं। दूसरे के लिए networking, TLS और application permissions जाँचनी होंगी। दोनों की troubleshooting अलग होगी।

## Request की यात्रा

1. **TLS** client server certificate को trusted CA और hostname के साथ मिलाता है। गलत certificate मिलने पर verification बंद करने की जगह context, clock और CA ठीक करें।
2. **Authentication** API server certificate, OIDC या ServiceAccount token से user और groups पहचानता है। Invalid credentials पर अक्सर 401 मिलता है।
3. **Authorization** RBAC जैसे authorizer verb, resource, subresource और namespace देखते हैं। Permission की कमी पर 403 आ सकता है। कुछ admission denials भी 403 होते हैं। Message पढ़ें।
4. **Admission** लागू होने वाली write requests पर mutation, फिर validation होती है। सामान्य GET और LIST यहाँ से नहीं गुजरते। Schema और resource constraints भी लागू होते हैं।
5. **Persistence** API server cluster state को etcd में रखता है। Controller Deployment से ReplicaSet और Pods बनवाता है। Scheduler node चुनता है। Kubelet container runtime की मदद से Pod चलवाता है।
6. **Data path** Service का selector endpoints तक traffic पहुँचाता है। CNI networking देता है। CSI storage के लिए है। CRI kubelet और container runtime के बीच interface है।

## Ubuntu की बुनियाद

```bash
id
stat -c '%a %U %G %n' "$HOME/.local/state/ubuntu-ksec-course/config"
uname -r
cat /proc/self/status | grep -E 'Uid|CapEff|Seccomp'
cat /sys/module/apparmor/parameters/enabled 2>/dev/null || true
./bin/lab k cluster-info
./bin/lab k get pods -n kube-system
./bin/lab k api-resources --namespaced=false
./bin/lab k explain pod.spec.securityContext
```

**पढ़ने का तरीका** kubeconfig का mode 600 होना चाहिए। Uid process की पहचान है। Linux namespaces process, mount और network का अलग view देते हैं। cgroups CPU और memory नियंत्रित करते हैं। Capabilities root की अलग-अलग शक्तियाँ हैं। Seccomp system calls सीमित करता है। AppArmor paths और profiles पर नियम लागू करता है। SELinux labels और policies इस्तेमाल करता है। Host का AppArmor flag अकेले किसी Pod पर profile लागू होने का प्रमाण नहीं है।

## अपना threat model बनाइए

| Asset | खतरा | Control | Evidence |
|---|---|---|---|
| kubeconfig | अनधिकृत admin access | private file, short session, MFA | mode और identity logs |
| Secret | अनावश्यक reader | RBAC और अलग identities | can-i no और access review |
| web endpoint | दूसरा workload पहुँच जाए | दोनों दिशाओं की network policy | दो अलग client tests |
| build | गलत image release हो | approved digest और signer | CI provenance |
| backups | copy लीक हो या restore न चले | अलग keys और rehearsals | recovery report |

`notes/local-02.md` में इसी table से अपनी application का एक row बनाएँ। हर boundary के लिए owner लिखें। साधारण namespace naming और scope देता है। Network, compute, storage और permissions की isolation अलग enforce करें।

**Interview** Pod को RBAC से API access नहीं मिला। क्या वह database तक पहुँच सकता है? हाँ, यदि network और database authentication अनुमति दें। Kubernetes RBAC हर database connection को authorize नहीं करता।
