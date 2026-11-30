from uuid import uuid4


def issue(address):
    return {
        "id": uuid4().hex,
        "status": "pending",
        "title": "Home internet agreement",
        "service": "Home internet · 100 Mbps",
        "address": address,
    }


def issue_v0(order):
    """Snapshot the accepted offer without changing legacy agreement behavior."""
    from uuid import uuid4
    return {"id": uuid4().hex, "orderId": order["id"], "state": "pending",
            "offer": {key: order[key] for key in ("offeringId", "ipv4", "monthlyMinor", "currency", "catalogVersion")}}
