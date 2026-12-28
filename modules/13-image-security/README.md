# 13 · Image hardening, registries, vulnerabilities and SBOM

**Level:** Advanced | **Suggested time:** 6 hours

## Concepts and subtopics

Images are immutable snapshots with layers, config and metadata. Tags are mutable references; use digest-pinned approved images and provenance checks. Build context may leak credentials, use multi-stage builds, distroless/minimal images, nonroot USER, avoid unnecessary shells/packages, Docker BuildKit secret mounts (not ARG/ENV), .dockerignore, pinned bases/dependencies and reproducible builds. Scan OS/application packages and manifests using Trivy, Grype or vendor scanners; SBOM lists components in SPDX/CycloneDX, VEX describes vulnerability applicability. Distinguish CVE existence, severity/CVSS, exploit availability, exposure, reachable code, fix availability, EPSS, known exploited status, business impact and exception expiry. Scan during build and periodically in registry/runtime; results change as vulnerability databases update. Registry permissions include push vs pull, retention, private access, immutable tags, signature artifacts, audit and robot credentials. Never pass registry credentials in Git or image layers.

## Files in this module

- `Dockerfile` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `Dockerfile.negative-reference` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `index.html` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `.dockerignore` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `lab-image.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Review the 2 Dockerfiles: secure minimal lab HTTP app vs intentionally poor file (do not build poor example). Build only the secure image. BusyBox is a training dependency and tag; resolve its digest before build:
```bash
D=modules/13-image-security
docker pull busybox:1.37.0
BASE="$(docker image inspect busybox:1.37.0 --format '{{index .RepoDigests 0}}')"
printf '%s\n' "$BASE"
docker build --build-arg BASE="$BASE" -t ks-web:lab -f "$D/Dockerfile" "$D"
docker image inspect ks-web:lab --format '{{.Config.User}}'
docker run --rm --entrypoint id ks-web:lab
```
Expect nonroot 65532:65532. A digest is integrity pinning, not trust; review base publisher, scan and verify signature policy. Install Trivy from official release instructions (verify version and checksum; no arbitrary shell installer). Run scan and generate SBOM:
```bash
mkdir -p evidence/13-image-security
trivy image --scanners vuln --format table ks-web:lab
trivy image --format cyclonedx --output evidence/13-image-security/sbom.cdx.json ks-web:lab
trivy image --scanners vuln --severity HIGH,CRITICAL --exit-code 1 ks-web:lab
trivy config modules/07-workload-hardening
```
Gate may fail; review real CVEs, fix status and remediation. Database errors must be treated separately from clean results. Do not disclose proprietary SBOMs or secrets. Optional deploy locally using kind load docker-image ks-web:lab --name ks-lab, then run `k apply -f modules/13-image-security/lab-image.yaml`, `k -n ks-image wait --for=condition=Ready pod/web --timeout=90s` and `k -n ks-image exec web -- wget -qO- http://127.0.0.1:8080`; expect security-lab-ok. Production must use a registry digest and trusted identity, not local mutable tags.

## Controlled attack scenario, misconfiguration and remediation

Risk: a mutable tag is overwritten, base OS becomes vulnerable, or build context contains .env. Compare Dockerfiles and scan outputs; no exploitation. Fail CI at threshold, rebuild from patched base, reprovision and verify runtime digest; do not simply suppress findings. Treat .dockerignore as one layer, not a credential store.

## Troubleshooting

Scanner DB initialization fails: check DNS/registry/network, supported DB version and local disk. CVE unmatched: inspect package type/version, image architecture and distro advisory; verify fix then rescan. ImagePullBackOff: check registry auth, image name, digest and platform; local kind image uses imagePullPolicy Never or IfNotPresent. Keep evidence redacted.

## Industry use case and production recommendations

Use hardened build workers, registry least privilege, controlled promotion by digest, scheduled rescans, SBOM attestation and VEX, risk-based SLAs and exception workflow. Production may use distroless or scratch; never assume minimal means vulnerability-free. Track runtime image IDs and connect findings to owners. Protect private registry and dependencies with signed release provenance.

## Interview and scenario-based Q&A

**Q1. Digest versus tag?**  
A digest identifies image manifest content; tag can point at different content over time.

**Q2. What does SBOM show?**  
Inventory of packages/components and metadata; not proof all vulnerabilities are absent.

**Q3. How prioritize critical CVE?**  
Assess fix, known exploitation, reachability, exposure and asset importance; patch or mitigate with time-bound exception.

**Q4. Trivy returns no results because database failed. Can pipeline pass?**  
No. Treat scan errors as failures and verify fresh database and successful execution.

## Assignment and evidence

Produce an SBOM and vulnerability remediation table. Compare risky vs hardened Dockerfiles. Record before/after scan with date/database version. Make a 30-day exception process.

Document in `evidence/13-image-security/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

Optional k delete namespace ks-image; docker image rm ks-web:lab only when not needed.

## Further reading

- https://kubernetes.io/docs/concepts/containers/images/
- https://trivy.dev/latest/docs/
- https://github.com/anchore/grype
- https://docs.docker.com/build/building/secrets/
- https://slsa.dev/
