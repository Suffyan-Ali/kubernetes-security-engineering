# 09 · etcd security, key management and encryption at rest

**Level:** Advanced | **Suggested time:** 5 hours

## Concepts and subtopics

etcd stores Kubernetes state; compromise of etcd or its backup can expose or alter the cluster. Use mutual TLS, restrict endpoints, filesystem access and peer communication, separate control plane nodes and restrict direct etcd clients. Encrypt confidential API resources; encryption providers are ordered, first for new writes and later ones for reading old records. The lab uses a random 32-byte AES-CBC key generated during bootstrap, then identity fallback to read legacy plaintext. In production prefer supported KMS v2 envelope encryption with protected external key lifecycle, availability and rotation; AES-CBC is only a local exercise. Encryption does not protect an authorized API read, compromised API server or node. Existing objects need controlled rewriting during migration. Protect keys AND backups, never store both in the same unrestricted location. Rotation requires all API servers to understand both keys, make new key primary, rewrite data, verify reads and remove old key only after confirming no old ciphertext/backups depend on it.

## Files in this module

- `namespace.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.
- `encryption-reference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Inspect flags and a synthetic stored object without exporting plaintext or ciphertext:
```bash
docker exec ks-lab-control-plane grep -E 'encryption-provider-config|etcd-servers|etcd-cafile|etcd-certfile|etcd-keyfile' /etc/kubernetes/manifests/kube-apiserver.yaml
k apply -f modules/09-etcd-encryption/namespace.yaml
k -n ks-etcd create secret generic proof --from-literal=demo=synthetic-only
k -n ks-etcd get secret proof -o name
```
From the isolated control-plane only, verify the storage prefix with the read-only helper:
```bash
scripts/check-etcd-encryption
```
Expected encrypted-prefix-present. The helper reads only this synthetic record and prints pass/fail. If unavailable, inspect etcd Pod (k -n kube-system get pods -l component=etcd) and etcdctl availability; do not dump the database. Check API read success and encryption proof separately. Review generated encryption config structure using the redacted template in this lesson, not the private key. Do not edit the running API-server static manifest. For KMS rotation use a separate VM or managed provider staging cluster with documented tested rollback.

## Controlled attack scenario, misconfiguration and remediation

An unencrypted etcd snapshot is copied to an inappropriate storage location. Prevent with encrypted API resources and encrypted, access-controlled backups. The negative comparison is conceptual: identity as first provider writes plaintext. Never switch a running lab to plaintext or expose a database; verify that the synthetic object has the encrypted prefix.

## Troubleshooting

API server restart loop after config changes: check static Pod flags, mount/file path, permissions and syntax, kubelet logs. Wrong key/provider order can make existing objects unreadable. Stop and restore a tested config; never delete keys to force a fix. KMS failure: distinguish provider health, auth and timeout; assess policy and availability rather than bypass encryption.

## Industry use case and production recommendations

Use restricted private etcd endpoints with mTLS, encrypted disks/backups, monitoring of quorum/disk latency, KMS provider v2, key rotation rehearsals, dual-control key access and audit. Managed Kubernetes may abstract etcd; use provider controls and verify encryption posture. Separate recovery access to key material and backups.

## Interview and scenario-based Q&A

**Q1. What is envelope encryption?**  
Encrypt resource data using data keys and protect data keys using external key-encryption keys.

**Q2. Does changing provider encrypt old objects automatically?**  
No; existing stored records must be rewritten according to a controlled migration.

**Q3. Why keep old keys temporarily?**  
They are required to decrypt records written before rotation until migration and recovery compatibility are verified.

**Q4. API-server fails to read Secrets after rotation. What first?**  
Stop further changes, check provider ordering and keys, restore valid decrypt configuration, and validate in staging.

## Assignment and evidence

Draw the KMS v2 encryption path; prepare a rotation checklist, backup-key recovery plan, and encrypted-prefix proof (no raw data).

Document in `evidence/09-etcd-encryption/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

k delete namespace ks-etcd; keep encryption key for the existing lab.

## Further reading

- https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/
- https://kubernetes.io/docs/tasks/administer-cluster/kms-provider/
- https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/
