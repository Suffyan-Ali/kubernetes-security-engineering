# 08 · Secrets, ConfigMaps, persistent data and CSI security

**Level:** Intermediate | **Suggested time:** 6 hours

## Concepts and subtopics

Secret values are encoded in base64, not made confidential by encoding. Encryption at rest covers API storage, not access via authorized API calls, and not PVC data. Use Secrets for sensitive values, ConfigMaps for nonconfidential config. Protect Secret get/list/watch, workload creation, environment dumps, log output, Git history, backup and node access. Prefer controlled mounts, scoped file permissions and application reload; environment variables may persist until restart and can leak in diagnostics. Use short-lived credentials, rotation and revocation, external secret manager or CSI Secrets Store with IAM and RBAC. External Secrets Operator synchronizes values into Kubernetes Secrets; CSI may directly mount external values. SOPS/age or Sealed Secrets protect Git representation but require key management. Git history can retain removed values.

Storage: PVC/PV access mode, StorageClass, reclaim policy, CSI controller/node plugin trust, volume snapshots, encryption with KMS, backups, multi-tenant access, fsGroup and data deletion. Access modes describe mounting capabilities, not confidentiality; a workload creator can mount available resources in its namespace. Review privileged CSI drivers and prevent unapproved hostPath/local volumes.

## Files in this module

- `namespace.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `consumer.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `pvc.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Use a synthetic value only; never use an actual password in CLI history.
```bash
k apply -f modules/08-secrets-storage/namespace.yaml
k -n ks-secrets create secret generic lab-demo --from-literal=sample=fictional-lab-value
k apply -f modules/08-secrets-storage/consumer.yaml
k -n ks-secrets wait --for=condition=Ready pod/consumer --timeout=120s
k -n ks-secrets exec consumer -- sh -c 'test -s /run/lab-secret/sample && echo mounted; ls -ld /run/lab-secret'
k auth can-i get secret/lab-demo -n ks-secrets --as=system:serviceaccount:ks-secrets:app
k -n ks-secrets get secret lab-demo -o custom-columns=NAME:.metadata.name,TYPE:.type
```
Expected mounted, and no API read by the app account. Change only the fake Secret value:
```bash
k -n ks-secrets create secret generic lab-demo --from-literal=sample=fictional-rotated-value --dry-run=client -o yaml | k apply -f -
k -n ks-secrets exec consumer -- sh -c 'test -s /run/lab-secret/sample && echo present'
```
Projected volume changes may be delayed. Do not echo values. For a PVC lab, check `k get storageclass`. If default exists, deploy the PVC using it:
```bash
k apply -f modules/08-secrets-storage/pvc.yaml
k -n ks-secrets get pvc
k get pv
```
WaitForFirstConsumer may leave Pending until a Pod uses it. Verify reclaim policy; kind local-path storage is not encrypted cloud storage. No claim of data encryption is made.

## Controlled attack scenario, misconfiguration and remediation

An engineer commits a manifest with real Secret data thinking base64 is encryption. Treat as exposure, rotate credential, investigate access and history, remove from repository under approved process. In lab use a synthetic Secret and verify access denial and mount presence without outputting contents. Restrict Pod creation and service account selection as well as direct Secret access.

## Troubleshooting

Mount fails: inspect Pod events, Secret name/key, namespace, file mode and UID/fsGroup; do not chmod to 777. External provider errors: inspect CSI/provider logs, workload identity scope and permissions without revealing secrets. PVC Pending: StorageClass, provisioning events, capacity, WaitForFirstConsumer; data retention check reclaim policy before deletion.

## Industry use case and production recommendations

Use centrally managed short-lived secrets with cloud KMS/Vault, rotation tests, audit restricted access, encrypt API data and storage/backup separately. Restrict storage plugin privilege, snapshot permissions and namespace tenancy. Never copy private values into evidence or scanner jobs.

## Interview and scenario-based Q&A

**Q1. Base64 vs encryption?**  
Encoding is reversible without a key; encryption requires authorized decryption key.

**Q2. Does encryption at rest block kubectl get Secret?**  
No. Authorized API requests return decrypted content.

**Q3. External Secrets vs CSI?**  
An operator commonly syncs to native Secrets; CSI can mount external values into a Pod. Choose based on app and trust model.

**Q4. A rotated secret seems unchanged. What check?**  
Mount update delay/subPath behavior, app reload, cached credentials, env variable restart and provider status.

## Assignment and evidence

Write a rotation runbook covering app reload, validation, revocation and rollback. Compare Secret and PVC risks; assess a hypothetical CSI vendor.

Document in `evidence/08-secrets-storage/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-secrets (destroys lab PVC/Secret; review reclaim policy first).

## Further reading

- https://kubernetes.io/docs/concepts/security/secrets-good-practices/
- https://kubernetes.io/docs/concepts/storage/persistent-volumes/
- https://secrets-store-csi-driver.sigs.k8s.io/
