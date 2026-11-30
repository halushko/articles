"""Order execution reserves resources only when activation is attempted."""
import storage


def activate(db, order, current, outcome):
    internet = current.setdefault("internet", {"state": "pending"})
    if internet["state"] != "active":
        internet["state"] = "failed" if outcome == "network_failed" else "active"
        if internet["state"] == "active":
            internet["activatedAt"] = storage.now()
    if order["ipv4"]:
        option = current.setdefault("ipv4", {"state": "pending", "address": None})
        if internet["state"] == "active" and option["state"] != "active":
            resource = db.execute("SELECT address FROM v0_ipv4 WHERE order_id=?", (order["id"],)).fetchone()
            if not resource and outcome != "pool_exhausted":
                resource = db.execute("SELECT address FROM v0_ipv4 WHERE order_id IS NULL ORDER BY address LIMIT 1").fetchone()
                if resource:
                    db.execute("UPDATE v0_ipv4 SET order_id=? WHERE address=? AND order_id IS NULL",
                               (order["id"], resource[0]))
            option["address"] = resource[0] if resource else None
            option["state"] = "active" if resource and outcome not in ("ipv4_failed", "pool_exhausted") else "failed"
            option["reason"] = "confirmed" if option["state"] == "active" else "ipv4_activation_failed" if resource else "ipv4_pool_exhausted"
            if option["state"] == "active":
                option["activatedAt"] = storage.now()
    complete = internet["state"] == "active" and (not order["ipv4"] or current.get("ipv4", {}).get("state") == "active")
    current["state"] = "active" if complete else "partial" if internet["state"] == "active" else "failed"
    current["reason"] = "confirmed" if complete else current.get("ipv4", {}).get("reason", "network_activation_failed") if internet["state"] == "active" else "network_activation_failed"
    return current
