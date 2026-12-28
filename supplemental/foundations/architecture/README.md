# Phase 1 · Lesson 3 | Kubernetes architecture lab

[Foundation labs](../README.md) · [Architecture diagrams](../diagrams/README.md) · [Supporting materials](../../README.md)
Trace two web Pods from a Deployment to an HTTP response. Then find out how both Pods can stay healthy while the Service loses every backend.

## 1. Work offline on Ubuntu

Open `supplemental/foundations/architecture/` from your repository checkout in a terminal. Python 3 is sufficient. No packages or credentials are needed. The examples contain short, illustrative fragments of Kubernetes API objects. The script reads these objects locally and never contacts a cluster.

Run each command separately. Before switching cases, predict which field will change.

```bash
python3 trace.py healthy
python3 trace.py pending
python3 trace.py warming
python3 trace.py mismatch
```

| Example | What to look for | What it means |
| --- | --- | --- |
| healthy | Two Ready Pods and two ready addresses | The objects agree. A real HTTP test would still be needed. |
| pending | One Pod has no node. PodScheduled reports Insufficient cpu. | No eligible node can currently accommodate its request. |
| warming | Both Pods run. The second has Ready=False. | Check the readiness probe and application startup. A model server may still be loading weights. |
| mismatch | Both Pods are Ready. The Service matches zero Pods. | Compare app=weeb in the Service with app=web on the Pods. |

Read deployment.yaml and service.yaml. Locate the two different selectors. The Deployment selector identifies the Pods it manages through a ReplicaSet. The Service selector independently finds network backends. Both selectors use the Pod template labels in this example.

The example hostnames and addresses are illustrative. On one real worker, both replicas can be placed on the same node. A dual-stack cluster can report more than one address per Pod.

## 2. Review the files

| File | Role |
| --- | --- |
| deployment.yaml | Requests two unprivileged NGINX Pods. The container listens on port 8080 named http. The kubelet checks GET / on this port every three seconds. |
| service.yaml | Gives clients a stable in-cluster destination named web on TCP port 80. The named targetPort http resolves to 8080 in the Pod. |
| client.yaml | Starts an independent BusyBox Pod named client. It sleeps for one hour to allow DNS and HTTP tests. |
| trace.py | Summarizes the four examples or a JSON list read from standard input. It uses controller names within this lab namespace and counts unique addresses explicitly marked ready. |

## 3. Run the live lab when a practice cluster is available

Use a disposable Linux practice cluster with kubectl, an available worker, working cluster DNS and Pod networking, access to GHCR and Docker Hub, and permission to create a namespace, workloads and a Service. Confirm the current context first.

```bash
kubectl config current-context
kubectl get nodes -o wide
kubectl get pods -n kube-system -o wide
```

A managed provider may hide the control plane. In a kubeadm cluster the control plane often appears as static Pods. The kubelet and the runtime usually run as Linux services on the nodes. A network add-on can replace kube-proxy.

Create a fresh namespace. If the namespace already exists, stop here and use a fresh practice cluster or verify that the namespace belongs exclusively to this lab before reusing it. The YAML files all explicitly target lesson-03.

```bash
kubectl create namespace lesson-03
kubectl apply --dry-run=server -f deployment.yaml -f service.yaml -f client.yaml
```

Server dry-run checks the requests against the running API server without saving them. It cannot verify image pulls, placement or connectivity.

In a second terminal with the same context, watch the Pods. Press Ctrl+C when finished observing.

```bash
kubectl -n lesson-03 get pods -o wide -w
```

