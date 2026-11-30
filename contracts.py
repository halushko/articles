"""Договор на подключение домашнего интернета."""
from uuid import uuid4


def issue(address):
    return {
        "id": uuid4().hex,
        "status": "pending",
        "title": "Договор на домашний интернет",
        "service": "Домашний интернет · 100 Мбит/с",
        "address": address,
    }
