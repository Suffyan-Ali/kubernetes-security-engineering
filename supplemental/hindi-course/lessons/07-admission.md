# Admission policy और governance

**लक्ष्य** केवल `ksec-demo` में नए या बदले गए ConfigMaps पर non-empty `owner` label अनिवार्य करें। कोई extra policy engine जरूरी नहीं। इस exercise के लिए Kubernetes 1.30+ में stable ValidatingAdmissionPolicy API और उसका admission plugin उपलब्ध होना चाहिए।

## पहले API देखिए

```bash
./bin/lab k api-resources --api-group=admissionregistration.k8s.io
./bin/lab k get namespace ksec-demo --show-labels
cat manifests/05-policy/40-require-owner.yaml
cat manifests/05-policy/41-bind-demo.yaml
```

`40` एक cluster-scoped policy है। यह core/v1 ConfigMaps पर CREATE और UPDATE के लिए CEL expression जाँचती है। `has` से optional labels की मौजूदगी पता चलती है। `41` binding `kubernetes.io/metadata.name: ksec-demo` के माध्यम से केवल इस namespace पर Deny लागू करती है। इस exercise में label का वास्तविक owner registry से मिलान नहीं होता।

## Rule और binding लगाएँ

```bash
./bin/lab k apply -f manifests/05-policy/40-require-owner.yaml
./bin/lab k get validatingadmissionpolicy ksec-owner.example.com -o yaml
./bin/lab k apply -f manifests/05-policy/41-bind-demo.yaml
./bin/check policy
```

Policy status में typeChecking warnings पढ़ें। यदि अभी binding propagate हो रही है तो कुछ seconds बाद check दोहराएँ। दोनों examples server dry-run में चलते हैं और cluster पर test objects नहीं छोड़ते।

```bash
./bin/lab k create --dry-run=server -f tests/valid-owner.yaml
./bin/lab k create --dry-run=server -f tests/missing-owner.yaml
```

**Expected** पहली request स्वीकार। दूसरी `KSEC_OWNER_REQUIRED` के साथ रुकनी चाहिए। किसी दूसरी वजह से Forbidden इस rule का proof नहीं है। Existing ConfigMaps को retroactively बदलने के लिए अलग inventory और remediation चाहिए।

## Production rollout का तरीका

1. Policy, unit examples और valid exception साथ review करें। Mutation defaults जोड़ सकती है। Validation अंतिम object की जाँच करती है।
2. पहले staging, फिर सीमित namespaces पर `[Warn, Audit]` से impact देखें। Approval के बाद `[Deny, Audit]` लागू करें। Warn और Deny साथ नहीं रखें।
3. Native CEL simple object rules के लिए उपयोगी है। Kyverno से image verification और resource policies, Gatekeeper से reusable ConstraintTemplates और Constraints पर विचार करें।
4. Webhook में certificate expiry, network connectivity, latency, timeout, replicas, failurePolicy और recovery access test करें। Fail-closed में webhook outage writes रोक सकता है। Fail-open में कुछ requests बिना जाँच के निकल सकती हैं।
5. CRD का schema, unknown fields, conversion webhook और controller RBAC जाँचें। Broad controller permissions के साथ untrusted inputs एक अलग risk हैं।
6. Policy bypass बदलने वाले roles, namespace labels, exemptions, webhook configuration और Git approvals पर audit alert रखें।

**Rollback, केवल lab** पहले binding हटाने से enforcement रुकता है। Exercise जारी रखनी हो तो उसे वापस लगाएँ।

```bash
./bin/lab k delete -f manifests/05-policy/41-bind-demo.yaml
./bin/lab k apply -f manifests/05-policy/41-bind-demo.yaml
./bin/check policy
```

**Interview** एक rule file Git में मौजूद है। क्या वह cluster को protect कर रही है? Deployment status, सक्रिय binding, namespace selector और expected deny test के बिना ऐसा निष्कर्ष नहीं निकाल सकते।
