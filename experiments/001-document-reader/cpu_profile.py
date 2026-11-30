#!/usr/bin/env python3
"""Run or verify the separately frozen CPU feasibility profile."""
import argparse
import json
import subprocess
import traceback
from pathlib import Path

from reader import (build_request, new_run_directory, save_json, sha256, utc_now,
                    validate_claims, verify_protocol, verify_sources)
from review import render_review
from run import extract_document, metadata_request, runtime_snapshot

ROOT = Path(__file__).resolve().parent


def protocol():
    # This also verifies that the first experiment's instruction, schema and code
    # have not been changed in response to its outputs.
    verify_protocol(ROOT)
    lock = json.loads((ROOT / "protocol/cpu-lock.json").read_bytes())
    for path, expected in lock["files"].items():
        if sha256((ROOT / path).read_bytes()) != expected:
            raise ValueError("CPU profile lock mismatch: " + path)
    settings = json.loads((ROOT / "protocol/cpu-settings.json").read_bytes())
    instruction = (ROOT / "protocol/instruction.txt").read_bytes().decode("utf-8")
    schema = json.loads((ROOT / "protocol/claims.schema.json").read_bytes())
    return lock, settings, instruction, schema


def verify(run):
    lock, settings, instruction, schema = protocol()
    sources = {source["path"]:source for source in verify_sources(ROOT)["documents"]}
    summary = json.loads((run / "summary.json").read_bytes())
    errors = list(summary["preflight_errors"])
    results = []
    for item in summary["results"]:
        directory = run / item["directory"]
        metadata = json.loads((directory / "metadata.json").read_bytes())
        source = (directory / "source.md").read_bytes()
        request = (directory / "request.body").read_bytes()
        response = (directory / "response.body").read_bytes()
        checks = {
            "source_bytes":sha256(source) == sources[item["document"]]["sha256"],
            "request_bytes":sha256(request) == metadata["request_sha256"],
            "response_bytes":sha256(response) == metadata["response_sha256"],
            "independent_frozen_request":json.loads(request) == build_request(source,instruction,schema,settings),
        }
        for key, value in checks.items():
            if not value:
                errors.append(item["document"] + ": " + key)
        validation = None
        if (directory / "claims.json").exists():
            payload = json.loads((directory / "claims.json").read_bytes())
            if payload != json.loads(json.loads(response)["message"]["content"]):
                errors.append(item["document"] + ": parsed claims differ from raw content")
            validation = validate_claims(payload,source,schema)
            if validation["links"] != json.loads((directory / "validation.json").read_bytes())["links"]:
                errors.append(item["document"] + ": source links differ")
        results.append({"document":item["document"],"checks":checks,"revalidation":validation})
    print(json.dumps({"artifact_integrity_errors":errors,"results":results},indent=2,ensure_ascii=False))
    return 1 if errors else 0


def execute(base):
    run = new_run_directory(ROOT / "runs")
    summary = {"run_id":run.name,"profile":"claims-v1-cpu-profile","started_at":utc_now(),
               "results":[],"preflight_errors":[]}
    try:
        lock, settings, instruction, schema = protocol()
        manifest = verify_sources(ROOT)
        snapshot = runtime_snapshot(base, settings)
        snapshot.update(protocol_lock=lock, research_commit=subprocess.check_output(
            ["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip(),
            runner_sha256=sha256(Path(__file__).read_bytes()))
        save_json(run / "runtime-before.json", snapshot)
        for source in manifest["documents"]:
            summary["results"].append(extract_document(run,source,ROOT,settings,instruction,schema,base))
        try:
            save_json(run / "runtime-after.json", {"captured_at":utc_now(),"ps":metadata_request(base,"/api/ps")})
        except Exception as error:
            save_json(run / "runtime-after-error.json", {"error":repr(error)})
    except Exception as error:
        summary["preflight_errors"].append(repr(error))
        (run / "exception.txt").write_text(traceback.format_exc(),encoding="utf-8")
    summary["ended_at"] = utc_now()
    summary["passed"] = not summary["preflight_errors"] and bool(summary["results"]) and all(
        result["passed"] for result in summary["results"])
    save_json(run / "summary.json", summary)
    render_review(run)
    print(json.dumps({"run":str(run),"passed":summary["passed"]}),flush=True)
    return 0 if summary["passed"] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url",default="http://127.0.0.1:11435")
    parser.add_argument("--verify",type=Path)
    args = parser.parse_args()
    return verify(args.verify) if args.verify else execute(args.base_url.rstrip("/"))


if __name__ == "__main__":
    raise SystemExit(main())
