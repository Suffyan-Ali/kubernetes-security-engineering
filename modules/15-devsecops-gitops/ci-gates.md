# Delivery contract
1. PR: branch protection, secret scan, YAML schema, lint, policy, IaC scan.
2. Build: approved dependency sources, isolated runner, pinned base digest, SBOM.
3. Image: CVE gate, evidence and exception expiry.
4. Release: signed digest and provenance; verify against approved identity.
5. Deploy: limited namespace identity; admission and positive/negative tests.
6. Operate: drift, runtime alerts, rescanning and rollback.
