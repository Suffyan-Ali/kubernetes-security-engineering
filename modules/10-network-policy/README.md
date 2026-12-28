# 10 · NetworkPolicy, CNI, DNS and lateral movement prevention

**Level:** Intermediate | **Suggested time:** 6 hours

## Concepts and subtopics

NetworkPolicy is an L3/L4 allow-list mechanism for Pod ingress and egress. Policies are additive; once selected by a policy for a direction, traffic must match an allowed rule (both source egress and destination ingress if both isolated). Empty podSelector selects all Pods in its namespace. podSelector in a peer refers to its namespace unless combined with namespaceSelector in the same element (AND; separate elements are OR). ipBlock semantics can vary with NAT/service translation. DNS typically needs explicit UDP/TCP 53 egress to CoreDNS. CNI must enforce NetworkPolicy; API object existence is not proof. Kubernetes policy does not inherently encrypt traffic, filter HTTP paths, enforce policy for host-networked workloads or implement FQDN rules. Dedicated CNI-specific GlobalNetworkPolicy, Cilium L7/FQDN policy, Hubble, Calico flow visibility and service mesh mTLS complement standard policies. Distinguish north-south vs east-west traffic, ClusterIP/NodePort/LoadBalancer, IP routing, kube-proxy, endpoints and DNS. Block unauthorized internet egress and cloud metadata paths according to provider context.

## Files in this module

- `workloads.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `default-deny.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `dns.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `allow-web.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Deploy server, approved and unapproved client:
```bash
D=modules/10-network-policy
k apply -f "$D/workloads.yaml"
k -n ks-network wait --for=condition=Ready pod --all --timeout=180s
k -n ks-network exec approved -- wget -qO- -T 3 http://web:8080
k -n ks-network exec unapproved -- wget -qO- -T 3 http://web:8080
```
Both should initially succeed. If not, fix the network before proceeding. Apply default-deny and DNS, test by IP rather than confusing DNS denial with service denial:
```bash
IP="$(k -n ks-network get svc web -o jsonpath='{.spec.clusterIP}')"
k apply -f "$D/default-deny.yaml"
k apply -f "$D/dns.yaml"
k -n ks-network exec approved -- nslookup web
k -n ks-network exec approved -- wget -qO- -T 3 "http://$IP:8080"
```
DNS should resolve; HTTP should fail (policy propagation can take seconds). Apply explicit allowed flows:
```bash
k apply -f "$D/allow-web.yaml"
k -n ks-network exec approved -- wget -qO- -T 3 http://web:8080
k -n ks-network exec unapproved -- wget -qO- -T 3 "http://$IP:8080"
k -n ks-network get networkpolicy
scripts/test-network
```
Approved succeeds, unapproved fails, and script asserts both. Keep actual service endpoints running while testing so timeout cannot be misinterpreted as a policy win. Confirm `k -n ks-network get endpointslice -l kubernetes.io/service-name=web`.

## Controlled attack scenario, misconfiguration and remediation

An unapproved workload can reach a sensitive service in a flat network. Baseline requests to only your benign local web service demonstrate lack of segmentation; restrict ingress and egress then re-test. No network scanning or traffic to external targets. Control label mutation rights so a tenant cannot self-label as approved.

## Troubleshooting

If both requests succeed after deny, verify CNI readiness/enforcement, namespace selectors, Pod labels, overlapping policies and policy propagation. If both fail, inspect endpoints, ports, service DNS, DNS labels, ingress AND egress. Check k get pods -n calico-system and tigera-operator; inspect policy and CNI logs. Do not resolve by deleting all policies.

## Industry use case and production recommendations

Default-deny per application namespace and allow known service flows; maintain DNS and platform allow-lists, protect selectors, monitor flows and egress, use mTLS for encryption and authentication, private endpoints and cloud firewall/SG controls. Use NetworkPolicy tests in CI and canary rollout. FQDN and L7 require compatible extensions; test them explicitly.

## Interview and scenario-based Q&A

**Q1. Do NetworkPolicies work without a supporting CNI?**  
No. Verify dataplane behavior, not just YAML acceptance.

**Q2. Ingress vs egress?**  
Ingress controls inbound flows to selected Pods; egress controls outbound flows from selected Pods.

**Q3. Why allow DNS separately?**  
Default-deny egress blocks DNS; permit approved resolver TCP and UDP 53 only.

**Q4. Both clients time out after applying allow rules. What check?**  
CNI, endpoints, DNS, port, label selectors and both source egress/destination ingress policy.

## Assignment and evidence

Draw traffic flows and produce a test matrix (approved, unapproved, DNS). Add a new client label and test policy; document why label governance matters.

Document in `evidence/10-network-policy/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-network

## Further reading

- https://kubernetes.io/docs/concepts/services-networking/network-policies/
- https://docs.tigera.io/calico/latest/about/
- https://docs.cilium.io/en/stable/security/policy/
