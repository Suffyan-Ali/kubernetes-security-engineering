"""Behavior checks for the recovered offline teaching models; no cluster required."""
import contextlib
import copy
import http.client
from http.server import HTTPServer
import importlib.util
import io
import json
from pathlib import Path
from threading import Thread
import unittest

BASE = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


trace = load_module("architecture_trace", BASE / "architecture/trace.py")
api = load_module("api_teaching_model", BASE / "api-lifecycle/lab.py")


class ArchitectureExamples(unittest.TestCase):
    def report(self, mode):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            trace.report(trace.example(mode))
        return output.getvalue()

    def test_healthy_has_two_ready_addresses(self):
        out = self.report("healthy")
        self.assertIn("Ready web Pods: 2 of 2 desired", out)
        self.assertIn("Matching Pods: 2", out)
        self.assertIn("10.244.1.9, 10.244.2.9", out)

    def test_pending_separates_placement_from_readiness(self):
        out = self.report("pending")
        self.assertIn("no node | Pending | Ready=False", out)
        self.assertIn("Insufficient cpu", out)
        self.assertIn("Ready web Pods: 1 of 2 desired", out)

    def test_warming_is_running_but_not_ready(self):
        out = self.report("warming")
        self.assertIn("worker-b | Running | Ready=False", out)
        self.assertIn("EndpointSlice addresses marked ready: 10.244.1.9", out)
        self.assertNotIn("10.244.2.9", out)

    def test_selector_mismatch_can_leave_pods_ready(self):
        out = self.report("mismatch")
        self.assertIn("Ready web Pods: 2 of 2 desired", out)
        self.assertIn("Matching Pods: 0", out)
        self.assertIn("EndpointSlice addresses marked ready: none", out)

    def test_other_namespace_is_excluded(self):
        items = trace.example("healthy")
        foreign = copy.deepcopy(items[-1])
        foreign["metadata"]["namespace"] = "unrelated"
        items.append(foreign)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            trace.report(items)
        self.assertIn("Ready web Pods: 2 of 2 desired", output.getvalue())

    def test_missing_deployment_is_explicit_error(self):
        with self.assertRaisesRegex(ValueError, "Include the web Deployment"):
            trace.report([])


class ApiLifecycleModel(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), api.Handler)
        self.server.saved = None
        self.server.verbose = False
        self.thread = Thread(
            target=lambda: self.server.serve_forever(poll_interval=0.01), daemon=True
        )
        self.thread.start()
        self.sample = json.loads(api.SAMPLE.read_text())

    def tearDown(self):
        self.server.shutdown()
        self.thread.join(timeout=2)
        self.server.server_close()

    def request(self, user="writer", method="POST", body=None, suffix=""):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        payload = None if method == "GET" else json.dumps(self.sample if body is None else body)
        try:
            conn.request(method, api.PATH + suffix, payload,
                         {"X-Lab-User": user, "Content-Type": "application/json"})
            response = conn.getresponse()
            data = json.loads(response.read())
            return response.status, response.getheader("X-Lab-Steps"), data
        finally:
            conn.close()

    def test_unknown_identity_cannot_persist(self):
        code, steps, _ = self.request(user="unknown")
        self.assertEqual(code, 401)
        self.assertEqual(steps, "authentication")
        self.assertIsNone(self.server.saved)

    def test_reader_cannot_create(self):
        code, steps, _ = self.request(user="reader")
        self.assertEqual(code, 403)
        self.assertTrue(steps.endswith("authorization"))
        self.assertIsNone(self.server.saved)

    def test_negative_replicas_fail_object_validation(self):
        self.sample["spec"]["replicas"] = -1
        code, steps, _ = self.request()
        self.assertEqual(code, 422)
        self.assertTrue(steps.endswith("object validation"))
        self.assertIsNone(self.server.saved)

    def test_boolean_replicas_not_accepted_as_integer(self):
        self.sample["spec"]["replicas"] = True
        self.assertEqual(self.request()[0], 422)

    def test_replica_policy_failure_is_distinct_from_rbac(self):
        self.sample["spec"]["replicas"] = 4
        code, steps, _ = self.request()
        self.assertEqual(code, 403)
        self.assertTrue(steps.endswith("validating admission"))
        self.assertIsNone(self.server.saved)

    def test_dry_run_mutates_response_without_persisting(self):
        code, steps, data = self.request(suffix="?dryRun=All")
        self.assertEqual(code, 201)
        self.assertTrue(steps.endswith("dry run, no write"))
        self.assertEqual(data["metadata"]["labels"], {"lesson": "04"})
        self.assertIsNone(self.server.saved)
        self.assertEqual(self.request(user="reader", method="GET", suffix="/web")[0], 404)

    def test_create_read_and_conflict_preserve_identity(self):
        code, steps, created = self.request()
        self.assertEqual(code, 201)
        self.assertTrue(steps.endswith("write to memory"))
        code, _, read = self.request(user="reader", method="GET", suffix="/web")
        self.assertEqual(code, 200)
        self.assertEqual(created["metadata"]["uid"], read["metadata"]["uid"])
        self.assertEqual(self.request()[0], 409)
        self.assertEqual(self.server.saved["metadata"]["uid"], created["metadata"]["uid"])

    def test_only_supplied_resource_shape_is_accepted(self):
        self.sample["metadata"]["namespace"] = "unrelated"
        self.assertEqual(self.request()[0], 400)
        self.assertIsNone(self.server.saved)

    def test_unknown_query_is_rejected(self):
        self.assertEqual(self.request(suffix="?unexpected=true")[0], 400)
        self.assertIsNone(self.server.saved)

    def test_nine_original_http_examples(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            api.exercise(self.server)
        self.assertEqual(output.getvalue().count("\n  HTTP "), 9)
        self.assertIsNotNone(self.server.saved)


if __name__ == "__main__":
    unittest.main()
