# जब कोई command fail हो

**नियम** सबसे पहले error का पूरा message पढ़ें। गलत cluster, credentials, network error और policy denial अलग समस्याएँ हैं। किसी check को pass कराने के लिए TLS, RBAC, PSA या firewall बंद न करें।

| लक्षण | पहली जाँच और अगला कदम |
|---|---|
| No such file or directory | `pwd` और `ls -la` देखें। repository के supplemental/hindi-course folder में जाएँ। सही filename देखें |
| Permission denied on bin | `chmod u+x bin/*` चलाएँ। noexec mount हो तो अपने home में extract करें |
| No module named yaml | `sudo apt install python3-yaml` और `/usr/bin/python3 bin/offline-check` |
| minikube command not found | `export PATH="$HOME/.local/bin:$PATH"` फिर `command -v minikube` |
| GitHub 403 या checksum fail | proxy, API rate limits और release page जाँचें। Checksum skip न करें |
| Docker permission denied | `id -nG`, `docker context show`, `systemctl is-active docker` देखें। Group change के बाद पूरा logout करें |
| Name or config already in use | पुराने profile को न हटाएँ। `minikube profile list` से owner जाँचें। नया isolated Ubuntu user या VM लें |
| Insufficient CPUs या memory | `free -h`, `nproc`, `docker info` देखें। पर्याप्त capacity खाली करें |
| Cluster unreachable | `./bin/lab status`, `./bin/lab start`। VPN और local Docker routing जाँचें। Default kubectl से fallback न करें |
| Node NotReady | kube-system Pods, CNI readiness और node events देखें। Downloads और disk availability जाँचें |
| Pending | `describe pod` में scheduling, taints, quota और PVC events देखें |
| ImagePullBackOff | valid image name, registry connectivity, credentials और rate limit जाँचें। Random mirror पर switch न करें |
| CreateContainerConfigError | Secret का नाम, namespace और key मिलाएँ। Sample के लिए `./bin/demo-secret` चलाएँ |
| CrashLoopBackOff | container का previous log, command, file ownership और memory देखें |
| Deployment बना, Pod नहीं | ReplicaSet events में admission, service account और quota error देखें |
| 401 या 403 | context और identity जाँचें। RBAC के लिए can-i, admission के लिए error का exact message देखें |
| Guest भी पहुँच रहा है | दोनों clients के labels, चार policies, CNI और अतिरिक्त allow rules जाँचें। Test fail दर्ज करें |
| दोनों fail | पहले web Ready और endpoints देखें। IP चले पर नाम fail हो तो DNS labels, port 53 और cluster domain देखें |
| Guest timeout नहीं, अन्य error | CLI error को pass न मानें। Guest Ready और wget binary की मौजूदगी देखें। Runtime और CNI verdict दर्ज करें |
| Missing policy API | server version और supported admissionregistration API देखें। Compatible isolated cluster पर फिर test करें |
| Policy नहीं रोक रही | binding, namespace label, validationActions और typeChecking देखें। Propagation के बाद test दोहराएँ |
| ResourceQuota exceeded | expected quota और current usage मिलाएँ। Workload requests और replicas सही करें |
| पहले से बनी Pod का field immutable | standalone test Pod के लिए reviewed recreation की जरूरत हो सकती है। गलत namespace की कोई resource न हटाएँ |
| Copy button blocked | Browser की file permission सीमित हो सकती है। Text को select करके Ctrl+C करें या ZIP की source file खोलें |

## सामान्य read-only diagnostics

```bash
./bin/lab status
./bin/lab k get nodes
./bin/lab k -n kube-system get pods -o wide
./bin/lab k -n ksec-demo get deploy,rs,pods,svc,endpointslices
./bin/lab k -n ksec-demo get events --sort-by=.metadata.creationTimestamp
./bin/lab k -n ksec-demo describe deploy web
./bin/lab k -n ksec-demo describe pod approved
./bin/lab k -n ksec-demo logs deploy/web --tail=30
./bin/lab k -n ksec-demo get networkpolicy -o yaml
./bin/lab k -n ksec-demo describe quota team-budget
```

Outputs share करने से पहले names, endpoints, sensitive arguments और private identifiers हटाएँ। पहले failing layer ठीक करें, फिर उसी test को दोहराएँ।
