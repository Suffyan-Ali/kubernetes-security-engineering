# Source inventory and consolidation

[Repository overview](../README.md) · [Supporting materials](../supplemental/README.md)

This repository consolidates the available materials created for Suffyan Ali's Kubernetes Security project. Original source filenames are recorded for traceability. Private storage identifiers, download credentials and personal contact data are omitted.

| Recovered source | Maintained destination | Decision |
|---|---|---|
| `Kubernetes-Security-Ubuntu-Project.zip` | Main `modules/`, `cluster/`, `scripts/`, `docs/`, `templates/` | Primary 29-module kind curriculum, reviewed and improved for repository publication |
| `Kubernetes-Security-Engineering-Guide.html` | Main editable course sources and repository documentation | The original generated reader duplicates the primary source files; maintained documentation takes precedence |
| `Kubernetes-Security-Ubuntu-Lab.zip` | [`supplemental/hindi-course/`](../supplemental/hindi-course/README.md) | Retain the distinct 12-lesson Hindi Minikube course, scripts, manifests, 15 scenarios and production review tools |
| `Kubernetes-Security-Guide-Hindi.html` | [`supplemental/hindi-course/`](../supplemental/hindi-course/README.md) | Generated HTML duplicates the Hindi editable lessons; omit duplicate snapshot |
| `Kubernetes-Security-100-Interview-QA-WhatsApp.txt` | [`supplemental/hindi-course/interview/100-answers.txt`](../supplemental/hindi-course/interview/100-answers.txt) | Byte-identical to the Hindi course workbook; retain once |
| `Kubernetes-Phase1-Lesson03-Ubuntu.zip` | [`supplemental/foundations/architecture/`](../supplemental/foundations/architecture/README.md) | Retain four offline architecture cases, optional live manifests and troubleshooting |
| `Kubernetes-Phase1-Lesson04-API.zip` | [`supplemental/foundations/api-lifecycle/`](../supplemental/foundations/api-lifecycle/README.md) | Retain nine loopback HTTP scenarios, sample Deployment and optional live API lab |

## Revisions made during consolidation

- Updated supplemental folder references and added clickable lesson navigation.
- Kept the independent Minikube environment visibly separate from the main kind environment.
- Strengthened the earlier Minikube wrapper's connection/credential override checks and refused symlinked state paths.
- Added an approved-client recheck after a denied-client connection test, so continued service health is part of the isolation evidence.
- Added two Mermaid diagrams and automated offline regression tests for the foundation models.
- Preserved synthetic fixtures and excluded generated state, kubeconfigs, credentials, duplicate HTML snapshots and duplicate interview files.

The 100-question workbook and the main 116-question workbook are distinct source materials. They overlap in topics but have different wording and organization; both are retained with clear navigation. No prior lab output is presented as proof of tests executed in this publication run.
