# Production में बदलाव और recovery के runbooks

इनका उपयोग change plan और evidence बनाने के लिए करें। इन्हें live cluster पर copy-paste script की तरह न चलाएँ। हर environment में distribution, current configuration, data owner और recovery mechanism अलग होते हैं।

## 1. किसी existing cluster को सुरक्षित करना

1. **Discovery** cluster owner, version, provider boundary, data classification, workloads, public entry points, RBAC grants, privileged addons और backup dependencies की inventory बनाएँ। पुराने risk और immediate containment issues अलग करें।
2. **Recovery first** last known good config, restore proof, emergency access, dedicated maintenance window और communication plan तय करें। Backup के बिना disruptive change शुरू न करें।
3. **IAM और API** SSO और MFA, least privilege groups, API access restrictions, audit delivery तथा emergency access review करें। पुराना access हटाने से पहले दूसरे authorized admin से नई login path verify करें।
4. **Workloads** PSA को audit/warn से शुरू करें। Violations के owners तय करें। Non-root images और writable paths ठीक करें। फिर छोटे canary namespace में enforce करें। System namespaces पर blanket label न लगाएँ।
5. **Traffic** DNS, monitoring, health checks, cloud dependencies और callbacks की सूची बनाएँ। Required allow rules को पहले review और deploy करें। फिर सीमित scope में isolation और negative test करें। Lab के खाली namespace का default-deny-first क्रम production में blindly न अपनाएँ।
6. **Data और supply chain** KMS health, key recovery, backup, signed image digest, approved registry, CI permissions और dependency alerts review करें।
7. **Verification** error rates, latency, queue backlog, failed logins और denied connections की तुलना करें। पहले से तय rollback trigger लागू करें। Change record में sanitized proof जोड़ें।

## 2. Encryption और key rotation rehearsal

| चरण | क्या verify करना है | असफलता में निर्णय |
|---|---|---|
| शुरुआत | supported provider, KMS permissions, tested backup, old keys available | dependency missing हो तो rollout रोकें |
| staging | new write और old data read, multi-API-server compatibility | read failures पर known compatible setup बहाल करें |
| rollout | सभी API servers नई और पुरानी data पढ़ सकें, preferred write provider तय हो | mixed state में पुरानी key न हटाएँ |
| migration | supported migration से existing records का controlled rewrite, monitoring और retries | API या storage latency बढ़े तो batch रोकें |
| confirmation | provider proof, recovery rehearsal, पुराने backups की access | verification के बिना old key retirement न करें |

API से सामान्य Secret पढ़ लेना at-rest encryption का proof नहीं, क्योंकि authorised read पर decryption सामान्य है। Raw sensitive data को reports में न लिखें।

## 3. Recovery drill

- **Before** recovery owner, target RPO/RTO, snapshot ID, key version, distribution, etcd version, checksums और snapshot access अलग record करें। Snapshot का encryption और restore credentials भी protect करें।
- **Isolate** restore network को production API, storage endpoints और outbound automation से अलग करें। दो independent clusters एक ही production resources पर write न करें।
- **Validate** version-matched snapshot verification और supported restore procedure चुनें। Self-managed etcd में नए membership, volumes, certificate SANs, revision bump और watch cache invalidation पर official recovery guide देखें। Managed service में provider workflow चुनें।
- **Restore** control-plane state और encryption dependencies के बाद storage, workload data और external systems को application-consistent point पर लाएँ। Controllers को planned order में शुरू करें।
- **Measure** namespace inventory, RBAC, Secret readability without printing, PVC content integrity, DNS, network denials, synthetic transaction और telemetry verify करें। Actual data gap और recovery duration लिखें।
- **Close** security owner और service owner के साथ rollback/failback criteria review करें। Isolated copies को retention policy के अनुसार dispose करें। Findings और follow-up owner तय करें।

## 4. Access review और emergency access

Human identity को unique रखें। Ticket, time-limited grant, reason, independent approver, actions logged और expiry check तय करें। Break-glass access का अलग test करें। Shared admin kubeconfig को सामान्य support account न बनाएँ। Service accounts के लिए audience, bound token, trust policy, rotation और orphaned grant review करें।

## 5. Audit और detection acceptance

एक allowed read और एक expected denial generate करें। Audit में timestamp, subject, verb, namespace, status और audit ID से मिलाएँ। Ingestion delay देखें। Log collector बंद होने पर कौन alert पाएगा, यह तय करें। Runtime process, admission denial और cloud IAM action के लिए अलग source रखें। Evidence के लिए restricted archive, clock synchronization और deletion protection verify करें।

## 6. Upgrade day और rollback

Compatibility matrix में Kubernetes, API versions, CNI, CSI, CoreDNS, runtime, webhooks और policy versions रखें। Canary traffic और disruption budget verify करें। Rollback के लिए supported provider और backup recovery path चुनें। Kubernetes downgrade को सामान्य rollback न समझें। Runbook में pause conditions, owners और last successful rehearsal दर्ज करें।
