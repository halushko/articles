"""Seed, restart externally, then verify. Uses an isolated target selected by BASE_URL."""
import json
import sys
from pathlib import Path
from uuid import uuid4

from v0_test import V0Test

probe = V0Test()
filename = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/tmp/linea-persistence.json")
if sys.argv[1] == "seed":
    current = probe.paid(100, True)
    key = uuid4().hex
    path = "/orders/" + current["order"]["id"] + "/activate"
    partial = probe.call(path, {"outcome":"ipv4_failed"}, key=key)
    filename.write_text(json.dumps({"path":path, "key":key, "snapshot":partial}))
    print("Seeded partial connection and persisted replay key.")
elif sys.argv[1] == "verify":
    saved = json.loads(filename.read_text())
    partial = saved["snapshot"]
    identifier = partial["order"]["id"]
    current = probe.call("/orders/" + identifier)
    assert current == partial, "State or evidence changed across restart."
    replay = probe.call(saved["path"], {"outcome":"ipv4_failed"}, key=saved["key"])
    assert replay == partial, "Replay response did not survive restart."
    completed = probe.call(saved["path"], {"outcome":"confirmed"})
    assert completed["order"]["state"] == "completed"
    assert completed["inventory"]["internet"]["activatedAt"] == partial["inventory"]["internet"]["activatedAt"]
    assert completed["invoice"]["creditedMinor"] == 33000
    assert len([a for a in completed["attempts"] if a["kind"] == "paymentAttempt"]) == 1
    print("PASS restart: state, events, invoice, IPv4 reservation, replay response and partial retry.")
else:
    raise SystemExit("Use seed or verify.")
