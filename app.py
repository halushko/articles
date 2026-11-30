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

DATABASE = Path(os.environ.get("DATABASE", "scopus.sqlite"))
STATIC = Path(__file__).parent / "static"
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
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
        raise APIError(404, "Заявка не найдена.")
    return json.loads(row[0])


def create(db, data):
    fields = {key: data.get(key) for key in ("name", "address")}
    for value in fields.values():
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= 200:
            raise APIError(400, "Укажите имя и адрес длиной от 1 до 200 символов.")
    name, address = (value.strip() for value in fields.values())
    record = {
        "id": uuid4().hex, "name": name, "address": address,
        "status": "awaiting_signature", "contract": contracts.issue(address), "payment": None,
    }
    db.execute("INSERT INTO applications (id, data) VALUES (?, ?)", (record["id"], json.dumps(record)))
    return record


def transition(db, identifier, action, data):
    decision = data.get("decision") if action != "activate" else "approve"
    if decision not in ("approve", "reject"):
        raise APIError(400, "Допустимые решения — approve и reject.")
    db.execute("BEGIN IMMEDIATE")
    record = lookup(db, identifier)
    current, approved, rejected = TRANSITIONS[action]
    if record["status"] != current:
        raise APIError(409, "Операция недоступна в текущем статусе заявки.")
    if action == "signature":
        record["contract"] = signing.resolve(record["contract"], decision)
        if decision == "approve":
            record["payment"] = billing.issue()
    if action == "payment":
        record["payment"] = billing.resolve(record["payment"], decision)
    record["status"] = approved if decision == "approve" else rejected
    db.execute("UPDATE applications SET data = ? WHERE id = ?", (json.dumps(record), identifier))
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
            raise APIError(400, "Ожидается объект JSON до 16 КБ.") from None
        return data

    def route(self, db, path):
        if path == "/api/health" and self.command == "GET":
            db.execute("SELECT 1 FROM applications LIMIT 1").fetchone()
            return 200, {"status": "ok"}
        parts = path.split("/")
        if parts[:3] != ["", "api", "applications"]:
            raise APIError(404, "Маршрут не найден.")
        if len(parts) == 3:
            if self.command == "POST":
                return 201, create(db, self.read_json())
            rows = db.execute("SELECT data FROM applications ORDER BY rowid DESC")
            return 200, [json.loads(row[0]) for row in rows]
        if len(parts) == 4 and self.command == "GET":
            return 200, lookup(db, parts[3])
        if len(parts) == 5 and self.command == "POST" and parts[4] in TRANSITIONS:
            return 200, transition(db, parts[3], parts[4], self.read_json())
        raise APIError(404, "Маршрут не найден.")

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
            code, payload = error.code, {"error": str(error)}
        self.reply(code, "application/json; charset=utf-8", json.dumps(payload, ensure_ascii=False).encode())

    do_GET = dispatch
    do_POST = dispatch


if __name__ == "__main__":
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DATABASE)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS applications (id TEXT NOT NULL UNIQUE, data TEXT NOT NULL)")
    ThreadingHTTPServer((os.environ.get("HOST", "127.0.0.1"), 8080), Handler).serve_forever()
