# Kubernetes Security • Ubuntu practical course

एक छोटा उदाहरण समझिए। आपकी टीम ने एक internal web service बनाई है। Support को Pods देखने हैं। उसे Secrets या delete की permission क्यों मिले? अगला सवाल है कि अगर उसी cluster में कोई दूसरा Pod हो तो क्या वह आपकी service खोल सकता है? इस course में आप दोनों सवालों का जवाब अलग-अलग test से देंगे।

**लक्ष्य** एक सीमित application environment बनाना, उसके controls परखना और अपनी बात evidence के साथ interview में समझाना। Ubuntu के लिए explanations हिंदी में हैं। YAML, terminal और interview answers English में हैं।

## शुरुआत यहाँ से करें

इस optional Hindi course का अपना Minikube lab है। मुख्य English course kind का उपयोग करता है। दोनों की files, profile और kubeconfig अलग हैं। Commands इस directory से चलाएँ:

```bash
# From the cloned repository root:
cd supplemental/hindi-course
sudo apt install -y ca-certificates curl python3 python3-yaml
chmod u+x bin/*
/usr/bin/python3 bin/offline-check
./bin/audit-review
```

**पहली सफलता** checker में `PASS 20 lab objects` और audit review में 5 synthetic events। इन दोनों को Docker या Kubernetes की जरूरत नहीं। Live setup के लिए [Lesson 01](lessons/01-ubuntu.md) पढ़ें। Offline expected results वास्तविक cluster की testing का प्रमाण नहीं हैं।

नए terminal में अपने checkout के अनुसार path चुनें:

```bash
cd "$HOME/Projects/kubernetes-security-engineering/supplemental/hindi-course"
export PATH="$HOME/.local/bin:$PATH"
```

## Lesson navigation

| क्रम | Lesson |
|---|---|
| 01 | [Ubuntu और isolated lab](lessons/01-ubuntu.md) |
| 02 | [Architecture और threat model](lessons/02-architecture.md) |
| 03 | [Access control](lessons/03-access.md) |
| 04 | [Workload hardening](lessons/04-workloads.md) |
| 05 | [Network isolation](lessons/05-network.md) |
| 06 | [Secrets](lessons/06-secrets.md) |
| 07 | [Admission policies](lessons/07-admission.md) |
| 08 | [Supply chain](lessons/08-supply-chain.md) |
| 09 | [Detection](lessons/09-detection.md) |
| 10 | [Control plane और recovery](lessons/10-control-plane.md) |
| 11 | [Compliance, cloud और AI](lessons/11-compliance-cloud.md) |
| 12 | [Capstone](lessons/12-capstone.md) |

[100 interview answers](interview/100-answers.txt) · [15 scenarios](interview/scenarios.md) · [File map](FILES.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Production runbooks](production/runbooks.md) · [Official sources](SOURCES.md) · [Supporting materials](../README.md) · [Main course](../../README.md)

## हर सप्ताह की study routine

पाँच दिन, रोज़ 45–75 मिनट का सुझाव है। समय कम हो तो एक सप्ताह को दो में बाँटें। अगले lesson से पहले पिछला checkpoint पूरा करें।

1. **सोमवार** समझें कि किस resource की रक्षा करनी है और किसे access चाहिए। अपनी भाषा में पाँच lines लिखें।
2. **मंगलवार** file खोलें। हर महत्वपूर्ण field का मतलब समझें। एक बार खुद YAML लिखें।
3. **बुधवार** lab चलाएँ। पहले तय करें कि किस request को अनुमति मिलनी चाहिए और किसे रुकना चाहिए।
4. **गुरुवार** परिणाम की जाँच करें। अगर test fail हुआ तो एक समय में एक चीज़ बदलें। फिर पुरानी स्थिति बहाल करें।
5. **शुक्रवार** interview questions बोलकर समझाएँ। एक answer 45–60 seconds में दें। अपनी notes में command, evidence और limitation दर्ज करें।

## 12 सप्ताह का रास्ता

| सप्ताह | पढ़ाई | आप क्या साबित करेंगे | Interview bank |
|---|---|---|---|
| 01 | Ubuntu, Docker, Minikube, files | सही lab और node Ready | 1–2, 5–6 |
| 02 | Architecture, TLS, Linux, threat model | API और application traffic का अंतर | 9, 11–12, 15–16 |
| 03 | RBAC, ServiceAccounts, quotas | observer का सीमित access | 3–4, 10, 49, 54 |
| 04 | Pod Security, seccomp, isolation | non-root service और rejected Pod | 8, 25, 28, 31, 37–40, 50, 86 |
| 05 | NetworkPolicy, DNS, mTLS | approved पास और guest block | 7, 17–20, 24, 29 |
| 06 | Secrets, KMS, storage | value दिखाए बिना mount की जाँच | 13–14, 57, 97 |
| 07 | Admission, CEL, policy governance | owner field enforced | 41–48, 51–53, 55–56, 58–60 |
| 08 | Images, CI/CD, GitOps | build से running image तक evidence | 32, 61–80 |
| 09 | Audit, runtime detection, incident | संदिग्ध events की timeline | 21–23, 26–27, 30, 33–36, 93–95 |
| 10 | Control plane, nodes, backup, recovery | key और restore dependencies | 5–6, 12, 15–16, 81–83 |
| 11 | Compliance, cloud, tenants, GPU | shared responsibility और data boundaries | 84–85, 87–92, 96–100 |
| 12 | Capstone और mock interview | दोबारा चलने वाली security review | सभी 100 |

## अपनी पहली file खुद बनाइए

```bash
mkdir -p notes
cp -n notes/template.md notes/local-01.md
nano notes/local-01.md
```

`Ctrl+O` फिर Enter से save करें। `Ctrl+X` से बाहर आएँ। YAML में tabs की जगह spaces रखें। File दोबारा बनाकर सीखना हो तो `less manifests/01-access/00-namespace.yaml` से पढ़ें, `nano notes/local-namespace.yaml` में लिखें और `diff -u manifests/01-access/00-namespace.yaml notes/local-namespace.yaml` से मिलाएँ। कोई output नहीं आने का मतलब files एक जैसी हैं।

## सुरक्षा की सीमा

सिर्फ अपने disposable local cluster पर अभ्यास करें। `./bin/lab k` इस lab का kubectl है। सभी examples project root से चलाएँ। Production में इन commands या example values को सीधे लागू न करें। Lab का अपना profile, kubeconfig और namespace है। फिर भी cluster-admin वाला laptop सुरक्षित रखना आपकी जिम्मेदारी है। असली keys, passwords, kubeconfig, raw logs या customer data कभी project में न रखें।

**साथ की सामग्री** `lessons/` में 12 lessons, `interview/` में 100 answers और नए scenarios, `production/` में checklist व runbooks, `notes/` में अपना record और `FILES.md` में हर file का काम मिलेगा। Markdown lessons GitHub में सीधे पढ़ सकते हैं।
