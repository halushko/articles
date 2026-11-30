"""Выставление и имитация оплаты счёта."""
from uuid import uuid4


def issue():
    return {"id": uuid4().hex, "amount_minor": 30000, "currency": "UAH", "status": "pending"}


def resolve(payment, decision):
    status = {"approve": "paid", "reject": "declined"}[decision]
    return {**payment, "status": status}
