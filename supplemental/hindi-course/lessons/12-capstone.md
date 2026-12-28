# अंतिम project और interview rehearsal

**Assignment** एक छोटी team को internal web application देनी है। Support के पास limited visibility हो। Guest को web access न मिले। Application non-root चले। Configuration ownership और incident evidence दिखना चाहिए।

## नई lab बनाने का पूरा क्रम

पहले सप्ताह 01 की installation और permissions पूरी करें। नीचे का क्रम **नए lab** के लिए है। यदि इसी profile पर network policies पहले लग चुकी हैं तो `before` के बिना केवल अगले section का verification चलाएँ। किसी failure पर रुकें और troubleshoot करें।

```bash
./bin/lab doctor
./bin/lab start
/usr/bin/python3 bin/offline-check
./bin/lab k apply -f manifests/01-access/00-namespace.yaml
./bin/lab k apply -f manifests/01-access/01-identities.yaml
./bin/lab k apply -f manifests/01-access/02-rbac.yaml
./bin/lab k apply -f manifests/01-access/03-budget.yaml
./bin/check access
./bin/lab k apply -f manifests/02-pods/
./bin/check workload
./bin/check before
./bin/lab k apply -f manifests/03-network/
./bin/check network
./bin/demo-secret
./bin/lab k apply -f manifests/04-secrets/
./bin/check secret
./bin/lab k apply -f manifests/05-policy/40-require-owner.yaml
./bin/lab k apply -f manifests/05-policy/41-bind-demo.yaml
./bin/check policy
```

## Final verification और evidence

```bash
umask 077
mkdir -p reports
set -o pipefail
./bin/check all | tee reports/live-checks.txt
./bin/audit-review | tee reports/sample-review.txt
cp -n notes/template.md notes/local-capstone.md
```

हर test का exit status तुरंत जाँचें। Failed checks के बाद report को green न लिखें। Sample review को real incident evidence के तौर पर पेश न करें।

| मूल्यांकन | अंक | evidence |
|---|---|---|
| setup और version record | 10 | isolated context, node और CNI |
| RBAC | 15 | एक yes, तीन no और role explanation |
| workload hardening | 15 | UID, token, seccomp, denied dry-run |
| network | 20 | before, after, DNS और authorized path |
| Secret handling | 10 | mount check और rotation observation |
| admission | 10 | accepted और rejected example |
| detection और response | 10 | timeline और unknowns |
| supply chain और recovery | 10 | release decision और RPO/RTO exercise |

**अपना मानक** 80/100 और सभी critical checks pass करने का व्यक्तिगत लक्ष्य रखें। Unexpected admin grant, guest access या leaked Secret मिलने पर score से पहले उस issue को ठीक करें। यह self-assessment है।

## Portfolio में क्या रखें

एक sanitized README में business problem, boundaries, manifest map, positive और negative results, एक failure का root cause, rollback और बाकी production work लिखें। केवल आपकी खुद की lab में verified results ही दिखाएँ। Credentials, raw reports या account identifiers commit न करें। `interview/scenarios.md` में दिए cases बोलकर हल करें।

**Interview में कहना** “I built a local Kubernetes lab with scoped RBAC, Restricted Pod Security and Calico policies. I tested an allowed client and a denied client against the same Service. I also checked what the test could not prove.” इसका इस्तेमाल खुद lab पूरी करने के बाद ही करें।

## Pause और cleanup

रोज़ के अंत में केवल stop पर्याप्त है।

```bash
./bin/lab stop
```

फिर से शुरू करने के लिए `./bin/lab start` और उसके बाद `./bin/check all` चलाएँ। Pods और DNS को ready होने दें।

**सिर्फ जब lab का data हमेशा के लिए हटाना हो** पहले project notes और sanitized evidence सुरक्षित करें। अगली command सिर्फ `ksec-lab` profile, उसके workloads और lab kubeconfig को हटाती है। Docker, tools और project folder रहते हैं।

```bash
./bin/lab delete delete-ksec-lab
```

**आगे की पढ़ाई** पहले Linux और Kubernetes operations की कमियाँ दूर करें। फिर CKS के cluster setup, hardening, workload isolation, supply chain और runtime detection domains को अपनी evidence table से जोड़ें। अलग staging में high availability, backup restore, admission failure, certificate rotation और cloud access अभ्यास करें।
