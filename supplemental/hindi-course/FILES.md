# Folder और file का पूरा नक्शा

**Project root** `~/Projects/kubernetes-security-engineering/supplemental/hindi-course`। किसी file का content देखने के लिए `cat` या `less` और बदलने के लिए `nano` इस्तेमाल करें। नीचे की files पहले से बनी हैं। GitHub पर file link खोलकर उसका पूरा text देख सकते हैं।

## 1. खुद से folder बनाने की practice

यह optional है। Git clone वाले working folder से अलग practice tree बनाएँ। Bash में commands चलाएँ।

```bash
mkdir -p "$HOME/k8s-study/my-practice"/{bin,notes,lessons,interview,practice,production,tests}
mkdir -p "$HOME/k8s-study/my-practice"/manifests/{01-access,02-pods,03-network,04-secrets,05-policy}
cd "$HOME/Projects/kubernetes-security-engineering/supplemental/hindi-course"
cat manifests/01-access/00-namespace.yaml
nano "$HOME/k8s-study/my-practice/manifests/01-access/00-namespace.yaml"
diff -u manifests/01-access/00-namespace.yaml "$HOME/k8s-study/my-practice/manifests/01-access/00-namespace.yaml"
```

नई file में cat से दिखा पूरा content वैसा ही लिखें। बाकी files को इसी तरीके से खोल सकते हैं। Practice tree पर live commands चलाने की जरूरत नहीं। नीचे के commands हमेशा cloned project से चलेंगे।

## 2. पढ़ाई और helpers

| Path | काम |
|---|---|
| README.md | शुरुआत, clickable lessons और 12 सप्ताह की योजना |
| lessons/01 से 12 | अलग-अलग chapters और commands |
| bin/install-minikube | checksum के बाद user-local installation |
| bin/lab | doctor, start, scoped kubectl, status, stop और अलग cleanup |
| bin/check | live positive और negative tests |
| bin/demo-secret | random sample बनाना और rotate करना |
| bin/offline-check | YAML और selected invariants की जाँच |
| bin/audit-review | synthetic events का local analysis |
| .gitignore | कुछ private files और reports को Git में जाने से रोकने में मदद। Commit से पहले review भी जरूरी है |

## 3. Manifests

| Folder | File | Content |
|---|---|---|
| 01-access | 00-namespace.yaml | ksec-demo और Restricted labels |
| 01-access | 01-identities.yaml | तीन ServiceAccounts |
| 01-access | 02-rbac.yaml | Role और RoleBinding |
| 01-access | 03-budget.yaml | LimitRange और ResourceQuota |
| 02-pods | 10-web.yaml | ConfigMap, Deployment और ClusterIP Service |
| 02-pods | 11-clients.yaml | approved और guest Pod |
| 03-network | 20-isolate.yaml | ingress और egress isolation |
| 03-network | 21-dns.yaml | CoreDNS rule |
| 03-network | 22-client-egress.yaml | client का outgoing traffic |
| 03-network | 23-web-ingress.yaml | approved client से web तक access |
| 04-secrets | 30-reader.yaml | read-only dummy mount |
| 05-policy | 40-require-owner.yaml | CEL validation |
| 05-policy | 41-bind-demo.yaml | सिर्फ demo namespace में enforcement |

## 4. Tests और records

- `tests/root-dry-run.yaml`, `tests/missing-owner.yaml` और `tests/valid-owner.yaml` को सिर्फ server dry-run में इस्तेमाल करें। कभी पूरे project पर recursive apply न करें।
- `practice/audit.jsonl` और `practice/release-review.csv` काल्पनिक data हैं। `production/audit-policy.example.yaml` API server की example file है। kubectl manifest नहीं है।
- `production/runbooks.md` और `production/review.csv` बदलाव और 35 controls की review के लिए हैं। `notes/template.md` और `notes/incident.md` को नई local copy बनाकर भरें।
- `interview/100-answers.txt` में मूल 100 प्रश्नों के English answers और `interview/scenarios.md` में 15 अलग practical cases हैं।
- `TROUBLESHOOTING.md` errors की जाँच, `SOURCES.md` official references और `FILES.md` यह नक्शा है। `reports/` पहली evidence command पर बनता है।
- इस repository में editable lessons और YAML source of truth हैं। पुराने generated HTML snapshots की duplicate copies नहीं रखी गई हैं।
