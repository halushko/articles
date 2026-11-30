#!/usr/bin/env python3
"""Recheck a saved run without inference or changing any artifact."""
import argparse
import json
from pathlib import Path

from reader import build_request, sha256, validate_claims, verify_protocol, verify_sources

ROOT = Path(__file__).resolve().parent


def verify_run(run):
    verify_protocol(ROOT)
    sources = {item["path"]:item for item in verify_sources(ROOT)["documents"]}
    settings = json.loads((ROOT / "protocol/settings.json").read_bytes())
    instruction = (ROOT / "protocol/instruction.txt").read_bytes().decode("utf-8")
    schema = json.loads((ROOT / "protocol/claims.schema.json").read_bytes())
    summary = json.loads((run / "summary.json").read_bytes())
    diagnostics = list(summary["preflight_errors"])
    results = []
    for result in summary["results"]:
        directory = run / result["directory"]
        raw_source = (directory / "source.md").read_bytes()
        meta = json.loads((directory / "metadata.json").read_bytes())
        request_body = (directory / "request.body").read_bytes()
        response_body = (directory / "response.body").read_bytes()
        checks = {
            "source_sha256":sha256(raw_source) == sources[result["document"]]["sha256"],
            "request_sha256":sha256(request_body) == meta["request_sha256"],
            "response_sha256":sha256(response_body) == meta["response_sha256"],
            "request_matches_frozen_protocol":json.loads(request_body) == build_request(raw_source,instruction,schema,settings),
            "request_copy":json.loads(request_body) == json.loads((directory / "request.json").read_bytes()),
        }
        for key, passed in checks.items():
            if not passed:
                diagnostics.append(result["document"] + ": " + key + " mismatch")
        if (directory / "claims.json").exists():
            payload = json.loads((directory / "claims.json").read_bytes())
            envelope = json.loads(response_body)
            if json.loads(envelope["message"]["content"]) != payload:
                diagnostics.append(result["document"] + ": parsed claims differ from raw model content")
            validation = validate_claims(payload,raw_source,schema)
            saved = json.loads((directory / "validation.json").read_bytes())
            if saved["links"] != validation["links"]:
                diagnostics.append(result["document"] + ": source positions differ")
            results.append({"document":result["document"],"checks":checks,
                            "claim_count":validation["claim_count"],"quote_supported_count":validation["quote_supported_count"],
                            "validation_errors":validation["errors"]})
        else:
            results.append({"document":result["document"],"checks":checks,"note":"No parsed claims; inspect preserved errors."})
    return {"artifact_integrity_errors":diagnostics,"results":results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    args = parser.parse_args()
    result = verify_run(args.run)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 1 if result["artifact_integrity_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
