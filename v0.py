"""Application commands and role-specific read projections for the Linea baseline."""
import hashlib
import json
import re
from datetime import date, datetime, timezone

import appointments
import billing
import catalog
import contracts
import inventory
import qualification
import signing
import storage


class Error(Exception):
    def __init__(self, status, message, code="invalid_request", **details):
        super().__init__(message)
        self.status = status
        self.payload = {"error": message, "code": code, **details}


class Service:
    def __init__(self, db, headers):
        self.db = db
        self.role = headers.get("X-Demo-Role", "subscriber")
        self.actor = headers.get("X-Demo-Actor", "demo-subscriber" if self.role == "subscriber" else "operator-1")
        self.headers = headers
        if self.role not in ("subscriber", "operator"):
            raise Error(400, "Unknown demo role.")
        if not self.actor or len(self.actor) > 100:
            raise Error(400, "Invalid demo actor.")
        self.correlation = storage.new("correlation")["id"]

    def require_role(self, role):
        if self.role != role:
            raise Error(403, "This operation requires the " + role + " role.", "role_required")

    def entity(self, kind, identifier):
        value = storage.get(self.db, kind, identifier)
        if value is None:
            raise Error(404, "Record not found.", "not_found")
        return value

    def application(self, identifier):
        value = self.entity("applications", identifier)
        if self.role == "subscriber" and value["subscriberId"] != self.actor:
            raise Error(404, "Record not found.", "not_found")
        return value

    def order(self, identifier):
        value = self.entity("orders", identifier)
        self.application(value["applicationId"])
        return value

    def guard(self, entity, allowed, action):
        if entity["state"] not in allowed:
            raise Error(409, "Action is unavailable in the current state.", "invalid_transition",
                        entity=entity["id"], currentState=entity["state"], action=action)

    def check_revision(self, entity, data):
        if "expectedRevision" in data and data["expectedRevision"] != entity.get("revision"):
            raise Error(409, "This record has changed. Refresh before continuing.", "stale_revision",
                        entity=entity["id"], currentRevision=entity.get("revision"))

    def event(self, app_id, action, state, reason, **details):
        value = {
            "createdAt": storage.now(), "applicationId": app_id, "action": action,
            "state": state, "reason": reason, "actorId": self.actor, "role": self.role,
            "correlationId": self.correlation, "source": self.headers.get("X-Client-Source", "REST"),
            **details,
        }
        cursor = self.db.execute("INSERT INTO v0_events(data) VALUES (?)", (json.dumps(value),))
        value["id"] = cursor.lastrowid
        return value

    def events(self, app_id=None):
        visible = {a["id"] for a in storage.all_records(self.db, "applications")
                   if self.role == "operator" or a["subscriberId"] == self.actor}
        values = []
        for identifier, raw in self.db.execute("SELECT id,data FROM v0_events ORDER BY id DESC"):
            value = json.loads(raw)
            if value["applicationId"] in visible or value["applicationId"] is None and self.role == "operator":
                if app_id is None or value["applicationId"] == app_id:
                    values.append({**value, "id": identifier})
        return values

    def snapshot(self, app):
        result = {"application": app, "qualification": None, "order": None, "agreement": None,
                  "invoice": None, "attempts": [], "appointment": None, "inventory": None,
                  "events": self.events(app["id"])}
        if app.get("qualificationId"):
            result["qualification"] = self.entity("qualifications", app["qualificationId"])
        if app.get("orderId"):
            order = self.entity("orders", app["orderId"])
            result["order"] = order
            for key, kind in (("agreement", "agreements"), ("invoice", "invoices"),
                              ("appointment", "appointments"), ("inventory", "inventory")):
                if order.get(key + "Id"):
                    result[key] = self.entity(kind, order[key + "Id"])
            result["attempts"] = [a for a in storage.all_records(self.db, "attempts") if a["orderId"] == order["id"]]
            if result["appointment"]:
                result["appointment"]["overdue"] = order["state"] not in ("completed", "cancelled") and appointments.timestamp(result["appointment"]["end"]) < datetime.now(timezone.utc)
        if self.role == "operator":
            result["notes"] = [note for note in storage.all_records(self.db, "notes") if note["applicationId"] == app["id"]]
        return result

    def validate_application(self, data):
        errors = {}
        for key in ("name", "phone"):
            if not isinstance(data.get(key), str) or not data[key].strip() or len(data[key]) > 200:
                errors[key] = "Required, up to 200 characters."
        if isinstance(data.get("phone"), str) and not re.fullmatch(r"\+?[\d ()-]{7,30}", data["phone"]):
            errors["phone"] = "Enter a valid phone number."
        email = data.get("email", "")
        if not isinstance(email, str) or len(email) > 254 or email and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            errors["email"] = "Enter a valid email address."
        address = data.get("address")
        if not isinstance(address, dict):
            address = {}
        for key in ("city", "street", "building"):
            if not isinstance(address.get(key), str) or not address[key].strip() or len(address[key]) > 200:
                errors["address." + key] = "Required, up to 200 characters."
        if not isinstance(address.get("apartment", ""), str) or len(address.get("apartment", "")) > 100:
            errors["address.apartment"] = "Up to 100 characters."
        desired = data.get("desiredDate")
        if desired:
            try:
                date.fromisoformat(desired)
            except (ValueError, TypeError):
                errors["desiredDate"] = "Use YYYY-MM-DD."
        try:
            offer = catalog.quote(data.get("offeringId"), data.get("ipv4", False))
        except ValueError as error:
            errors["offeringId"] = str(error)
            offer = None
        if errors:
            raise Error(400, "Check the highlighted fields.", "validation", fields=errors)
        return {"name": data["name"].strip(), "phone": data["phone"].strip(), "email": email.strip(),
                "address": {key: value.strip() for key, value in address.items() if key in ("city","street","building","apartment")},
                "desiredDate": desired or None, "requested": offer}

    def execute(self, method, path, data):
        if method == "GET":
            self.db.execute("BEGIN")
            return self.read(path)
        required = path == "/applications" or any(path.endswith("/" + action) for action in
                   ("accept-terms", "signature", "payment-attempts", "activate"))
        key = self.headers.get("Idempotency-Key", "")
        if required and (not key or len(key) > 200):
            raise Error(400, "Idempotency-Key is required.", "idempotency_required")
        self.db.execute("BEGIN IMMEDIATE")
        fingerprint = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
        scope = json.dumps([self.role, self.actor, path, key]) if key else None
        if scope:
            previous = self.db.execute("SELECT fingerprint,code,data FROM v0_replays WHERE scope=?", (scope,)).fetchone()
            if previous:
                if previous[0] != fingerprint:
                    raise Error(409, "The idempotency key was used with different input.", "idempotency_conflict")
                return previous[1], json.loads(previous[2])
        try:
            code, result = self.write(path, data)
        except (ValueError, KeyError, TypeError) as error:
            raise Error(400, str(error)) from None
        if scope:
            self.db.execute("INSERT INTO v0_replays VALUES (?,?,?,?)", (scope, fingerprint, code, json.dumps(result)))
        return code, result

    def read(self, path):
        if path == "/catalog":
            return 200, catalog.catalog()
        if path == "/applications":
            return 200, [self.snapshot(app) for app in storage.all_records(self.db, "applications")
                         if self.role == "operator" or app["subscriberId"] == self.actor]
        if path == "/events":
            return 200, self.events()
        if path == "/archive":
            return 200, self.archive()
        parts = path.strip("/").split("/")
        if len(parts) == 2 and parts[0] == "applications":
            return 200, self.snapshot(self.application(parts[1]))
        if len(parts) == 2 and parts[0] == "orders":
            order = self.order(parts[1])
            return 200, self.snapshot(self.application(order["applicationId"]))
        if len(parts) == 2 and parts[0] == "qualifications":
            result = self.entity("qualifications", parts[1])
            self.application(result["applicationId"])
            return 200, result
        if len(parts) == 3 and parts[0] == "applications" and parts[2] == "notes":
            self.require_role("operator")
            return 200, self.snapshot(self.application(parts[1]))["notes"]
        raise Error(404, "Route not found.", "not_found")

    def archive(self):
        allowed = self.headers.get("X-Legacy-Ids", "").split(",")
        records = []
        for row in self.db.execute("SELECT data FROM applications ORDER BY rowid DESC"):
            record = json.loads(row[0])
            if self.role == "operator" or record["id"] in allowed:
                events = [json.loads(raw) for (raw,) in self.db.execute(
                    "SELECT json_object('createdAt',created_at,'action',action,'state',state,'reason',reason) FROM events WHERE application_id=? ORDER BY id", (record["id"],))]
                records.append({"modelVersion": "legacy-v1-v3", "record": record, "events": events})
        return records

    def write(self, path, data):
        if path == "/reset":
            self.require_role("operator")
            if data.get("confirm") != "RESET" or data.get("scope") not in ("v0", "all"):
                raise Error(400, "Specify scope v0/all and confirm RESET.")
            if data["scope"] == "all" and data.get("archiveConfirm") != "DELETE ARCHIVE":
                raise Error(400, "Archive deletion requires DELETE ARCHIVE.")
            for name in storage.TABLES:
                self.db.execute(f"DELETE FROM v0_{name}")
            self.db.execute("DELETE FROM v0_events")
            self.db.execute("DELETE FROM v0_replays")
            self.db.execute("UPDATE v0_ipv4 SET order_id=NULL")
            if data["scope"] == "all":
                self.db.execute("DELETE FROM applications")
                self.db.execute("DELETE FROM events")
            self.event(None, "reset", "empty", "confirmed", scope=data["scope"])
            return 200, {"state": "reset", "scope": data["scope"]}
        if path == "/applications":
            self.require_role("subscriber")
            fields = self.validate_application(data)
            source = data.get("sourceLegacyId")
            if source and source not in [item["record"]["id"] for item in self.archive()]:
                raise Error(404, "Legacy source unavailable.")
            app = storage.new("application", **fields, state="submitted", subscriberId=self.actor,
                              sourceLegacyId=source, offerRevision=0, assignedTo=None)
            app["number"] = "LN-" + app["id"][:8].upper()
            storage.save(self.db, "applications", app)
            self.event(app["id"], "submitted", app["state"], "subscriber_request")
            return 201, app
        parts = path.strip("/").split("/")
        if len(parts) != 3:
            raise Error(404, "Route not found.")
        kind, identifier, action = parts
        if kind == "applications":
            return self.application_command(identifier, action, data)
        if kind == "orders":
            return self.order_command(identifier, action, data)
        if kind == "agreements" and action == "signature":
            return self.sign(identifier, data)
        if kind == "invoices" and action == "payment-attempts":
            return self.pay(identifier, data)
        raise Error(404, "Route not found.")

    def application_command(self, identifier, action, data):
        app = self.application(identifier)
        self.check_revision(app, data)
        if action in ("claim", "clarification", "qualifications", "notes"):
            self.require_role("operator")
        if action in ("accept-terms", "clarification-response"):
            self.require_role("subscriber")
        if action == "claim":
            self.guard(app, ("submitted", "in_review", "awaiting_clarification", "awaiting_acceptance"), action)
            app["assignedTo"] = self.actor
            if app["state"] == "submitted":
                app["state"] = "in_review"
        elif action == "notes":
            text = self.text(data.get("text"))
            note = storage.new("note", applicationId=identifier, text=text, actorId=self.actor, role=self.role)
            storage.save(self.db, "notes", note)
            return 201, note
        elif action == "clarification":
            self.guard(app, ("in_review", "awaiting_acceptance"), action)
            app["clarification"] = self.text(data.get("message"))
            app["state"] = "awaiting_clarification"
            app["offerRevision"] += 1
        elif action == "clarification-response":
            self.guard(app, ("awaiting_clarification",), action)
            app["clarificationResponse"] = self.text(data.get("message"))
            if "address" in data:
                validated = self.validate_application({**app, **app["requested"], **data})
                app["address"] = validated["address"]
            app["state"] = "in_review"
        elif action == "qualifications":
            self.guard(app, ("in_review", "awaiting_acceptance"), action)
            simulation = data.get("simulation", {})
            if not isinstance(simulation, dict):
                raise Error(400, "Simulation must be an object.")
            result = storage.new("qualification", applicationId=identifier, checkedAt=storage.now(),
                                 **qualification.evaluate(app, simulation))
            storage.save(self.db, "qualifications", result)
            app["qualificationId"] = result["id"]
            app["offerRevision"] += 1
            app["proposal"] = result["proposal"]
            app["state"] = {"qualified":"awaiting_acceptance", "alternative":"awaiting_acceptance",
                            "needs_clarification":"awaiting_clarification", "unqualified":"unavailable",
                            "error":"in_review"}[result["state"]]
            app["reason"] = result["reason"]
            if result["state"] == "needs_clarification":
                app["clarification"] = "Please clarify the service address."
            storage.save(self.db, "applications", app)
            self.event(identifier, action, app["state"], result["reason"], simulation=result["simulation"],
                       qualificationId=result["id"], offerRevision=app["offerRevision"])
            return 200, self.snapshot(app)
        elif action == "accept-terms":
            self.guard(app, ("awaiting_acceptance",), action)
            if data.get("offerRevision") != app["offerRevision"]:
                raise Error(409, "The offer has changed. Review the latest terms.", "stale_offer")
            order = storage.new("order", applicationId=identifier, state="acknowledged",
                                **app["proposal"], acceptedAt=storage.now(), offerRevision=app["offerRevision"])
            agreement = contracts.issue_v0(order)
            storage.save(self.db, "agreements", agreement)
            order["agreementId"] = agreement["id"]
            storage.save(self.db, "orders", order)
            app["orderId"] = order["id"]
            app["state"] = "accepted"
            storage.save(self.db, "applications", app)
            self.event(identifier, action, "acknowledged", "terms_accepted", orderId=order["id"])
            return 201, self.snapshot(app)
        elif action == "cancel":
            self.guard(app, ("submitted", "in_review", "awaiting_clarification", "awaiting_acceptance"), action)
            app["reason"] = self.text(data.get("reason"))
            app["state"] = "cancelled"
        else:
            raise Error(404, "Route not found.")
        storage.save(self.db, "applications", app)
        self.event(identifier, action, app["state"], data.get("reason", data.get("message", "confirmed")))
        return 200, self.snapshot(app)

    @staticmethod
    def text(value):
        if not isinstance(value, str) or not value.strip() or len(value) > 2000:
            raise Error(400, "Enter 1–2000 characters.")
        return value.strip()

    def sign(self, identifier, data):
        self.require_role("subscriber")
        agreement = self.entity("agreements", identifier)
        self.check_revision(agreement, data)
        order = self.order(agreement["orderId"])
        self.guard(order, ("acknowledged", "in_progress"), "signature")
        self.guard(agreement, ("pending",), "signature")
        outcome = data.get("outcome")
        if outcome not in ("confirmed", "refused", "provider_unavailable"):
            raise Error(400, "Unknown signature outcome.")
        state, attempt_state = signing.result_v0(outcome)
        agreement["state"] = state
        if state == "signed":
            agreement["signedAt"] = storage.now()
            invoice = billing.issue_v0(order)
            storage.save(self.db, "invoices", invoice)
            order["invoiceId"] = invoice["id"]
            order["state"] = "in_progress"
        if state == "refused":
            order["state"] = "cancelled"
            order["reason"] = "signature_refused"
        attempt = storage.new("signingAttempt", orderId=order["id"], state=attempt_state, reason=outcome,
                              actorId=self.actor, agreementId=identifier)
        storage.save(self.db, "attempts", attempt)
        storage.save(self.db, "agreements", agreement)
        storage.save(self.db, "orders", order)
        self.event(order["applicationId"], "signature", state, outcome, attemptId=attempt["id"])
        return 200, self.snapshot(self.application(order["applicationId"]))

    def pay(self, identifier, data):
        self.require_role("subscriber")
        invoice = self.entity("invoices", identifier)
        self.check_revision(invoice, data)
        order = self.order(invoice["orderId"])
        self.guard(order, ("in_progress",), "payment")
        self.guard(invoice, ("unpaid",), "payment")
        outcome = data.get("outcome")
        if outcome not in ("confirmed", "bank_declined", "provider_unavailable"):
            raise Error(400, "Unknown payment outcome.")
        attempt = storage.new("paymentAttempt", orderId=order["id"], invoiceId=identifier,
                              state=billing.result_v0(outcome), reason=outcome, actorId=self.actor)
        storage.save(self.db, "attempts", attempt)
        if attempt["state"] == "succeeded":
            invoice["state"] = "paid"
            invoice["paidAt"] = storage.now()
            invoice["creditedMinor"] = invoice["amountMinor"]
            storage.save(self.db, "invoices", invoice)
        self.event(order["applicationId"], "payment", invoice["state"], outcome, attemptId=attempt["id"])
        return 200, self.snapshot(self.application(order["applicationId"]))

    def order_command(self, identifier, action, data):
        order = self.order(identifier)
        self.check_revision(order, data)
        app = self.application(order["applicationId"])
        if action != "cancel":
            self.require_role("operator")
        self.guard(order, ("acknowledged", "in_progress", "blocked", "partial"), action)
        if action == "appointment":
            values = appointments.interval(data)
            previous = storage.get(self.db, "appointments", order.get("appointmentId", ""))
            history = previous.get("history", []) + [{"start":previous["start"], "end":previous["end"],
                        "reason":previous["reason"], "changedAt":previous["updatedAt"]}] if previous else []
            appointment = previous or storage.new("appointment", orderId=identifier)
            appointment.update(values, history=history, state="agreed", agreedBy=self.actor)
            storage.save(self.db, "appointments", appointment)
            order["appointmentId"] = appointment["id"]
        elif action == "ready":
            if not order.get("appointmentId"):
                raise Error(409, "Agree the connection interval before marking work ready.", "appointment_required")
            order["workReady"] = True
            order["workReadyAt"] = storage.now()
        elif action == "cancel":
            invoice = storage.get(self.db, "invoices", order.get("invoiceId", ""))
            if invoice and invoice["state"] == "paid":
                raise Error(409, "Cancellation after payment requires the future refund process.", "refund_required")
            order["reason"] = self.text(data.get("reason"))
            order["state"] = "cancelled"
        elif action == "activate":
            agreement = self.entity("agreements", order["agreementId"])
            invoice = storage.get(self.db, "invoices", order.get("invoiceId", ""))
            if agreement["state"] != "signed" or not invoice or invoice["state"] != "paid" or not order.get("workReady") or not order.get("appointmentId"):
                raise Error(409, "Accepted terms, signature, prepayment, agreed interval and ready work are required.", "activation_prerequisites")
            outcome = data.get("outcome", "confirmed")
            if outcome not in ("confirmed", "network_failed", "ipv4_failed", "pool_exhausted"):
                raise Error(400, "Unknown activation outcome.")
            current = storage.get(self.db, "inventory", order.get("inventoryId", "")) or storage.new("inventory", orderId=identifier)
            inventory.activate(self.db, order, current, outcome)
            storage.save(self.db, "inventory", current)
            order["inventoryId"] = current["id"]
            order["state"] = "completed" if current["state"] == "active" else "partial" if current["state"] == "partial" else "blocked"
            order["reason"] = current["reason"]
            if order["state"] == "completed":
                order["completedAt"] = storage.now()
        else:
            raise Error(404, "Route not found.")
        storage.save(self.db, "orders", order)
        self.event(app["id"], action, order["state"], data.get("reason", data.get("outcome", "confirmed")),
                   orderId=identifier, appointmentId=order.get("appointmentId"))
        return 200, self.snapshot(app)
