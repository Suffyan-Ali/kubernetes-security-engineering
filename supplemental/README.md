# Supporting lessons and earlier course materials

[Repository overview](../README.md) · [Source inventory](../docs/source-inventory.md)

These resources preserve the earlier materials created for this Kubernetes Security project. Start with the repository's main `modules/00-ubuntu-lab/` path for the primary kind course. Use the options below for extra explanation or an independent offline exercise.

| Resource | What it contains | How to run |
|---|---|---|
| [Hindi security course](hindi-course/README.md) | 12 Hindi lessons, 20 lab objects, production runbooks, 15 scenario questions | Independent Minikube profile `ksec-lab`; its own `bin/lab` wrapper |
| [100-answer interview workbook](hindi-course/interview/100-answers.txt) | The earlier English security questions and answers, also originally delivered as a WhatsApp file | Read as UTF-8 text; no execution |
| [Architecture lab](foundations/architecture/README.md) | Deployment ownership, scheduling, readiness and Service selector examples | `python3 trace.py healthy` from that lesson folder |
| [API lifecycle lab](foundations/api-lifecycle/README.md) | Nine real loopback HTTP exchanges illustrating selected API decisions | `python3 lab.py` from that lesson folder |
| [Architecture diagrams](foundations/diagrams/README.md) | Control/data paths and reconciliation request sequence | GitHub renders the Mermaid diagrams |

## Run the offline exercises

From the repository root:

```bash
python3 supplemental/hindi-course/bin/offline-check
python3 supplemental/hindi-course/bin/audit-review
python3 supplemental/foundations/architecture/trace.py healthy
python3 supplemental/foundations/architecture/trace.py pending
python3 supplemental/foundations/architecture/trace.py warming
python3 supplemental/foundations/architecture/trace.py mismatch
python3 supplemental/foundations/api-lifecycle/lab.py
python3 -m unittest discover -s supplemental/foundations/tests -v
```

PyYAML is required by the Hindi manifest checker (`sudo apt install python3-yaml` on Ubuntu). The other offline programs use Python's standard library. The HTTP exercise binds only to `127.0.0.1`, uses fictional identities and an in-memory store, and never reads a kubeconfig.

## Separate lab environments

| Path | Cluster/context | Namespace(s) | Credential handling |
|---|---|---|---|
| Primary repository course | kind `ks-lab` / `kind-ks-lab` | `ks-*` | Project-local `.private/kubeconfig` |
| Hindi course | Minikube `ksec-lab` | `ksec-demo` | `~/.local/state/ubuntu-ksec-course/config` |
| Optional live foundation labs | Explicitly select an owned disposable practice context | `lesson-03`, `lesson-04` | The lesson commands use your selected `kubectl` context |

The Hindi course is a self-contained alternative. Run its commands from `supplemental/hindi-course/`; do not substitute the root `scripts/k` wrapper for its `./bin/lab k` commands. The foundation lessons begin offline and identify their optional live sections explicitly.

## Consolidation decisions

The earlier standalone 100-answer text file is byte-identical to `hindi-course/interview/100-answers.txt`; one canonical copy is retained. Generated HTML snapshots from earlier editions are omitted here because editable source lessons and manifests are the maintained content. No genuine secrets, kubeconfigs, private keys or live audit evidence are included.
