# Git commit से चलती image तक

**Scenario** CI में एक image scan हुई। अगले दिन production में उसी tag का दूसरा digest चल रहा है। कल की report पर भरोसा करने से पहले यह साबित करें कि दोनों का content एक ही था।

## 1. Local evidence निकालें

```bash
/usr/bin/python3 bin/offline-check
./bin/lab k -n ksec-demo get pods -l app=web -o custom-columns='POD:.metadata.name,IMAGE:.spec.containers[0].image,ID:.status.containerStatuses[0].imageID'
./bin/lab k -n ksec-demo get deploy web -o jsonpath='{.spec.template.spec.containers[0].image}'
echo
```

Tag एक बदलने वाला नाम है। Digest content की पहचान है। ImageID runtime और platform पर निर्भर हो सकती है। Multi-architecture index और चुने गए architecture का manifest अलग digest रख सकते हैं। उन्हें registry की metadata से मिलाएँ। इस lab ने आसानी के लिए public BusyBox का version tag रखा है। इसे approved production digest मानकर promote न करें।

## 2. Optional Ubuntu scanner

पहले [Trivy की official installation](https://trivy.dev/docs/latest/getting-started/installation/) और अपने संगठन की approved package policy देखें। अगर Trivy installed है तो सीधे scan पर जाएँ। ये commands नई apt source जोड़ती हैं। Repository या key पहले से है तो उसे overwrite न करें।

```bash
sudo apt install -y gnupg
umask 077
mkdir -p reports
curl -fsSL https://aquasecurity.github.io/trivy-repo/deb/public.key -o reports/ksec-trivy-review.asc
gpg --show-keys --fingerprint reports/ksec-trivy-review.asc
```

Key fingerprint को trusted package approval से मिलाएँ। Verify न कर सकें तो scanner installation skip करें और नीचे का offline case हल करें।

```bash
gpg --dearmor < reports/ksec-trivy-review.asc | sudo tee /usr/share/keyrings/trivy.gpg >/dev/null
echo 'deb [signed-by=/usr/share/keyrings/trivy.gpg] https://aquasecurity.github.io/trivy-repo/deb generic main' | sudo tee /etc/apt/sources.list.d/trivy.list
sudo apt update
sudo apt install trivy
```

## 3. Image, configuration और SBOM

```bash
umask 077
mkdir -p reports
trivy --version
trivy config manifests/
trivy image --severity HIGH,CRITICAL docker.io/library/busybox:1.37.0
trivy image --format cyclonedx --output reports/busybox.cdx.json docker.io/library/busybox:1.37.0
python3 -c 'import json; a=json.load(open("reports/busybox.cdx.json")); print(a.get("bomFormat"),len(a.get("components",[])))'
```

Database download के लिए internet चाहिए। Findings की संख्या बदलती है। कुछ minimal images में package inventory कम हो सकती है। Zero findings का अर्थ zero risk नहीं। Report के साथ timestamp, database freshness और exact digest जोड़ें। प्रत्येक finding के लिए package, current version, fixed version, exposure और owner दर्ज करें। Fix के बाद rebuild और re-scan करें।

## 4. Offline release decision

`practice/release-review.csv` की तीन काल्पनिक releases खोलें।

```bash
cat practice/release-review.csv
```

Rule है कि reviewed commit, approved builder, verified signer, tested और deployed digest का मेल, SBOM और कोई unresolved critical finding नहीं होनी चाहिए। **Answer** A इस सीमित rule को पास करती है। B का digest अलग है। C में unknown builder और unresolved critical finding है। B और C को review तक रोकें। वास्तविक attestation verify करना और CSV में हाँ लिखा होना अलग बातें हैं।

## Production chain

1. **Git** MFA, branch protection, CODEOWNERS, mandatory review, secret scanning और dependency lockfiles। Exposed key revoke करें। केवल commit हटाना पर्याप्त नहीं।
2. **Build** untrusted pull requests के लिए अलग clean runner रखें। Production secrets या Docker socket न दें। Workflow dependencies को reviewed versions या commit पर pin करें। Short-lived OIDC credentials की audience और repository सीमित करें।
3. **Artifact** minimal supported base, non-root user, SBOM और signed SLSA provenance रखें। Signer की identity और issuer verify करें।
4. **Deploy** CI में Helm templates को production values के साथ render करें। Hooks, init containers, CRDs और RBAC के changes review करें। Admission पर approved registry, digest, issuer और origin की जाँच रखें। Tag को दोबारा build करके promote न करें।
5. **GitOps** Argo CD या Flux के source repo, destination namespaces, controller permissions और sync approvals सीमित रखें। Drift detect करें और emergency manual fix को approved change में वापस जोड़ें।

**Tool template** यह केवल अपनी approved signed image के लिए है। पहले IMAGE_REF में registry सहित @sha256 digest, SIGNER में exact trusted identity और ISSUER में OIDC issuer सेट करें। BusyBox demo के लिए कोई signer मानकर न चलें।

```bash
cosign verify --certificate-identity "${SIGNER:?set approved identity}" --certificate-oidc-issuer "${ISSUER:?set trusted issuer}" "${IMAGE_REF:?set approved image digest}"
```

**Interview** क्या signed image में vulnerability हो सकती है? हाँ। Signature और trusted signer से artifact का origin और integrity जाँचते हैं। Content risk के लिए scanning, secure build और review भी चाहिए।
