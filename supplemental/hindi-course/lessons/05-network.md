# NetworkPolicy को वास्तविक traffic से साबित करें

**उद्देश्य** दोनों clients एक ही namespace में हैं। दोनों को DNS मिलना चाहिए। सिर्फ approved को web तक TCP 8080 पर पहुँचना चाहिए। कोई सार्वजनिक port खोलने की ज़रूरत नहीं है।

## Step A • policy से पहले

```bash
./bin/lab k -n kube-system get pods -l k8s-app=kube-dns --show-labels
./bin/lab k -n ksec-demo get pods --show-labels
./bin/lab k -n ksec-demo get networkpolicy
./bin/check workload
./bin/check before
```

दोनों clients को KSEC_OK मिलना चाहिए। यदि पहले से चार rules हैं तो सीधे Step C पर जाएँ। Baseline fail होने पर पहले readiness, Service selector और EndpointSlices ठीक करें।

## Step B • दोनों दिशाओं को सीमित करना

```bash
./bin/lab k apply -f manifests/03-network/20-isolate.yaml
./bin/lab k apply -f manifests/03-network/21-dns.yaml
./bin/lab k apply -f manifests/03-network/22-client-egress.yaml
./bin/lab k apply -f manifests/03-network/23-web-ingress.yaml
./bin/lab k -n ksec-demo get networkpolicy
./bin/lab k -n ksec-demo describe networkpolicy web-from-approved
```

1. `20` सभी Pods को ingress और egress दोनों के लिए isolate करता है। यह इस namespace में matching traffic का आधार है।
2. `21` client Pods को kube-system के CoreDNS Pods तक UDP और TCP 53 की अनुमति देता है। एक ही peer में namespaceSelector और podSelector का मतलब दोनों शर्तें सही हों। अलग-अलग peers लिखने पर नियम अधिक खुला हो सकता है।
3. `22` दोनों clients को web तक 8080 पर egress देता है। इससे ingress के फैसले का असर अलग से दिखता है।
4. `23` web पर सिर्फ approved client का ingress स्वीकार करता है। Label बदलने की permission को भी सुरक्षित रखना होगा। सामान्य Pod label मजबूत cryptographic identity नहीं है।

## Step C • नया connection खोलकर test करें

```bash
./bin/check network
./bin/lab k -n ksec-demo exec guest -- nslookup web.ksec-demo.svc.cluster.local
./bin/lab k -n ksec-demo exec approved -- wget -T 4 -qO- http://web:8080/
```

| जाँच | सही परिणाम |
|---|---|
| approved से Service IP | KSEC_OK |
| approved से पूरा DNS नाम | KSEC_OK |
| guest से उसी IP पर HTTP | timeout अपेक्षित |
| guest से DNS query | Service IP मिलना चाहिए |

Check timeout से पहले approved की सफलता देखता है। Guest का कोई भी error pass नहीं होता। Policy propagation को थोड़ा समय दें। यदि CNI timeout के बजाय reject देता है तो result manually जाँचें। DNS cache, NodeLocal DNS या अलग cluster domain होने पर अपनी DNS topology से मिलाएँ।

## Traffic का फैसला कैसे हुआ

जब source egress और destination ingress दोनों isolated हों तो दोनों की अनुमति चाहिए। एक direction में अलग NetworkPolicies की अनुमतियाँ जुड़ती हैं। बाद में बनाया deny-all पहले से मिली अनुमति नहीं हटाता। पहले से खुले connections का व्यवहार plugin पर निर्भर हो सकता है।

**Practice change** web की अनुमति वापस लेकर दोनों clients का block जाँचें। केवल इस lab में करें। आखिर में rule बहाल करें।

```bash
./bin/lab k delete -f manifests/03-network/23-web-ingress.yaml
./bin/lab k -n ksec-demo exec approved -- wget -T 4 -O- http://web:8080/
./bin/lab k apply -f manifests/03-network/23-web-ingress.yaml
./bin/check network
```

**Industry extension** external user से traffic के लिए Gateway या Ingress controller, certificates, allowed hosts, authentication, rate limits और backend TLS review करें। Gateway API के cross-namespace references के लिए ReferenceGrant का scope देखें। Service mesh में mTLS पहचान और encryption देता है। Authorization policy तय करती है कौन सा workload किस endpoint को call करे। Standard NetworkPolicy HTTP path, user login या साधारण FQDN filtering नहीं करती। External services के लिए egress proxy या supported CNI feature चुनें। DNS की अनुमति भी data leakage के लिए review करें।
