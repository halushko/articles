"""Versioned teaching catalog. Money is stored in minor UAH units."""
BASE = [
    {"id": "internet-100", "speed": 100, "monthlyMinor": 25000},
    {"id": "internet-1000", "speed": 1000, "monthlyMinor": 40000},
]
OPTION = {"id": "static-ipv4", "monthlyMinor": 8000}


def catalog():
    return {"version": "linea-v0-1", "currency": "UAH", "connectionMinor": 0,
            "base": BASE, "options": [OPTION]}


def quote(offering_id, ipv4):
    base = next((item for item in BASE if item["id"] == offering_id), None)
    if base is None or not isinstance(ipv4, bool):
        raise ValueError("Choose one base plan and an optional IPv4 service.")
    return {"offeringId": offering_id, "speed": base["speed"], "ipv4": ipv4,
            "monthlyMinor": base["monthlyMinor"] + (OPTION["monthlyMinor"] if ipv4 else 0),
            "currency": "UAH", "connectionMinor": 0, "catalogVersion": "linea-v0-1"}
