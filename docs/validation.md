# Validation and verification record

Publication review: **2026-12-28**. This report distinguishes executed offline checks from live-cluster acceptance criteria. Historical expected output is never treated as an observed run.

## Observed offline results

| Check | Result | Scope |
|---|---|---|
| Core regression suite | 27 tests passed | Wrong-context/credential overrides, private-file guards, bootstrap refusal, network-test failure classification and selected manifest baselines |
| Object authorization exercise | 5 tests passed | Synthetic application object ownership, separate from Kubernetes RBAC |
| Foundation regression suite | 16 tests passed | Architecture scenarios and local HTTP API lifecycle model |
| Core YAML inspection | 58 files / 120 documents parsed | Duplicate keys, template structure and selected Kubernetes fields |
| Positive workload inspection | 25 templates checked | Selected non-root, capability, seccomp, volume and privilege constraints |
| Intentional negative fixtures | 4 excluded from positive baseline | Retained for explicit server-side dry-run rejection exercises |
| Hindi manifest inspection | 20 lab objects passed | The alternative course's local baseline checks |
| Synthetic audit review | 5 events processed | Educational event parsing; no real incident data |
| Repository navigation and Bash examples | Checked by `make verify` | Relative Markdown destinations/headings and Bash syntax, without executing the examples |
| Limited credential review | No matching exposed credentials found | Private-key headers, selected access-token formats and forbidden private file types; not an exhaustive secret scanner |

The aggregate unit-test count is **48**. File, link and Bash-example counts are printed by the current checkers because they change as documentation is maintained.

## Reproduce locally

From the repository root, with Python 3, PyYAML, Bash and Make installed:

```bash
make verify
python3 scripts/triage-events.py modules/16-runtime-security/sample-events.jsonl
```

For the optional offline reader, install Pandoc and run `make guide`. The output is generated in `dist/` and excluded from Git.

## Live integration workflow

The repository includes an [automated disposable-cluster integration test](../tools/integration-test.sh) and a [GitHub workflow](../.github/workflows/validate.yml). Its acceptance gates are:

1. Bootstrap an owned kind cluster with the pinned node image, API audit policy and locally generated encryption key.
2. Install the checksum-pinned Calico inputs; wait for networking, DNS and node readiness.
3. Verify a non-root smoke workload and working DNS.
4. Prove the RBAC allowed and denied operations.
5. Inspect the encrypted representation of one synthetic etcd Secret record without printing its key.
6. Prove healthy approved HTTP access, denied unapproved access and working DNS.
7. Confirm the named CEL policy rejects its specific negative fixture.
8. Confirm an unauthorized delete produces a 403 audit event.
9. Verify capstone deployment readiness, narrow ConfigMap access and network boundaries.
10. Remove the disposable cluster when the test finishes.

Run only with the documented prerequisites, no existing `ks-lab` cluster and no stale private configuration:

```bash
make integration
```

The authoring workspace did not have a Docker daemon, kind or kubectl, so no live cluster was run there. Consult the actual [GitHub Actions runs](https://github.com/Suffyan-Ali/kubernetes-security-engineering/actions) for the publication workflow outcome. A configured workflow is not evidence of a successful execution. CI logs and commit/run identifiers are the authoritative evidence for each run.

## What these checks do not establish

The YAML checker is not a complete Kubernetes schema validator or admission engine. Local shell parsing does not test command semantics. Mocked safety tests do not execute a real cluster. The network checks require a live enforcing CNI, and a timeout is accepted only alongside working DNS and healthy approved paths. The educational HTTP model does not implement every API-server behavior.

Cloud IAM, KMS, CSI providers, real registry signature admission, Falco/eBPF installation, service meshes, GPU device isolation and production recovery are conditional exercises or design guidance until executed in a suitable environment. They are not claimed as validated deployments. Re-run all relevant tests after changing dependencies or policy.

## Private evidence handling

Keep `.private/`, raw kubeconfigs, keys, tokens, snapshots and real audit output out of commits and CI artifacts. Publish sanitized findings through the [lab report template](../templates/lab-report.md), with actual command, expected/observed result, date, environment, failure cause and remaining limitations.
