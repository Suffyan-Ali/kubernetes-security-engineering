# 14 · Cryptographic signing, attestations and supply-chain trust

**Level:** Advanced | **Suggested time:** 5 hours

## Concepts and subtopics

Scanning asks what vulnerabilities are known. Signing asks whether content came from an authorized signer and was unchanged. Attestations express claims (SBOM, provenance, build inputs, builder identity); a signature over false claims is still a false claim unless the issuer and build system are trusted. Sigstore Cosign supports key-based and keyless signing; keyless uses short-lived identity certificates (Fulcio), transparency log (Rekor) and verification of identity AND OIDC issuer. For private environments use appropriate key management and transparency requirements. SLSA provenance describes build origin and process; in-toto attestations and admission verification can enforce trust. Use digest references, trusted identity patterns, registry access controls, signed promotion, verified SBOM and builder isolation. Do not use an arbitrary public key from the same untrusted artifact location.

## Files in this module

- `trust-policy-template.md` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Install Cosign from verified official releases; record version. This fully local blob test teaches signature verification; it is not container registry signing.
```bash
mkdir -p .private/signing
chmod 700 .private/signing
printf 'approved release sample\n' > .private/signing/artifact.txt
cd .private/signing
umask 077
cosign generate-key-pair
cosign sign-blob --key cosign.key --tlog-upload=false --bundle artifact.bundle.json artifact.txt
cosign verify-blob --key cosign.pub --bundle artifact.bundle.json --insecure-ignore-tlog artifact.txt
printf 'tampered sample\n' > tampered.txt
cosign verify-blob --key cosign.pub --bundle artifact.bundle.json --insecure-ignore-tlog tampered.txt
cd ../..
```
Expect success then signature failure, with a lab-only local key and intentionally no transparency log. CLI flags differ across versions: consult `cosign sign-blob --help`, `cosign verify-blob --help` and official docs. The tlog bypass is restricted to this offline local test, never production. Use an interactive private key password; do not save it in shell history.

Optional authorized private registry exercise: push your own ks-web image, resolve immutable digest from registry, sign it with approved key (cosign sign --key [key] [registry/repo@sha256:digest]), verify with known public key (cosign verify --key [trusted-public-key] [same-digest]); configure Kyverno verifyImages or Sigstore policy-controller with trusted issuer and identity according to official docs. Test allowed signed and rejected unsigned artifacts in a narrowly scoped namespace. Do not upload private image/attestations to public registries or logs.

## Controlled attack scenario, misconfiguration and remediation

Artifact tampering can pass a naive tag-based promotion flow. Tamper with the harmless text file and observe signature rejection. Production verifies issuer, signer identity, digest and required attestation predicate; never accept any valid signature irrespective of signer. Protect signing keys, rotate or revoke compromised trust and reissue artifacts.

## Troubleshooting

Verification fails: check actual digest, bundle version, trusted key, identity/issuer, certificate time and transparency/inclusion proof. Offline verification may require a bundle and trust root; do not disable trust policy to make registry deployment succeed. Signing permissions and registry referrers must be supported.

## Industry use case and production recommendations

Use workload-based CI identity, protected release branches, short-lived credentials, trusted builder, isolated signing authority, artifact promotion by digest, verification at admission, SBOM and provenance validation. Align SLSA level expectations with evidence. Store only public verification material in repo; managed keys or trusted keyless identities in production.

## Interview and scenario-based Q&A

**Q1. Can signed vulnerable images be unsafe?**  
Yes. Signing verifies integrity/identity, not absence of known or unknown flaws.

**Q2. What is an attestation?**  
A signed structured claim about an artifact, e.g. provenance or SBOM.

**Q3. Why require OIDC issuer and identity?**  
A valid signature by an unapproved identity is not sufficient; policy needs the expected issuer/subject.

**Q4. An image digest verifies but its tag changes. Is it the same artifact?**  
The verified digest is stable. Deploy that digest, not a newly resolved tag.

## Assignment and evidence

Document signature pass/fail and an enterprise verification matrix for signers, issuers, attestations, registry trust, expiry and exception flow.

Document in `evidence/14-signing-provenance/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

Delete only .private/signing if finished; never commit private keys or sample passwords.

## Further reading

- https://docs.sigstore.dev/cosign/signing/signing_with_blobs/
- https://docs.sigstore.dev/cosign/verifying/verify/
- https://docs.sigstore.dev/policy-controller/overview/
- https://slsa.dev/
