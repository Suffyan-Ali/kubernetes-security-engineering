# Phase 1 · Lesson 4 | Kubernetes API request lifecycle

[Foundation labs](../README.md) · [Architecture diagrams](../diagrams/README.md) · [Supporting materials](../../README.md)
Your task is to prove which of two successful POST requests saved a Deployment, then distinguish a permission failure from a policy failure. Start with the offline lab on Ubuntu. The last section uses a real practice cluster and is optional.

## 1. Run nine examples offline

Open a terminal in this extracted folder. Keep web.json beside lab.py.

```bash
python3 lab.py
```

Python 3 uses only its standard library. The script opens a temporary HTTP listener on 127.0.0.1, sends nine requests, prints the results and exits. Nothing is installed. It never reads kubeconfig. The sample is deliberately limited to a single Deployment named web in namespace lesson-04.

The HTTP exchanges are real. The software models a subset of Kubernetes decisions. There is no TLS, real identity check, etcd, scheduler or container runtime in this exercise. X-Lab-User chooses a fictional user. X-Lab-Steps reports the stages in this model. Both headers belong solely to this exercise. Use only the included example data. The model adds a lesson label and allows at most three replicas. These policies are invented for learning.

| Run | Question | Expected result |
| --- | --- | --- |
| 1 | Can the model identify the caller? | 401. Unknown identity. |
| 2 | Can a reader create a Deployment? | 403. The role lacks create permission. |
| 3 | Can replicas be negative? | 422. The object is invalid. |
| 4 | Can a writer request four replicas? | 403. A fictional admission policy limits this lab to three. |
| 5 | What would the server accept? | 201. The dry run returns the modified object. |
| 6 | Did the dry run save web? | 404. The object is absent. |
| 7 | What does a regular create return? | 201. The model saves web in memory. |
| 8 | Can a reader retrieve it now? | 200. The reader receives the stored object. |
| 9 | Can the same name be created again? | 409. The first object still exists. |

Compare the last stage of cases 2 and 4. A change to the reader's permissions would make no difference to the replica policy in case 4. In cases 5 and 7 the status code is identical. The follow-up GET distinguishes the results.

## 2. Send the requests yourself with curl

You need Python 3 and curl. Open two terminals in this folder.

**Terminal A** starts a fresh in-memory store. It accepts requests only on the local loopback interface. If port 8765 is busy, use --port 8766 and adjust the URL in terminal B.

```bash
python3 lab.py --serve
```

**Terminal B** sets a local URL. Run the commands below in order. The -i option prints the HTTP status and response headers.

```bash
api='http://127.0.0.1:8765/apis/apps/v1/namespaces/lesson-04/deployments'
```

Try a reader. Look for 403 and read the message.

```bash
curl --noproxy '*' -si -H 'X-Lab-User: reader' \
  -H 'Content-Type: application/json' --data-binary @web.json "$api"
```

Preview a write. The final object includes a label added by the lab. Look for 201 and no stored object on the second request.

```bash
curl --noproxy '*' -si -H 'X-Lab-User: writer' \
  -H 'Content-Type: application/json' --data-binary @web.json "$api?dryRun=All"
curl --noproxy '*' -si -H 'X-Lab-User: reader' "$api/web"
```

Now create it. Look for 201 followed by 200. Compare metadata.uid on the two responses.

```bash
curl --noproxy '*' -si -H 'X-Lab-User: writer' \
  -H 'Content-Type: application/json' --data-binary @web.json "$api"
curl --noproxy '*' -si -H 'X-Lab-User: reader' "$api/web"
```

Repeat the POST to see a 409. Stop terminal A using Ctrl+C. Restarting the script clears its store.

## 3. Repeat on a real practice cluster

Use this section only with a disposable Linux practice cluster and kubectl. The cluster must be able to pull the unprivileged NGINX image from GHCR. The lab file requests two replicas and checks HTTP readiness at port 8080. In this section, kubectl uses your actual context and credentials. The example headers and fictional limits from the offline lab do not apply.

Confirm your current context, then create a dedicated namespace. If the namespace already exists, use a fresh practice cluster or confirm that you own the namespace and that it contains no other work before continuing.

```bash
kubectl config current-context
kubectl create namespace lesson-04
kubectl auth can-i create deployments.apps -n lesson-04
kubectl auth can-i get deployments.apps -n lesson-04
```

Inspect the server preview. Locate the POST to the deployments collection and dryRun=All in the trace. Depending on the client, additional discovery calls may appear. The GET afterward should report NotFound in a fresh namespace.

```bash
kubectl create -f web.json --dry-run=server -o yaml --v=6
kubectl -n lesson-04 get deployment web
```

Create the real Deployment. This time, compare the API acknowledgement with the rollout status. A successful rollout indicates availability under the declared readiness criteria. A separate traffic test would be needed for an end-to-end application check.

```bash
kubectl create -f web.json --v=6
kubectl -n lesson-04 get deployment,replicaset,pods -o wide
kubectl -n lesson-04 rollout status deployment/web --timeout=180s
kubectl get --raw '/apis/apps/v1/namespaces/lesson-04/deployments/web' | python3 -m json.tool
```

Look for metadata.uid, metadata.resourceVersion, spec.replicas, status.observedGeneration and status.readyReplicas. Some status fields may be absent during startup. The resource version is an opaque change identifier. An observed generation indicates which generation the controller has processed. Check readiness independently.

If the request succeeded but the rollout stalled, inspect the child resources.

```bash
kubectl -n lesson-04 describe deployment web
kubectl -n lesson-04 describe rs
kubectl -n lesson-04 describe pods -l app=web
kubectl -n lesson-04 get events --sort-by=.metadata.creationTimestamp
```

Look for FailedCreate on the ReplicaSet, FailedScheduling on a Pod, or a container image or readiness failure. A policy may allow the Deployment and block a later Pod creation. Each operation receives its own API checks.

Delete only the dedicated practice namespace you created. This removes all resources within it.

```bash
kubectl delete namespace lesson-04
```

## Further reading

- [Controlling access to the Kubernetes API](https://kubernetes.io/docs/concepts/security/controlling-access/)
- [Admission control](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/)
- [API concepts and server dry run](https://kubernetes.io/docs/reference/using-api/api-concepts/#dry-run)
- [Deployment API](https://kubernetes.io/docs/reference/kubernetes-api/apps/deployment-v1/)
- [Resource quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/)
- [Auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)
- [NGINX unprivileged image](https://github.com/nginx/docker-nginx-unprivileged)
