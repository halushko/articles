from uuid import uuid4


def issue(address):
    return {
        "id": uuid4().hex,
        "status": "pending",
        "title": "Home internet agreement",
        "service": "Home internet · 100 Mbps",
        "address": address,
    }
