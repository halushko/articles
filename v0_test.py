"""V0 acceptance. Run against a disposable database via BASE_URL."""
import json
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

BASE = os.environ.get("BASE_URL", "http://localhost:8081")
class V0Test(unittest.TestCase):
    def call(self, path, body=None, status=200, role="operator", key=None):
        headers = {"Content-Type": "application/json", "X-Demo-Role": role,
                   "X-Demo-Actor": "operator-1" if role == "operator" else "subscriber-1"}
        if body is not None:
            headers["Idempotency-Key"] = key or uuid4().hex
        request = Request(BASE + "/api/v0" + path,
                          data=None if body is None else json.dumps(body).encode(), headers=headers)
        try:
            response = urlopen(request, timeout=8)
        except HTTPError as error:
            response = error
        with response:
            result = json.load(response)
            self.assertEqual(response.code, status, result)
            return result

    def application(self, speed=100, ipv4=False, **extra):
        data = {"name": "Acceptance Subscriber", "phone": "+380501234567",
                "email": "", "address": {"city": "Kyiv", "street": "Test", "building": "1", "apartment": ""},
                "offeringId": "internet-" + str(speed), "ipv4": ipv4, **extra}
        return self.call("/applications", data, 201, "subscriber")

    def qualify(self, app, network="gigabit", ipv4="available"):
        self.call("/applications/" + app["id"] + "/claim", {})
        return self.call("/applications/" + app["id"] + "/qualifications",
                         {"simulation": {"network": network, "ipv4": ipv4, "visit": True, "estimateDays": 3}})

    def order(self, speed=100, ipv4=False, network="gigabit", pool="available"):
        app = self.application(speed, ipv4)
        qualified = self.qualify(app, network, pool)
        result = self.call("/applications/" + app["id"] + "/accept-terms",
                           {"offerRevision": qualified["application"]["offerRevision"]}, 201, "subscriber")
        return result

    def paid(self, speed=100, ipv4=False):
        result = self.order(speed, ipv4)
        self.call("/agreements/" + result["agreement"]["id"] + "/signature",
                  {"outcome": "confirmed"}, role="subscriber")
        current = self.call("/orders/" + result["order"]["id"])
        self.call("/invoices/" + current["invoice"]["id"] + "/payment-attempts",
                  {"outcome": "confirmed"}, role="subscriber")
        self.call("/orders/" + current["order"]["id"] + "/appointment",
                  {"start": "2026-12-03T09:00:00Z", "end": "2026-12-03T12:00:00Z", "reason": "Initial agreement"})
        self.call("/orders/" + current["order"]["id"] + "/ready", {})
        return self.call("/orders/" + current["order"]["id"])

    def test_reschedule_and_overdue(self):
        result = self.paid()
        order = result["order"]["id"]
        previous = result["appointment"]["id"]
        self.call("/orders/" + order + "/appointment", {"start":"2026-01-01T09:00:00Z","end":"2026-01-01T12:00:00Z","reason":""}, 400)
        changed = self.call("/orders/" + order + "/appointment",
                            {"start":"2026-01-01T09:00:00Z","end":"2026-01-01T12:00:00Z","reason":"Customer requested earlier interval"})
        self.assertEqual(changed["appointment"]["id"], previous)
        self.assertTrue(changed["appointment"]["overdue"])
        self.assertEqual(len(changed["appointment"]["history"]), 1)
        self.assertEqual(changed["order"]["state"], "in_progress")
        public = self.call("/orders/" + order, role="subscriber")
        self.assertEqual(public["appointment"]["reason"], "Customer requested earlier interval")

    def test_create_replay_stale_offer_and_concurrent_payment(self):
        data = {"name":"Concurrent", "phone":"+380501234567", "offeringId":"internet-100", "ipv4":False,
                "address":{"city":"Kyiv","street":"Study","building":"3"}}
        key = uuid4().hex
        app = self.call("/applications", data, 201, "subscriber", key)
        self.assertEqual(app, self.call("/applications", data, 201, "subscriber", key))
        self.call("/applications", {**data, "name":"Different"}, 409, "subscriber", key)
        first = self.qualify(app)
        second = self.call("/applications/" + app["id"] + "/qualifications", {"simulation":{"network":"hundred"}})
        self.call("/applications/" + app["id"] + "/accept-terms",
                  {"offerRevision":first["application"]["offerRevision"]}, 409, "subscriber")
        result = self.call("/applications/" + app["id"] + "/accept-terms",
                           {"offerRevision":second["application"]["offerRevision"]}, 201, "subscriber")
        self.call("/agreements/" + result["agreement"]["id"] + "/signature", {"outcome":"confirmed"}, role="subscriber")
        invoice = self.call("/orders/" + result["order"]["id"])["invoice"]["id"]
        key = uuid4().hex
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(self.call, "/invoices/" + invoice + "/payment-attempts",
                       {"outcome":"confirmed"}, 200, "subscriber", key) for _ in range(2)]
            responses = [future.result() for future in futures]
        self.assertEqual(responses[0], responses[1])
        current = self.call("/orders/" + result["order"]["id"])
        self.assertEqual(len([a for a in current["attempts"] if a["kind"] == "paymentAttempt"]), 1)
        self.assertEqual(current["invoice"]["creditedMinor"], 25000)

    @unittest.skipUnless(os.environ.get("ALLOW_RESET") == "1", "requires disposable data")
    def test_z_scoped_reset_and_archive(self):
        old = Request(BASE + "/api/applications",
                      data=json.dumps({"name":"Legacy fixture", "address":"Old address"}).encode(),
                      headers={"Content-Type":"application/json"})
        with urlopen(old) as response:
            legacy = json.load(response)
        archive = self.call("/archive")
        before = next(item for item in archive if item["record"]["id"] == legacy["id"])
        data = {"name":"Renewed", "phone":"+380501234567", "offeringId":"internet-100", "ipv4":False,
                "address":{"city":"Kyiv","street":"Old address","building":"1"}, "sourceLegacyId":legacy["id"]}
        # Demo subscribers carry their old browser-owned IDs into the archive request.
        request = Request(BASE + "/api/v0/applications", data=json.dumps(data).encode(), headers={
            "Content-Type":"application/json", "X-Demo-Role":"subscriber",
            "X-Demo-Actor":"subscriber-1", "X-Legacy-Ids":legacy["id"], "Idempotency-Key":uuid4().hex})
        with urlopen(request) as response:
            new = json.load(response)
            self.assertEqual(response.code, 201)
        self.assertEqual(new["sourceLegacyId"], legacy["id"])
        self.assertNotEqual(new["id"], legacy["id"])
        self.assertIsNone(self.call("/applications/" + new["id"])["invoice"])
        self.call("/reset", {"scope":"v0","confirm":"wrong"}, 400)
        self.call("/reset", {"scope":"all","confirm":"RESET"}, 400)
        self.call("/reset", {"scope":"v0","confirm":"RESET"})
        self.assertEqual(self.call("/applications"), [])
        after = next(item for item in self.call("/archive") if item["record"]["id"] == legacy["id"])
        self.assertEqual(before, after)
        events = self.call("/events")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["action"], "reset")

    def test_revision_guard(self):
        app = self.application()
        self.call("/applications/" + app["id"] + "/claim", {"expectedRevision":app["revision"]})
        self.call("/applications/" + app["id"] + "/clarification",
                  {"message":"Clarify", "expectedRevision":app["revision"]}, 409)

    def test_catalog_and_no_ipv4_only(self):
        catalog = self.call("/catalog", role="subscriber")
        self.assertEqual([x["monthlyMinor"] for x in catalog["base"]], [25000, 40000])
        self.assertEqual(catalog["options"][0]["monthlyMinor"], 8000)
        self.application(100, True)
        self.call("/applications", {"offeringId": "static-ipv4"}, 400, "subscriber")

    def test_idempotency_and_validation(self):
        app = self.application()
        self.assertIsNone(app.get("orderId"))
        self.assertEqual(app["state"], "submitted")
        self.call("/applications", {}, 400, "subscriber")
        self.call("/applications/" + app["id"] + "/claim", {}, 403, "subscriber")
        self.call("/applications/" + app["id"] + "/accept-terms", {"offerRevision": 0}, 409, "subscriber")

    def test_all_four_offers_and_activation_guards(self):
        for speed, option, expected in [(100,False,25000),(1000,False,40000),(100,True,33000),(1000,True,48000)]:
            with self.subTest(speed=speed, ipv4=option):
                result = self.order(speed, option)
                self.assertEqual(result["order"]["monthlyMinor"], expected)
                identifier = result["order"]["id"]
                self.call("/orders/" + identifier + "/activate", {"outcome":"confirmed"}, 409)
                self.call("/agreements/" + result["agreement"]["id"] + "/signature", {"outcome":"confirmed"}, role="subscriber")
                current = self.call("/orders/" + identifier)
                self.call("/invoices/" + current["invoice"]["id"] + "/payment-attempts", {"outcome":"confirmed"}, role="subscriber")
                self.call("/orders/" + identifier + "/appointment", {"start":"2026-12-03T09:00:00Z","end":"2026-12-03T12:00:00Z","reason":"Agreed"})
                self.call("/orders/" + identifier + "/ready", {})
                current = self.call("/orders/" + identifier + "/activate", {"outcome":"confirmed"})
                self.assertEqual(current["order"]["state"], "completed")
                self.assertEqual(current["inventory"]["internet"]["state"], "active")
                self.assertEqual(bool(current["inventory"].get("ipv4")), option)

    def test_qualification_alternatives(self):
        app = self.application(1000, True)
        result = self.qualify(app, "hundred", "exhausted")
        self.assertEqual(result["qualification"]["state"], "alternative")
        self.assertIsNone(result["application"].get("orderId"))
        accepted = self.call("/applications/" + app["id"] + "/accept-terms",
                             {"offerRevision": result["application"]["offerRevision"]}, 201, "subscriber")
        self.assertEqual(accepted["order"]["offeringId"], "internet-100")
        self.assertFalse(accepted["order"]["ipv4"])
        self.assertEqual(accepted["order"]["monthlyMinor"], 25000)
        app = self.application(1000, True)
        self.qualify(app, "hundred", "exhausted")
        self.call("/applications/" + app["id"] + "/cancel", {"reason":"Alternative declined"}, role="subscriber")
        app = self.application()
        self.assertEqual(self.qualify(app, "none")["application"]["state"], "unavailable")
        app = self.application()
        self.assertEqual(self.qualify(app, "clarify")["application"]["state"], "awaiting_clarification")
        self.call("/applications/" + app["id"] + "/clarification-response",
                  {"message":"Entrance B", "address":app["address"]}, role="subscriber")

    def test_signing_and_payment_retries(self):
        result = self.order()
        agreement = result["agreement"]["id"]
        failed = self.call("/agreements/" + agreement + "/signature", {"outcome":"provider_unavailable"}, role="subscriber")
        self.assertEqual(failed["agreement"]["state"], "pending")
        self.call("/agreements/" + agreement + "/signature", {"outcome":"confirmed"}, role="subscriber")
        current = self.call("/orders/" + result["order"]["id"])
        invoice = current["invoice"]["id"]
        declined = self.call("/invoices/" + invoice + "/payment-attempts", {"outcome":"bank_declined"}, role="subscriber")
        self.assertEqual(declined["invoice"]["state"], "unpaid")
        key = uuid4().hex
        paid = self.call("/invoices/" + invoice + "/payment-attempts", {"outcome":"confirmed"}, role="subscriber", key=key)
        repeated = self.call("/invoices/" + invoice + "/payment-attempts", {"outcome":"confirmed"}, role="subscriber", key=key)
        self.assertEqual(paid, repeated)
        self.call("/invoices/" + invoice + "/payment-attempts", {"outcome":"bank_declined"}, 409, "subscriber", key)
        self.call("/invoices/" + invoice + "/payment-attempts", {"outcome":"confirmed"}, 409, "subscriber")
        self.call("/orders/" + result["order"]["id"] + "/cancel", {"reason":"Cancel"}, 409)
        result = self.order()
        self.call("/agreements/" + result["agreement"]["id"] + "/signature", {"outcome":"refused"}, role="subscriber")
        self.assertEqual(self.call("/orders/" + result["order"]["id"])["order"]["state"], "cancelled")

    def test_notes_and_partial_recovery(self):
        result = self.paid(100, True)
        appid = result["application"]["id"]
        self.call("/applications/" + appid + "/notes", {"text":"Internal-only marker"}, 201)
        self.call("/applications/" + appid + "/notes", role="subscriber", status=403)
        public = self.call("/applications/" + appid, role="subscriber")
        self.assertNotIn("Internal-only marker", json.dumps(public))
        partial = self.call("/orders/" + result["order"]["id"] + "/activate", {"outcome":"ipv4_failed"})
        self.assertEqual(partial["order"]["state"], "partial")
        self.assertEqual(partial["inventory"]["internet"]["state"], "active")
        final = self.call("/orders/" + result["order"]["id"] + "/activate", {"outcome":"confirmed"})
        self.assertEqual(final["order"]["state"], "completed")

if __name__ == "__main__":
    unittest.main(verbosity=2)
