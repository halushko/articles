"""Commercial combination and network feasibility. Never allocates IPv4."""
from datetime import datetime, timedelta, timezone
import catalog


def evaluate(application, simulation):
    network = simulation.get("network", "gigabit")
    pool = simulation.get("ipv4", "available")
    visit = simulation.get("visit", True)
    days = simulation.get("estimateDays", 3)
    if network not in ("gigabit", "hundred", "none", "clarify", "unavailable"):
        raise ValueError("Unknown network simulation.")
    if pool not in ("available", "exhausted") or not isinstance(visit, bool):
        raise ValueError("Invalid IPv4 pool or visit configuration.")
    if type(days) is not int or not 1 <= days <= 60:
        raise ValueError("Estimate must be 1–60 days.")
    config = {"network": network, "ipv4": pool, "visit": visit, "estimateDays": days}
    state = {"none": "unqualified", "clarify": "needs_clarification", "unavailable": "error"}.get(network, "qualified")
    maximum = 1000 if network == "gigabit" else 100 if network == "hundred" else None
    proposal = None
    if maximum:
        speed = min(application["requested"]["speed"], maximum)
        ipv4 = application["requested"]["ipv4"] and pool == "available"
        proposal = catalog.quote("internet-" + str(speed), ipv4)
        if speed != application["requested"]["speed"] or ipv4 != application["requested"]["ipv4"]:
            state = "alternative"
    return {
        "state": state, "commercial": {"state": "eligible", "reason": "valid_catalog_combination"},
        "technical": {"address": "needs_clarification" if network == "clarify" else "found",
                      "maxSpeed": maximum, "ipv4": pool if application["requested"]["ipv4"] else "not_requested",
                      "visitRequired": visit,
                      "estimatedDate": (datetime.now(timezone.utc) + timedelta(days=days)).date().isoformat() if maximum else None},
        "reason": {"none": "no_coverage", "clarify": "address_clarification",
                   "unavailable": "qualification_provider_unavailable"}.get(network, state),
        "proposal": proposal, "simulation": config,
    }
