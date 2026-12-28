# Kubernetes foundation labs

[Supporting materials](../README.md) · [Architecture diagrams](diagrams/README.md)

These previously created architecture lessons help explain the control paths that security policies govern.

1. [Cluster architecture and traffic](architecture/README.md): trace a Deployment through ReplicaSets, Pods, node assignment, readiness and EndpointSlices. Four offline examples cover healthy, Pending, warming and selector mismatch states.
2. [API request lifecycle](api-lifecycle/README.md): send nine requests to a local teaching HTTP service and distinguish authentication, authorization, invalid object, admission, dry run, persistence and name conflict.

Run commands from the respective lesson directory. Each README explains its files, expected results, optional live implementation, troubleshooting and cleanup. Python examples use the standard library. To run the consolidated offline regression tests from the repository root:

```bash
python3 -m unittest discover -s supplemental/foundations/tests -v
```

These simulations deliberately model a small part of Kubernetes. They do not run etcd, controllers, scheduler, kubelet, a container runtime or a network plugin. Live deployment and traffic tests require an owned disposable Kubernetes cluster; they were not executed during repository consolidation.
