# 22 · Incident response, controlled attack scenarios and forensics

**Level:** Expert | **Suggested time:** 6 hours

## Concepts and subtopics

Prepare for compromised workload, suspicious API identity, malicious artifact, leaked credential, excessive access, exposed service, unexpected egress or node compromise. IR phases: preparation, detection/analysis, containment, eradication, recovery, lessons learned. Establish incident commander, severity, business impact, authorization, legal/communications contacts and evidence chain of custody. Preserve relevant logs and metadata with timestamps, hashes, restricted storage; do not casually exec into suspected real workloads or modify evidence. Capture object metadata, image digest, events, audit and runtime/flow records, node and cloud logs; avoid full Secret values. Risk-based containment: isolate traffic with targeted CNI/cloud control, stop deployment/rollout, revoke bindings or identity sessions, rotate affected credentials, quarantine/replace nodes. NetworkPolicy is additive; default-deny alone does NOT override existing allow rules. Host networking and node compromise need out-of-band controls. Do not delete workload before evidence collection unless immediate harm requires it. Recovery from trusted image and config, restore/patch, validate behavior and monitor recurrence.

## Files in this module

- `workload.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `quarantine.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `recovery.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Benign simulated incident: unauthorized Pod reaches a fictional web service, then quarantine by policy change.
```bash
D=modules/22-incident-response
k apply -f "$D/workload.yaml"
k -n ks-incident wait --for=condition=Ready pod --all --timeout=120s
k -n ks-incident exec client -- wget -qO- -T 3 http://web:8080
mkdir -p evidence/22-incident-response
k -n ks-incident get pods -o wide > evidence/22-incident-response/pods.txt
k -n ks-incident get events --sort-by=.metadata.creationTimestamp > evidence/22-incident-response/events.txt
sha256sum evidence/22-incident-response/*.txt > evidence/22-incident-response/hashes.sha256
k apply -f "$D/quarantine.yaml"
IP="$(k -n ks-incident get svc web -o jsonpath='{.spec.clusterIP}')"
k -n ks-incident exec client -- wget -qO- -T 3 "http://$IP:8080"
```
Expected initial success then failure after propagation. No earlier allow policies are present in this module. Record exact UTC times and context, verify other namespaces unaffected. Remediate with approved list and DNS, using recovery.yaml:
```bash
k apply -f "$D/recovery.yaml"
k -n ks-incident exec client -- wget -qO- -T 3 http://web:8080
k -n ks-incident get networkpolicy
```
Success now requires authorized client label and DNS. In a real incident recovery also requires trustworthy image, rotated credentials, root cause fix and approval. This is safe containment simulation, not exploit execution.

## Controlled attack scenario, misconfiguration and remediation

A compromise could result in unexpected access, egress or credential exposure; simulate only local benign connectivity and denied access. Do not steal credentials, exploit real CVEs, scan external targets, create persistence or attempt host escape. Review app/identity/node compromise as tabletop scenarios; distinguish containment from eradication.

## Troubleshooting

Quarantine ineffective: inventory all matching allow policies and network paths, hostNetwork and DNS, podSelector, CNI enforcement; use authorized cloud/node isolation if necessary. Evidence missing: preserve collector state, timestamp, retention and source integrity; don't change timestamps. Recovery fails: verify trusted image/config, DNS, app readiness, API auth and credential rotation.

## Industry use case and production recommendations

SOC/playbook integrates EDR, audit, registry, CI, IAM and flow logs; run tabletop, establish RACI and escalation, preserve evidence securely, define emergency isolation authority and tested credential rotation. Postmortem without blame, root cause and corrective actions, residual risk and verified improvement.

## Interview and scenario-based Q&A

**Q1. What is first action after an alert?**  
Validate and scope, preserve evidence, assess severity, contain based on ongoing impact; follow authorized incident procedure.

**Q2. Why not delete Pod immediately?**  
May lose volatile evidence and obscure cause; balance evidence with immediate containment needs.

**Q3. Does deny-all override another NetworkPolicy allow?**  
No, standard policies are additive. Review all allowed flows or use appropriate stronger isolation.

**Q4. Node compromise suspected. Recovery?**  
Isolate node, preserve evidence, revoke/rotate affected identities and replace from trusted image; verify no lateral impact.

## Assignment and evidence

Complete templates/incident.md using the synthetic incident. Include timeline, containment proof, evidence hashes, recovery acceptance tests, corrective actions and tabletop of leaked CI credential.

Document in `evidence/22-incident-response/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-incident after capturing redacted evidence.

## Further reading

- https://kubernetes.io/docs/concepts/security/security-checklist/
- https://kubernetes.io/docs/concepts/services-networking/network-policies/
- https://csrc.nist.gov/pubs/sp/800/61/r3/final
