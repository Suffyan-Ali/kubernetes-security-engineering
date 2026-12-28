# Incident response evidence flow

[Architecture index](README.md)

```mermaid
flowchart TD
  ALERT[Audit, network, application or runtime signal] --> TRIAGE{Confirmed incident?}
  TRIAGE -->|No| TUNE[Document finding and tune detection]
  TRIAGE -->|Yes| EVIDENCE[Preserve evidence and timeline]
  EVIDENCE --> CONTAIN[Contain workload or identity]
  CONTAIN --> FIX[Remove cause and rotate affected credentials]
  FIX --> RESTORE[Recover from trusted state]
  RESTORE --> VERIFY{Allowed and denied tests pass?}
  VERIFY -->|No| FIX
  VERIFY -->|Yes| REVIEW[Review root cause, owners and follow-up]
  REVIEW --> TUNE
```

The controlled lab uses benign HTTP requests to a local service. It verifies continued healthy access from an approved client and rejection of an unapproved path. Standard Kubernetes NetworkPolicies combine allowed traffic; a newly added default-deny policy does not override another matching allow rule. Effective containment requires reviewing the complete policy set and any node/host-network bypass paths.

See [incident module](../../modules/22-incident-response/README.md) and [incident template](../../templates/incident.md).
