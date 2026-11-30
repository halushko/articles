"""Имитация результата подписания договора."""


def resolve(contract, decision):
    status = {"approve": "signed", "reject": "refused"}[decision]
    return {**contract, "status": status}
