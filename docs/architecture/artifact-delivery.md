# Artifact delivery and trust

[Architecture index](README.md)

```mermaid
flowchart TB
  SRC[Reviewed source] --> BUILD[Isolated build]
  BUILD --> SCAN[Image scan and SBOM]
  SCAN --> CHECK{Meets release policy?}
  CHECK -->|No| FIX[Patch and rebuild]
  FIX --> BUILD
  CHECK -->|Yes| SIGN[Approved signer and provenance]
  SIGN --> REG[Registry digest]
  REG --> POLICY{Admission verifies trust?}
  POLICY -->|No| DENY[Reject deployment and investigate]
  POLICY -->|Yes| RUN[Restricted workload]
  RUN --> MON[Runtime and audit signals]
  MON --> FIX
```

A signature proves content integrity and approved origin only when verification checks the intended signer and trust policy. A signed image may still be vulnerable. Scanning, verified provenance, controlled registry permissions, digest promotion and runtime controls answer different questions.

The core repository includes a local blob-signing demonstration. A complete registry-backed signature admission flow is an optional platform integration and must be marked as untested until executed in an authorized environment.

Sources: [Sigstore](https://docs.sigstore.dev/), [SLSA](https://slsa.dev/), [Kubernetes image guidance](https://kubernetes.io/docs/concepts/security/security-checklist/).
