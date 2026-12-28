# एक application को सीमित permissions में चलाना

**लक्ष्य** app किसी root user, writable image, API token या खुले external port पर निर्भर न हो।

## YAML को ऊपर से नीचे पढ़ना सीखें

`apiVersion` object का API और version है। `kind` से उसका प्रकार पता चलता है। `metadata` में नाम, namespace और labels हैं। `spec` में desired configuration है। `---` अगला object शुरू करता है। Deployment की actual Pod settings `spec.template.spec` के अंदर हैं।

```bash
cat manifests/02-pods/10-web.yaml
cat manifests/02-pods/11-clients.yaml
./bin/lab k apply --dry-run=server -f manifests/02-pods/
./bin/lab k apply -f manifests/02-pods/
./bin/check workload
./bin/lab k -n ksec-demo get deploy,rs,pods,svc -o wide
./bin/lab k -n ksec-demo get endpointslices -l kubernetes.io/service-name=web
```

ConfigMap में `index.html` है। Deployment उसे `/www` पर read-only mount करके BusyBox httpd को 8080 पर चलाती है। Service के `app: web` selector से ready endpoint मिलता है। Clients `approved` और `guest` का काम test traffic भेजना है। दोनों standalone practice Pods हैं। Production में long-running clients सामान्यतः controller से चलेंगे।

| Field | क्यों और कैसे verify करें |
|---|---|
| runAsNonRoot और UID 10001 | root पर start रोकें। `id -u` देखें |
| allowPrivilegeEscalation false | process को exec से नई privileges मिलने से रोकने में मदद। NoNewPrivs देखें |
| capabilities drop ALL | अतिरिक्त Linux powers हटाएँ। CapEff देखें |
| seccomp RuntimeDefault | runtime का syscall filter अपनाएँ। यह runtime पर निर्भर है |
| readOnlyRootFilesystem | image की filesystem read-only। अलग mounted volumes की permissions अलग हैं |
| automountServiceAccountToken false | default API credential mount नहीं। explicit token volumes भी review करें |
| requests और limits | scheduling और resource consumption का budget |
| readinessProbe | तैयार app को Service traffic। यह authentication नहीं है |

## Process की असली स्थिति जाँचें

```bash
./bin/lab k -n ksec-demo exec deploy/web -- id
./bin/lab k -n ksec-demo exec deploy/web -- grep -E 'Uid|CapEff|NoNewPrivs|Seccomp' /proc/1/status
./bin/lab k -n ksec-demo exec deploy/web -- sh -c 'if touch /ksec-proof 2>/dev/null; then echo UNEXPECTED_WRITE; rm -f /ksec-proof; else echo WRITE_DENIED; fi'
./bin/lab k -n ksec-demo exec deploy/web -- sh -c 'grep " / " /proc/1/mountinfo | head -n 1'
./bin/check access
```

**Expected** UID 10001, CapEff के bits शून्य, NoNewPrivs 1, seccomp filter प्रायः 2। WRITE_DENIED सिर्फ write failure दिखाता है। non-root file permissions भी इसका कारण हो सकती हैं। Mount options में `ro` की पुष्टि करें।

## Negative test में Pod बनाए बिना rejection देखें

```bash
cat tests/root-dry-run.yaml
./bin/lab k create --dry-run=server -f tests/root-dry-run.yaml
```

**यहाँ Forbidden और violates PodSecurity सही परिणाम हैं।** File में UID 0 और runAsNonRoot false हैं। इसे normal apply न करें। Privileged profile unrestricted है। Baseline सामान्य जोखिम रोकता है पर root को हमेशा नहीं रोकता। Restricted Linux पर non-root, capabilities, seccomp और privilege escalation की सख्त जाँच जोड़ता है। PSA में warn, audit और enforce अलग हैं। Deployment submit हो जाना भी Pod बनने का प्रमाण नहीं है।

**Production** init, sidecar और ephemeral containers भी review करें। Writable scratch आवश्यक हो तो आकार सीमित emptyDir दें। Read-only root को पूरी तरह खोलना पहली प्रतिक्रिया न हो। अलग trust level के workloads के लिए sandboxed runtime, RuntimeClass या dedicated cluster की जरूरत evaluate करें।

**Checkpoint** अगले सप्ताह के लिए अभी `./bin/check before` चलाएँ। नए lab में दोनों clients के लिए KSEC_OK आना चाहिए। यदि पहले से policies लगी हैं तो इस baseline test को दोहराने के लिए उन्हें हटाना आवश्यक नहीं है।
