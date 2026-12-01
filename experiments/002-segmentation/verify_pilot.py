#!/usr/bin/env python3
"""Offline verification of a saved six-request pilot. No model calls or writes."""
import argparse
import json
from pathlib import Path

import pilot

ROOT = Path(__file__).resolve().parent


def verify(run):
    pilot.check()
    summary = json.loads((run/"summary.json").read_bytes())
    manifest = json.loads((ROOT/"prepared/request-manifest.json").read_bytes())
    lookup = {item["mode"]+"-"+item["target_id"]:item for item in manifest}
    schema = json.loads((ROOT/"protocol/claims.schema.json").read_bytes())
    source = (run/"source.md").read_bytes()
    errors = []
    if source != (ROOT/"source/starting-service.md").read_bytes():
        errors.append("Source bytes differ.")
    if len(summary["results"]) != 6:
        errors.append("Expected six attempted requests.")
    actual = [row["request_id"].replace("-","/",1) for row in summary["results"]]
    if actual != pilot.SELECTION:
        errors.append("Request selection/order differs.")
    for row in summary["results"]:
        directory = run/row["directory"]
        item = lookup[row["request_id"]]
        request = (directory/"request.body").read_bytes()
        response = (directory/"response.body").read_bytes()
        metadata = json.loads((directory/"metadata.json").read_bytes())
        if request != (ROOT/"prepared"/item["path"]).read_bytes():
            errors.append(row["request_id"]+": request bytes differ.")
        if pilot.sha256(request) != metadata["request_sha256"] or pilot.sha256(response) != metadata["response_sha256"]:
            errors.append(row["request_id"]+": raw payload hash differs.")
        if (directory/"claims.json").exists():
            envelope = json.loads(response)
            payload = json.loads(envelope["message"]["content"])
            if payload != json.loads((directory/"claims.json").read_bytes()):
                errors.append(row["request_id"]+": parsed claims differ.")
            validation = pilot.validate_target(payload,source,schema,item["target_span"])
            for index,link in enumerate(validation["links"],1):
                link["claim_id"]=row["request_id"]+"-C"+str(index).zfill(3)
            saved = json.loads((directory/"validation.json").read_bytes())
            if validation["links"] != saved["links"] or validation["errors"] != saved["errors"]:
                errors.append(row["request_id"]+": recomputed evidence differs.")
            if row["input_tokens"] != envelope["prompt_eval_count"] or row["output_tokens"] != envelope["eval_count"]:
                errors.append(row["request_id"]+": token metrics differ.")
    if summary["groups"] != pilot.aggregate(summary["results"]):
        errors.append("Group totals differ.")
    print(json.dumps({"artifact_integrity_errors":errors,"requests":len(summary["results"]),
                      "semantics_evaluated":False},indent=2))
    return 1 if errors else 0


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    raise SystemExit(verify(parser.parse_args().run))
