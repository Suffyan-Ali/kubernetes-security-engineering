# Audit, runtime monitoring और incident response

**आज की समस्या** observer को पहले दो बार Secret पढ़ने से रोका गया। कुछ मिनट बाद वही identity सभी Secrets की list पढ़ सकी। किस evidence की जरूरत है?

## 1. Offline incident drill

```bash
cat practice/audit.jsonl
./bin/audit-review
cat production/audit-policy.example.yaml
```

यह synthetic dataset है। यह आपके live cluster का log नहीं है। छह records में एक routine Pod list है। Script पाँच events review के लिए निकालती है।

| UTC | संकेत | अगला सवाल |
|---|---|---|
| 09:01:04 और 09:01:10 | दो बार 403 | सामान्य permission test या अनपेक्षित request? |
| 09:04:08 | ci-example ने binding बनाई | कौन-सा subject और role था? approved change मिला? |
| 09:06:14 | support-example की exec session | किस ticket और Pod से जुड़ी थी? |
| 09:07:20 | observer की Secrets list सफल | क्या permission जानबूझकर दी थी? कौन सा data प्रभावित था? |

**सही निष्कर्ष** आखिरी request महत्वपूर्ण है। पहले वाली binding उसका कारण हो सकती है। Metadata से अकेले roleRef, actual payload, exfiltration या malicious intent साबित नहीं होते। Review के लिए live bindings, Git history, change ticket और workload logs की जरूरत है। `notes/incident.md` में facts और hypotheses अलग लिखें।

## 2. अपनी lab की स्थिति देखें

```bash
./bin/lab k -n ksec-demo get events --sort-by=.metadata.creationTimestamp
./bin/lab k -n ksec-demo logs deploy/web --tail=20
./bin/lab k -n ksec-demo get rolebindings -o wide
./bin/check access
```

Pod logs खाली हो सकते हैं। Kubernetes Events troubleshooting के लिए हैं। API audit records user, verb, object और result जोड़ते हैं। Falco या Tetragon जैसे runtime tools process और kernel activity देखते हैं। Network flow logs source, destination और policy verdict समझाते हैं। एक source अकेले पूरी कहानी नहीं बताता।

## 3. Production logging का design

`production/audit-policy.example.yaml` API server की example configuration file है। **इसे kubectl apply न करें।** Self-managed cluster में deployment method के अनुसार policy file mount, audit-policy-file, log या webhook backend, rotation, disk budget और delivery alerts की जरूरत है। Managed cluster में provider logging settings देखें। Metadata level bodies नहीं रखता। URI, usernames और अन्य metadata भी संवेदनशील हो सकते हैं। Logs की access और retention सीमित रखें।

Runtime tools को host permissions की जरूरत पड़ सकती है। इन्हें restricted lab namespace में broad privileges देकर install न करें। पहले staging में nodes, kernel support, driver, overhead, permissions और update path review करें। सामान्य behavior के अनुसार rule tune करें। Runtime alert पर blind deletion से evidence खो सकता है।

## 4. Incident के दौरान क्रम

1. **Validate** alert time, timezone, namespace, Pod UID, node, image digest, owning controller, caller और business impact दर्ज करें।
2. **Contain** authorized response procedure के तहत network paths और credentials नियंत्रित करें। सभी matching allow policies और active connections जाँचें। Cordon नए scheduling decisions रोकता है, चालू Pod का network बंद नहीं करता।
3. **Preserve** तत्काल खतरा संभालते हुए audit, runtime और flow records सुरक्षित रखें। Access log, timestamps और integrity evidence रखें। बिना जरूरत Secret contents इकट्ठा न करें।
4. **Recover** reviewed source, patched image और नई credentials से restore करें। Node integrity पर संदेह हो तो trusted rebuild का रास्ता लें।
5. **Verify** original scenario के positive और negative checks, service health और monitoring दोहराएँ। Timeline, cause, owner और follow-up लिखें।

**Interview** क्या CPU spike compromise का प्रमाण है? नहीं। Traffic, scheduled training, process lineage, image change और outbound destinations से मिलान पहले होगा।
