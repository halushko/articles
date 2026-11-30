import json
import os
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import billing
import contracts
import signing
import storage
import v0

DATABASE = Path(os.environ.get("DATABASE", "scopus.sqlite"))
STATIC = Path(__file__).parent / "static"
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/time.js": ("time.js", "text/javascript; charset=utf-8"),
    "/i18n.js": ("i18n.js", "text/javascript; charset=utf-8"),
    "/inter.ttf": ("inter.ttf", "font/ttf"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}
TRANSITIONS = {
    "signature": ("awaiting_signature", "awaiting_payment", "signature_refused"),
    "payment": ("awaiting_payment", "ready_to_activate", "payment_declined"),
    "activate": ("ready_to_activate", "active", None),
}


class APIError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def lookup(db, identifier):
    row = db.execute("SELECT data FROM applications WHERE id = ?", (identifier,)).fetchone()
    if row is None:
        raise APIError(404, "Application not found.")
    return json.loads(row[0])


def event(db, identifier, action, state, reason):
    db.execute("INSERT INTO events(application_id, action, state, reason) VALUES (?, ?, ?, ?)",
               (identifier, action, state, reason))


def create(db, data):
    fields = {key: data.get(key) for key in ("name", "address")}
    for value in fields.values():
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= 200:
            raise APIError(400, "Name and address must contain 1–200 characters.")
    name, address = (value.strip() for value in fields.values())
    record = {
        "id": uuid4().hex, "name": name, "address": address,
        "status": "awaiting_signature", "contract": contracts.issue(address), "payment": None,
    }
    db.execute("INSERT INTO applications (id, data) VALUES (?, ?)", (record["id"], json.dumps(record)))
    event(db, record["id"], "application_created", record["status"], "subscriber_request")
    return record


def transition(db, identifier, action, data):
    decision = data.get("decision") if action != "activate" else "approve"
    if decision not in ("approve", "reject"):
        raise APIError(400, "Decision must be approve or reject.")
    reason = data.get("reason", "bank_declined" if action == "payment" and decision == "reject" else
                      "subscriber_refused" if decision == "reject" else "confirmed")
    allowed = ("bank_declined", "provider_unavailable", "subscriber_refused", "confirmed")
    if reason not in allowed:
        raise APIError(400, "Unknown simulation reason.")
    db.execute("BEGIN IMMEDIATE")
    record = lookup(db, identifier)
    current, approved, rejected = TRANSITIONS[action]
    if record["status"] != current:
        raise APIError(409, "Operation unavailable in the current state.")
    if action == "signature":
        record["contract"] = signing.resolve(record["contract"], decision)
        if decision == "approve":
            record["payment"] = billing.issue()
    if action == "payment":
        record["payment"] = billing.resolve(record["payment"], decision)
    record["reason"] = reason
    record["status"] = approved if decision == "approve" else rejected
    db.execute("UPDATE applications SET data = ? WHERE id = ?", (json.dumps(record), identifier))
    event(db, identifier, action, record["status"], reason)
    return record


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, content_type, body):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 1 <= size <= 16384:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError
        except ValueError:
            raise APIError(400, "Expected a JSON object up to 16 KB.") from None
        return data

    def route(self, db, path):
        if path == "/api/documentation" and self.command == "GET":
            root = Path(os.environ.get("DOCUMENTATION_DIR", str(Path(__file__).parent / "documentation")))
            index = json.loads((root / "documentation.json").read_text(encoding="utf-8"))
            documents = []
            for entry in index["documents"]:
                source = (root / entry["path"]).resolve()
                if not source.is_relative_to((root / "corpus").resolve()):
                    raise APIError(500, "Invalid documentation source.")
                documents.append({**entry, "content": source.read_text(encoding="utf-8")})
            return 200, {"title": index["title"], "documents": documents}
        if path == "/api/openapi-v0.json" and self.command == "GET":
            return 200, json.loads(Path(os.environ.get("OPENAPI_FILE", str(Path(__file__).parent / "openapi-v0.json"))).read_text())
        if path in ("/api/version", "/api/v0/version") and self.command == "GET":
            version_path = Path(os.environ.get("VERSION_FILE", str(Path(__file__).parent / "version.json")))
            return 200, json.loads(version_path.read_text())
        if path.startswith("/api/v0/"):
            try:
                return v0.Service(db, self.headers).execute(
                    self.command, path.removeprefix("/api/v0"),
                    self.read_json() if self.command == "POST" else None)
            except v0.Error as error:
                return_error = APIError(error.status, str(error))
                return_error.payload = error.payload
                raise return_error from None
        if path == "/api/health" and self.command == "GET":
            db.execute("SELECT 1 FROM applications LIMIT 1").fetchone()
            return 200, {"status": "ok"}
        if path == "/api/events" and self.command == "GET":
            rows = db.execute("SELECT id, created_at, application_id, action, state, reason FROM events ORDER BY id DESC")
            return 200, [dict(zip(("id", "created_at", "application_id", "action", "state", "reason"), row)) for row in rows]
        if path == "/api/reset" and self.command == "POST":
            if self.read_json().get("confirm") != "RESET":
                raise APIError(400, "Explicit RESET confirmation required.")
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM applications")
            db.execute("DELETE FROM events")
            event(db, None, "reset", "empty", "researcher_reset")
            return 200, {"status": "reset"}
        parts = path.split("/")
        if parts[:3] != ["", "api", "applications"]:
            raise APIError(404, "Route not found.")
        if len(parts) == 3:
            if self.command == "POST":
                return 201, create(db, self.read_json())
            rows = db.execute("SELECT data FROM applications ORDER BY rowid DESC")
            return 200, [json.loads(row[0]) for row in rows]
        if len(parts) == 4 and self.command == "GET":
            return 200, lookup(db, parts[3])
        if len(parts) == 5 and self.command == "POST" and parts[4] in TRANSITIONS:
            return 200, transition(db, parts[3], parts[4], self.read_json())
        raise APIError(404, "Route not found.")

    def dispatch(self):
        path = urlsplit(self.path).path
        if self.command == "GET" and path in ASSETS:
            name, content_type = ASSETS[path]
            self.reply(200, content_type, (STATIC / name).read_bytes())
            return
        try:
            with closing(sqlite3.connect(DATABASE)) as db, db:
                code, payload = self.route(db, path)
        except APIError as error:
            code, payload = error.code, getattr(error, "payload", {"error": str(error)})
        self.reply(code, "application/json; charset=utf-8", json.dumps(payload, ensure_ascii=False).encode())

    do_GET = dispatch
    do_POST = dispatch


if __name__ == "__main__":
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DATABASE)) as db, db:
        storage.initialize(db)
        db.execute("CREATE TABLE IF NOT EXISTS applications (id TEXT NOT NULL UNIQUE, data TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, created_at TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')), application_id TEXT, action TEXT, state TEXT, reason TEXT)")
    ThreadingHTTPServer((os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8080"))), Handler).serve_forever()

