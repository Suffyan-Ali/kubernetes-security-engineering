# 23 · Backup, disaster recovery, resilience and safe upgrades

**Level:** Expert | **Suggested time:** 5 hours

## Concepts and subtopics

Availability is a security goal. Plan RPO (maximum acceptable data loss) and RTO (time to restore service), backup scope, snapshots, storage consistency, encryption/key retrieval, offsite immutable copies, access separation, restore tests and disaster scenarios. etcd snapshots restore API state (not PVC contents or external systems). Kubernetes object backup with Velero plus CSI snapshots/file-level backup protects selected resources and volume data depending on provider; application-consistent backups may require quiescence. GitOps rebuilds desired config, not application data/credential state. Snapshot contains confidential state, even if some objects encrypted; encryption keys required to restore. For etcd restore, version-compatible etcdutl snapshot restore (including revised revision/watch handling recommended by etcd), replace peer topology/flags per official docs on a separate cluster; never restore over live cluster as a practice exercise. Upgrades: validate supported skew, APIs, addons, backups, change window, staged node drain, PDBs, workload and policy regression tests, rollback strategy; downgrades are not generally simple binary swaps.

## Files in this module

- `source.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `target.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Safe namespaced backup/restore drill uses only a benign ConfigMap:
```bash
D=modules/23-backup-recovery
k apply -f "$D/source.yaml"
mkdir -p .private/recovery
k -n ks-backup get configmap sample -o json | jq 'del(.metadata.uid,.metadata.resourceVersion,.metadata.creationTimestamp,.metadata.managedFields,.metadata.annotations,.metadata.namespace)' > .private/recovery/sample.json
sha256sum .private/recovery/sample.json
k apply -f "$D/target.yaml"
k -n ks-restore apply -f .private/recovery/sample.json
k -n ks-backup get configmap sample -o jsonpath='{.data.message}{"\n"}'
k -n ks-restore get configmap sample -o jsonpath='{.data.message}{"\n"}'
```
Expect identical synthetic values. Validate source/target separately. This is an object recovery demonstration, not etcd/PVC disaster recovery.

Optional etcd snapshot inventory on your isolated lab only using `k -n kube-system get pods -l component=etcd`; use official etcd version-specific snapshot procedure on a disposable VM, validate etcdutl snapshot status and restore to separate data directory/new cluster. Avoid raw snapshots from environment with actual data. If practicing Velero, install verified CLI/server and compatible provider plugin, create isolated storage bucket/path with limited identity/encryption, run `velero backup create lab-backup --include-namespaces ks-backup`, inspect `velero backup describe lab-backup --details`, restore into a different namespace with documented --namespace-mappings, and verify Objects/PVC/application consistency; no cloud credentials or actual bucket included. Record RTO/RPO and delete lab bucket after review. For upgrade, check version skew docs, stage new cluster using next supported version, run test suite and compare; do not upgrade production from this guide.

## Controlled attack scenario, misconfiguration and remediation

Ransomware or operator error can destroy live objects and accessible backups. Simulate restoring a benign object to a separate namespace; no destruction necessary. Protect backup credentials and immutability, isolate backup account and maintain independent keys. Validate restore before treating backup as protection.

## Troubleshooting

Backup succeeded but restore fails: check CRD/API versions, plugin/provider identity, StorageClass, volume snapshot status, namespace mapping, encryption keys and application dependencies. etcd snapshot integrity or revision mismatch requires version-specific official procedure and separate test. Missing data in object-only backup: PVC and external DB require independent strategy.

## Industry use case and production recommendations

Define tier-specific RPO/RTO and recurring restore tests, encrypted backups with independent access and retention, disaster recovery runbooks, periodic credential recovery exercises, multi-zone HA, controlled upgrade pipeline and application availability tests. Keep backup contents outside Git; store sanitized proof only.

## Interview and scenario-based Q&A

**Q1. Does etcd snapshot include PVC data?**  
No, it captures API state; back up volume/application data separately.

**Q2. RPO vs RTO?**  
RPO is tolerable data loss interval; RTO is tolerable restoration time.

**Q3. Why restore into isolated environment?**  
Validate integrity without overwriting live state or causing identity/split-brain issues.

**Q4. Backup encrypted but key lost. Can recover?**  
Not without appropriate decryption material; secure independent backup of key lifecycle is essential.

## Assignment and evidence

Measure synthetic recovery time, write backup inventory and DR plan, and document how to validate actual etcd and PVC restore on a dedicated VM.

Document in `evidence/23-backup-recovery/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-backup ks-restore; keep only synthetic or redacted evidence.

## Further reading

- https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/
- https://etcd.io/docs/
- https://velero.io/docs/
- https://kubernetes.io/releases/version-skew-policy/
