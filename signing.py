

def resolve(contract, decision):
    status = {"approve": "signed", "reject": "refused"}[decision]
    return {**contract, "status": status}


def result_v0(outcome):
    return {"confirmed": ("signed", "succeeded"),
            "refused": ("refused", "refused"),
            "provider_unavailable": ("pending", "failed")}[outcome]
