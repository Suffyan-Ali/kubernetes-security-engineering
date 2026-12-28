"""Read a teaching example or a kubectl JSON list from stdin. No cluster access."""
import argparse
import json
import sys

NS = "lesson-03"
APP = "web"


def example(mode):
    """Small illustrative fragments of Kubernetes objects, not deployable manifests."""
    def obj(kind, name, **values):
        return dict(kind=kind, metadata=dict(namespace=NS, name=name), **values)

    def child(item, parent):
        p = parent["metadata"]
        item["metadata"]["ownerReferences"] = [
            dict(kind=parent["kind"], name=p["name"], controller=True)
        ]
        return item

    dep = obj("Deployment", APP, spec=dict(replicas=2))
    rs = child(obj("ReplicaSet", "web-67c95"), dep)
    selector = "weeb" if mode == "mismatch" else APP
    svc = obj("Service", APP, spec=dict(selector={"app": selector}))
    sl = obj("EndpointSlice", "web-demo", endpoints=[])
    sl["metadata"]["labels"] = {"kubernetes.io/service-name": APP}
    items = [dep, rs, svc, sl]
    for i, letter in enumerate(["a", "b"]):
        assigned = not (mode == "pending" and i == 1)
        ready = assigned and not (mode == "warming" and i == 1)
        name = "web-67c95-" + letter
        pod = child(obj("Pod", name, spec={}, status={}), rs)
        pod["metadata"]["labels"] = {"app": APP}
        pod["status"]["phase"] = "Running" if assigned else "Pending"
        pod["status"]["conditions"] = [
            dict(type="Ready", status="True" if ready else "False")
        ]
        if assigned:
            pod["spec"]["nodeName"] = "worker-" + letter
            address = "10.244.%d.9" % (i + 1)
            pod["status"]["podIP"] = address
            if selector == APP:
                sl["endpoints"].append(dict(addresses=[address],
                    targetRef=dict(kind="Pod", name=name), conditions=dict(ready=ready)))
        else:
            pod["status"]["conditions"].append(
                dict(type="PodScheduled", status="False", reason="Unschedulable",
                     message="0/2 nodes are available: 2 Insufficient cpu."))
        items.append(pod)
    return items


def name(x):
    return x["metadata"]["name"]


def owner(x, kind):
    return next((o["name"] for o in x["metadata"].get("ownerReferences", [])
                 if o.get("controller") and o.get("kind") == kind), None)


def condition(p, kind):
    return next((c for c in p.get("status", {}).get("conditions", [])
                 if c.get("type") == kind), {})


def report(items):
    def by_kind(k):
        return [x for x in items if x.get("kind") == k and
                x.get("metadata", {}).get("namespace") == NS]

    dep = next((d for d in by_kind("Deployment") if name(d) == APP), None)
    if not dep:
        raise ValueError("Include the web Deployment in namespace lesson-03.")
    desired = dep["spec"].get("replicas", 1)
    rs = {name(r) for r in by_kind("ReplicaSet") if owner(r, "Deployment") == APP}
    pods = [p for p in by_kind("Pod") if owner(p, "ReplicaSet") in rs]
    print("Deployment/web requests %s replicas" % desired)
    print("ReplicaSets owned by web:", ", ".join(sorted(rs)) or "none")
    ready = 0
    for p in sorted(pods, key=name):
        node = p.get("spec", {}).get("nodeName")
        phase = p.get("status", {}).get("phase", "unknown")
        is_ready = condition(p, "Ready").get("status") == "True"
        ready += int(is_ready)
        print("  %s | %s | %s | Ready=%s" % (name(p), node or "no node", phase, is_ready))
        if not node:
            print("    Placement:", condition(p, "PodScheduled").get("message")
                  or "Check the PodScheduled condition and events.")
        elif not is_ready:
            print("    Inspect container state, events and readiness probe results.")
    print("Ready web Pods: %s of %s desired" % (ready, desired))
    svc = next((s for s in by_kind("Service") if name(s) == APP), None)
    if not svc:
        print("No web Service in this snapshot. Check service.yaml.")
        return
    selector = svc["spec"].get("selector") or {}
    if not selector:
        print("The lab expects a Service with a selector.")
        return
    matches = [p for p in by_kind("Pod")
               if all(p["metadata"].get("labels", {}).get(k) == v for k, v in selector.items())]
    print("Service/web selector:", ", ".join(k+"="+v for k,v in selector.items()))
    print("Matching Pods:", len(matches))
    slices = [e for e in by_kind("EndpointSlice")
              if e["metadata"].get("labels", {}).get("kubernetes.io/service-name") == APP]
    addresses = sorted({ip for e in slices for ep in e.get("endpoints") or []
                        if (ep.get("conditions") or {}).get("ready") is True
                        for ip in ep.get("addresses", [])})
    print("EndpointSlice addresses marked ready:", ", ".join(addresses) or "none")
    if pods and not matches:
        print("Compare the Service selector with the Pod labels:", pods[0]["metadata"].get("labels", {}))
    elif matches and not addresses:
        print("Inspect readiness and EndpointSlice updates, then repeat the snapshot.")
    elif addresses:
        print("Check DNS and HTTP from the client Pod to verify the traffic path.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", default="healthy",
                        choices=["healthy", "pending", "warming", "mismatch", "-"],
                        help="Use - for a kubectl JSON list on standard input.")
    args = parser.parse_args()
    if args.case == "-":
        data = json.load(sys.stdin)
        print("Input from kubectl JSON for namespace lesson-03")
        report(data["items"])
    else:
        print("Offline teaching example | " + args.case)
        report(example(args.case))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, TypeError, AttributeError, ValueError) as error:
        sys.exit("Cannot read the lesson snapshot. %s" % error)