In your first terminal, submit the objects. Wait for both NGINX replicas and the separate client.

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f client.yaml
kubectl -n lesson-03 rollout status deployment/web --timeout=180s
kubectl -n lesson-03 wait --for=condition=Ready pod/client --timeout=180s
```

If a wait times out, go to section 6 before continuing. An expired client Pod can be recreated with the following two commands.

```bash
kubectl -n lesson-03 delete pod client --ignore-not-found
kubectl apply -f client.yaml
```

## 4. Trace ownership, placement and traffic

Read the live API objects. In the first command, compare the desired and ready replica counts. The second command shows node assignments and the names of the owning ReplicaSets. The third shows the owner of each ReplicaSet.

```bash
kubectl -n lesson-03 get deployment,rs,pods -o wide
kubectl -n lesson-03 get pods -l app=web -o 'custom-columns=POD:.metadata.name,NODE:.spec.nodeName,OWNER:.metadata.ownerReferences[0].name'
kubectl -n lesson-03 get rs -o 'custom-columns=RS:.metadata.name,OWNER:.metadata.ownerReferences[0].name'
kubectl -n lesson-03 get service web
kubectl -n lesson-03 get endpointslices -l kubernetes.io/service-name=web -o yaml
```

Check the addresses and conditions.ready values. You can summarize this lab using the same Python reader. The resources are fetched separately, so rerun the command after a rollout settles if the snapshot is inconsistent.

```bash
kubectl -n lesson-03 get deployment,rs,pods,svc,endpointslices -o json | python3 trace.py -
```

Run both tests inside the client Pod. The first should return the Service IP. The second should print the NGINX welcome page. The exec command reaches the kubelet through the API server. The HTTP request made by wget inside the client travels through the cluster network.

```bash
kubectl -n lesson-03 exec client -- nslookup web
kubectl -n lesson-03 exec client -- wget -T 4 -qO- http://web/
```

Use the server access logs to check which Pod served the HTTP request. The readiness checks also produce requests, so compare the user agent and time of the entries.

```bash
kubectl -n lesson-03 logs -l app=web --prefix --tail=10
```

## 5. Reproduce the selector failure and restore service

Only do this in the dedicated practice namespace you created. This change deliberately disconnects the lab Service from both healthy Pods. Observe the endpoints after the controller has had time to update them.

```bash
kubectl -n lesson-03 patch service web --type=merge -p '{"spec":{"selector":{"app":"weeb"}}}'
kubectl -n lesson-03 get pods --show-labels
kubectl -n lesson-03 describe service web
kubectl -n lesson-03 get deployment,rs,pods,svc,endpointslices -o json | python3 trace.py -
kubectl -n lesson-03 exec client -- nslookup web
kubectl -n lesson-03 exec client -- wget -T 4 -qO- http://web/
```

The DNS record should remain. HTTP should fail once the networking rules converge. A timeout or refusal can depend on your network implementation. The last command is expected to return a nonzero exit code. Run the recovery block separately.

Restore the correct selector and check that traffic returns. Allow a few seconds for endpoint and network updates, then repeat the last two checks if needed.

```bash
kubectl apply -f service.yaml
kubectl -n lesson-03 get deployment,rs,pods,svc,endpointslices -o json | python3 trace.py -
kubectl -n lesson-03 exec client -- wget -T 4 -qO- http://web/
```

Compare the web Pod names before and after the repair. A selector change can restore the Service without restarting NGINX.

## 6. Investigate unexpected results

```bash
kubectl -n lesson-03 get events --sort-by=.metadata.creationTimestamp
kubectl -n lesson-03 describe deployment web
kubectl -n lesson-03 describe pods -l app=web
kubectl -n lesson-03 describe pod client
kubectl -n lesson-03 describe service web
```

| Observation | Next check |
| --- | --- |
| No new Pods | Inspect Deployment and ReplicaSet events for admission policy or quota errors. |
| No node assigned | Check PodScheduled and FailedScheduling events for requests and placement constraints. |
| Node assigned and ImagePullBackOff | Read the exact registry error and check image access from that worker. |
| FailedCreatePodSandBox | Check the event text, the container runtime and the node networking add-on. |
| Running with 0/1 ready | Read the probe failure, the target port and NGINX logs. |
| Both Pods ready and zero matching Pods | Compare the Service selector with template labels. |
| Ready addresses and DNS works but HTTP fails | Check the Service target port, application listener, NetworkPolicies, network paths and Service proxy rules. |

## 7. Finish

Delete the dedicated namespace only if it was created for this exercise. This removes everything in that namespace. The offline examples are local and require no cleanup.

```bash
kubectl delete namespace lesson-03
```

## Review questions

1. Which object records the scheduling decision? Look at spec.nodeName on the Pod.
2. Why can DNS work during the selector error? The Service and its cluster IP still exist.
3. Which controller links Services to matching backends? The EndpointSlice controller.
4. Does a successful apply prove the application is reachable? Check readiness, endpoint conditions and an HTTP request.

## Official references

- [Kubernetes cluster architecture](https://kubernetes.io/docs/concepts/architecture/)
- [Control plane and node communication](https://kubernetes.io/docs/concepts/architecture/control-plane-node-communication/)
- [Kubernetes scheduler](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/)
- [Deployment controllers](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Service networking](https://kubernetes.io/docs/concepts/services-networking/service/)
- [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
- [Debug a Service](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [NGINX unprivileged image](https://github.com/nginx/docker-nginx-unprivileged)
