from uuid import uuid4


def issue():
    return {"id": uuid4().hex, "amount_minor": 30000, "currency": "UAH", "status": "pending"}


def resolve(payment, decision):
    status = {"approve": "paid", "reject": "declined"}[decision]
    return {**payment, "status": status}


def issue_v0(order):
    from uuid import uuid4
    return {"id": uuid4().hex, "orderId": order["id"], "state": "unpaid",
            "amountMinor": order["monthlyMinor"], "currency": "UAH", "purpose": "first_month"}


def result_v0(outcome):
    return {"confirmed": "succeeded", "bank_declined": "declined", "provider_unavailable": "failed"}[outcome]
