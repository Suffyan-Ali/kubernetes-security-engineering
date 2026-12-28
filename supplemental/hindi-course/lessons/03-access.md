# RBAC, ServiceAccounts और quotas

**काम** एक observer बनाइए जो केवल `ksec-demo` में Pods की सूची देख सके। उसे Secrets, Pod deletion या दूसरे namespaces का access नहीं मिलना चाहिए।

## चार files को समझें

- `00-namespace.yaml` namespace और Restricted Pod Security labels रखती है। इस lab में latest profile है। Production में tested minor version pin करें।
- `01-identities.yaml` में observer, web-sa और client-sa हैं। Token auto-mounting बंद है। ServiceAccount identity फिर भी मौजूद रहती है।
- `02-rbac.yaml` में Role permission की सूची है। RoleBinding उस सूची को observer से जोड़ती है। `apiGroups: [""]` core API group है। `pods/log` अलग subresource है।
- `03-budget.yaml` में LimitRange container को defaults देता है और ResourceQuota पूरे namespace का budget सीमित करता है। 100m CPU एक core का दसवाँ हिस्सा है। 64Mi memory 64 mebibytes है।

## Apply क्रम

```bash
cat manifests/01-access/02-rbac.yaml
./bin/lab k apply -f manifests/01-access/00-namespace.yaml
./bin/lab k apply -f manifests/01-access/01-identities.yaml
./bin/lab k apply -f manifests/01-access/02-rbac.yaml
./bin/lab k apply -f manifests/01-access/03-budget.yaml
./bin/lab k -n ksec-demo get sa,role,rolebinding,quota,limitrange
./bin/lab k -n ksec-demo describe quota team-budget
```

## पहले खुद permission जाँचिए

```bash
ACTOR=system:serviceaccount:ksec-demo:observer
./bin/lab k auth can-i list pods -n ksec-demo --as="$ACTOR"
./bin/lab k auth can-i get secrets -n ksec-demo --as="$ACTOR"
./bin/lab k auth can-i delete pods -n ksec-demo --as="$ACTOR"
./bin/lab k auth can-i list pods -n default --as="$ACTOR"
./bin/lab k -n ksec-demo get pods --as="$ACTOR"
./bin/check access
```

**Expected** पहले yes, फिर तीन no। `no` का shell exit status 1 अपेक्षित है। आखिरी get खाली सूची भी दे सकता है। `--as` यहाँ local admin द्वारा impersonation है। इससे एक identity की authorization जाँचते हैं। असली token login, identity provider या सभी group memberships का end-to-end test नहीं होता। Check script अगले lesson का Restricted policy dry-run भी करती है।

## Industry review

Role namespace में है। ClusterRole reusable है और nodes जैसे cluster resources भी define कर सकता है। RoleBinding के ज़रिए ClusterRole के namespaced rights एक namespace तक सीमित रह सकते हैं। ClusterRoleBinding बड़े scope का grant देती है। RBAC में grants जुड़ते हैं। किसी और binding का grant छोटा Role लगाकर वापस नहीं लिया जा सकता।

Permissions के review में `*`, secrets के list/watch, Pods create, exec, attach, nodes/proxy, impersonate, bind, escalate, ServiceAccount token creation, CSR approval और webhook changes अलग निकालें। Pod बनाने वाला user उसी namespace की mounted data या अधिक शक्तिशाली ServiceAccount तक पहुँच सकता है। Tenant के लिए केवल get secrets बंद करना पर्याप्त नहीं।

**अभ्यास** observer के लिए logs की मांग आई। अलग copy में सिर्फ `pods/log` का `get` जोड़ने का प्रस्ताव लिखें। Logs में sensitive data का risk और approval दर्ज करें। मूल manifest बदलने की जरूरत नहीं।

**Rollback** जरूरत हो तो केवल lab का binding हटाएँ। फिर observer का list भी no होना चाहिए। अगले lessons से पहले वापस apply करें।

```bash
./bin/lab k -n ksec-demo delete rolebinding observer-can-read-pods
./bin/lab k auth can-i list pods -n ksec-demo --as=system:serviceaccount:ksec-demo:observer
./bin/lab k apply -f manifests/01-access/02-rbac.yaml
./bin/check access
```
