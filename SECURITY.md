# Security policy

This repository contains educational Kubernetes security labs. Use owned, disposable environments and synthetic data. The primary lab binds the API to loopback and uses a separate kubeconfig.

## Reporting a problem

For a documentation defect or non-sensitive configuration issue, open an issue with the affected path, version, expected result and redacted reproduction. If a finding includes real credentials, personal data or an exploitable weakness in a third-party product, do not place those details in a public issue; use the vendor's published private security reporting process. Report a suspected exposed repository credential without repeating its value and rotate it through the issuing provider.

## Scope

`make verify` runs offline checks. Cluster behavior requires the integration workflow or the documented local tests. Reference and negative manifests must not be applied recursively. The wrapper prevents common targeting mistakes but does not constrain a user who can edit the kubeconfig or call kubectl directly.

## Updates

Review upstream advisories and version support before installation. Reviewed source hashes preserve the selected bytes; signature verification, patching and operational review are separate responsibilities. See the [production checklist](docs/production-checklist.md) and [validation report](docs/validation.md).
