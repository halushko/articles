"""Run with python3 rest_test.py [base_url]."""
import json
import sys
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = sys.argv.pop(1).rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8080"


class ConnectionTest(unittest.TestCase):
    def call(self, path, status=200, body=None):
        request = Request(BASE + "/api" + path,
                          data=None if body is None else json.dumps(body).encode(),
                          headers={"Content-Type": "application/json"})
        try:
            response = urlopen(request, timeout=5)
        except HTTPError as error:
            response = error
        with response:
            self.assertEqual(response.code, status)
            return json.load(response)

    def create(self):
        result = self.call("/applications", 201, {"name": "REST Subscriber", "address": "1 Research Street"})
        self.assertEqual(result["status"], "awaiting_signature")
        self.assertEqual(result["contract"]["status"], "pending")
        return "/applications/" + result["id"]

    def test_activation(self):
        path = self.create()
        self.call(path + "/activate", 409, {})
        self.call(path + "/payment", 409, {"decision": "approve"})
        record = self.call(path + "/signature", 200, {"decision": "approve"})
        self.assertEqual(record["status"], "awaiting_payment")
        self.assertEqual(record["contract"]["status"], "signed")
        self.assertEqual(record["payment"]["status"], "pending")
        record = self.call(path + "/payment", 200, {"decision": "approve"})
        self.assertEqual(record["status"], "ready_to_activate")
        self.assertEqual(record["payment"]["status"], "paid")
        self.call(path + "/payment", 409, {"decision": "reject"})
        self.assertEqual(self.call(path + "/activate", 200, {})["status"], "active")
        self.assertEqual(self.call(path)["status"], "active")

    def test_signature_refused(self):
        path = self.create()
        record = self.call(path + "/signature", 200, {"decision": "reject"})
        self.assertEqual(record["status"], "signature_refused")
        self.assertEqual(record["contract"]["status"], "refused")
        self.assertIsNone(record["payment"])
        self.call(path + "/payment", 409, {"decision": "approve"})
        self.call(path + "/activate", 409, {})
        self.assertEqual(self.call(path)["status"], "signature_refused")

    def test_payment_declined(self):
        path = self.create()
        self.call(path + "/signature", 200, {"decision": "approve"})
        record = self.call(path + "/payment", 200, {"decision": "reject"})
        self.assertEqual(record["status"], "payment_declined")
        self.assertEqual(record["payment"]["status"], "declined")
        self.call(path + "/activate", 409, {})
        self.assertEqual(self.call(path)["status"], "payment_declined")

    def test_pinned_version(self):
        version = self.call("/version")
        self.assertEqual(len(version["components"]), 6)
        for sha in version["components"].values():
            self.assertRegex(sha, r"^[0-9a-f]{40}$")

    def test_external_failure_and_events(self):
        path = self.create()
        result = self.call(path + "/signature", 200, {"decision": "reject", "reason": "provider_unavailable"})
        self.assertEqual(result["reason"], "provider_unavailable")
        events = self.call("/events")
        self.assertTrue(any(e["application_id"] == result["id"] and e["reason"] == "provider_unavailable" for e in events))
        self.call("/reset", 400, {"confirm": "wrong"})
        self.assertEqual(self.call(path)["status"], "signature_refused")

    def test_invalid_input_and_list(self):
        self.call("/applications", 400, {"name": " ", "address": "4"})
        path = self.create()
        self.call(path + "/signature", 400, {"decision": []})
        record = self.call(path)
        self.assertIn(record, self.call("/applications"))
        self.assertEqual(record["status"], "awaiting_signature")
        self.call("/applications/unknown", 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
