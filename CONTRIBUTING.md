# Contributing

Start with the [architecture](docs/architecture/README.md), [roadmap](docs/learning-roadmap.md) and [validation guide](docs/validation.md).

1. Create a branch for a focused change. Use names such as `fix/network-test` or `docs/rbac-explanation`.
2. Keep each lesson self-contained: objective, prerequisite, exact files, commands, positive test, negative test, troubleshooting, cleanup and production differences.
3. Use synthetic credentials only. Keep kubeconfig, keys, logs and local state out of commits.
4. Run `make verify`. Use the disposable kind cluster for behavior that depends on Kubernetes; record what was and was not tested.
5. Add regression coverage for fixes to context selection, policy checks, secret handling or a test verdict.
6. Update documentation and source references when behavior changes. State compatibility and migration effects.
7. Submit a pull request with the problem, change, validation and remaining limitations. Keep the pull request small enough to review.

Use imperative commit messages, for example `fix: reject alternate API endpoints in lab wrapper`. Never execute negative fixtures as live privileged workloads. Optional platform integrations should remain clearly identified.
