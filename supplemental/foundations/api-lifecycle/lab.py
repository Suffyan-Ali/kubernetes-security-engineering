#!/usr/bin/env python3
"""Kubernetes lesson 4. A tiny local HTTP teaching model with an in-memory store.

Only the example web Deployment is supported. The X-Lab-User header selects
a fictional scenario. It has no security function. No kubeconfig is read.
"""
import argparse
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from uuid import uuid4

HOST = "127.0.0.1"
PATH = "/apis/apps/v1/namespaces/lesson-04/deployments"
SAMPLE = Path(__file__).with_name("web.json")


class Handler(BaseHTTPRequestHandler):
    server_version = "Lesson04/1"
    sys_version = ""

    def setup(self):
        super().setup()
        self.connection.settimeout(4)

    def log_message(self, fmt, *args):
        pass

    def send_result(self, code, reason, value):
        if code >= 400:
            value = dict(apiVersion="v1", kind="Status", status="Failure",
                         code=code, reason=reason, message=value)
        body = (json.dumps(value, indent=2) + "\n").encode()
        steps = " -> ".join(self.steps)
        if self.server.verbose:
            print(self.command, code, reason, "|", steps, flush=True)
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Lab-Steps", steps)
        self.end_headers()
        self.wfile.write(body)

    def handle_example(self):
        self.steps = ["authentication"]
        user = self.headers.get("X-Lab-User", "")
        if user not in ("reader", "writer"):
            return self.send_result(401, "Unauthorized", "Choose a fictional lab user.")
        self.steps.append("authorization")
        if user == "reader" and self.command == "POST":
            return self.send_result(403, "Forbidden", "The lab reader cannot create Deployments.")
        url = urlsplit(self.path)
        if self.command == "GET":
            self.steps.append("lookup")
            if url.path != PATH + "/web" or self.server.saved is None:
                return self.send_result(404, "NotFound", "No web Deployment is stored here.")
            return self.send_result(200, "OK", self.server.saved)
        if url.path != PATH:
            return self.send_result(404, "NotFound", "Use the lesson-04 deployments collection.")
        self.steps.append("decode")
        if url.query not in ("", "dryRun=All"):
            return self.send_result(400, "BadRequest", "Use dryRun=All or omit the query.")
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 32768:
                raise ValueError
            obj = json.loads(self.rfile.read(size))
        except (ValueError, RecursionError):
            return self.send_result(400, "BadRequest", "Expected a short JSON object.")
        if not isinstance(obj, dict) or not isinstance(obj.get("spec"), dict):
            return self.send_result(400, "BadRequest", "Expected an object with a spec.")
        # This teaching model accepts only the supplied sample and changes to replicas.
        baseline = json.loads(SAMPLE.read_text(encoding="utf-8"))
        n = obj["spec"].get("replicas")
        baseline["spec"]["replicas"] = n
        if obj != baseline:
            return self.send_result(400, "BadRequest", "Use web.json and change only spec.replicas.")
        self.steps.append("mutation")
        obj["metadata"]["labels"] = {"lesson": "04"}
        self.steps.append("object validation")
        if type(n) is not int or n < 0 or n > 2147483647:
            return self.send_result(422, "Invalid", "spec.replicas must be a nonnegative int32.")
        self.steps.append("validating admission")
        if n > 3:
            return self.send_result(403, "Forbidden", "Lab policy permits at most three replicas.")
        if self.server.saved is not None:
            self.steps.append("name conflict")
            return self.send_result(409, "AlreadyExists", "Deployment web exists in lesson-04.")
        if url.query == "dryRun=All":
            self.steps.append("dry run, no write")
        else:
            self.steps.append("write to memory")
            obj["metadata"].update(uid=str(uuid4()), resourceVersion="1", generation=1)
            self.server.saved = obj
        self.send_result(201, "Created", obj)

    do_POST = handle_example
    do_GET = handle_example


def exercise(server):
    def request(title, expected, who="writer", get=False, dry=False, count=2):
        path = PATH + ("/web" if get else "?dryRun=All" if dry else "")
        headers = {"X-Lab-User": who, "Content-Type": "application/json"}
        sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
        sample["spec"]["replicas"] = count
        client = http.client.HTTPConnection(HOST, server.server_port, timeout=5)
        try:
            client.request("GET" if get else "POST", path,
                           None if get else json.dumps(sample), headers)
            result = client.getresponse()
            data = json.loads(result.read())
            print("\n" + title)
            print("  HTTP", result.status, result.reason)
            print("  " + result.getheader("X-Lab-Steps"))
            if result.status >= 400:
                print("  " + data["message"])
            else:
                print("  Label added by the lab:", data["metadata"]["labels"])
            print("  Deployment stored:", "yes" if server.saved else "no")
            if result.status != expected:
                raise RuntimeError("Unexpected status in the example.")
        finally:
            client.close()

    request("1. Unknown identity", 401, who="unknown")
    request("2. Reader tries to create", 403, who="reader")
    request("3. Writer requests negative replicas", 422, count=-1)
    request("4. Writer requests four replicas", 403, count=4)
    request("5. Writer previews a valid Deployment", 201, dry=True)
    request("6. Reader checks for the previewed object", 404, who="reader", get=True)
    request("7. Writer creates the Deployment", 201)
    request("8. Reader checks for the saved object", 200, who="reader", get=True)
    request("9. Writer repeats the same create", 409)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true", help="Wait for curl on localhost.")
    parser.add_argument("--port", type=int, default=8765, help="Port for --serve only.")
    opt = parser.parse_args()
    print("Local teaching model | No Kubernetes access | All data stays in memory")
    with HTTPServer((HOST, opt.port if opt.serve else 0), Handler) as server:
        server.saved = None
        server.verbose = opt.serve
        if opt.serve:
            print("http://%s:%d%s" % (HOST, server.server_port, PATH), flush=True)
            print("Stop with Ctrl+C to discard the example.", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                return
        else:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                exercise(server)
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
