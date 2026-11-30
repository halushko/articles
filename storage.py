"""V0 tables coexist with the original demonstration tables."""
import json
from datetime import datetime, timezone
from uuid import uuid4

TABLES = {"applications", "qualifications", "orders", "agreements", "invoices",
          "attempts", "appointments", "inventory", "notes"}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def initialize(db):
    for name in TABLES:
        db.execute(f"CREATE TABLE IF NOT EXISTS v0_{name} (id TEXT PRIMARY KEY, data TEXT NOT NULL)")
    db.execute("""CREATE TABLE IF NOT EXISTS v0_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS v0_replays (
        scope TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, code INTEGER NOT NULL, data TEXT NOT NULL)""")
    db.execute("CREATE TABLE IF NOT EXISTS v0_ipv4 (address TEXT PRIMARY KEY, order_id TEXT UNIQUE)")
    for suffix in range(10, 30):
        db.execute("INSERT OR IGNORE INTO v0_ipv4(address) VALUES (?)", (f"192.0.2.{suffix}",))
    for table, reference in (("orders", "applicationId"), ("agreements", "orderId"),
                             ("invoices", "orderId"), ("inventory", "orderId")):
        db.execute(f"CREATE UNIQUE INDEX IF NOT EXISTS v0_unique_{table}_parent ON v0_{table}(json_extract(data, '$.{reference}'))")
    db.execute("CREATE TABLE IF NOT EXISTS v0_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    db.execute("INSERT OR IGNORE INTO v0_meta VALUES ('schema', '1')")


def get(db, kind, identifier):
    if kind not in TABLES:
        raise ValueError("Unknown entity")
    row = db.execute(f"SELECT data FROM v0_{kind} WHERE id=?", (identifier,)).fetchone()
    return json.loads(row[0]) if row else None


def all_records(db, kind):
    if kind not in TABLES:
        raise ValueError("Unknown entity")
    return [json.loads(row[0]) for row in db.execute(f"SELECT data FROM v0_{kind} ORDER BY rowid DESC")]


def save(db, kind, value):
    if kind not in TABLES:
        raise ValueError("Unknown entity")
    value["updatedAt"] = now()
    value["revision"] = value.get("revision", 0) + 1
    db.execute(f"""INSERT INTO v0_{kind}(id,data) VALUES (?,?)
        ON CONFLICT(id) DO UPDATE SET data=excluded.data""",
               (value["id"], json.dumps(value)))
    return value


def new(kind, **fields):
    return {"id": uuid4().hex, "kind": kind, "createdAt": now(), **fields}
