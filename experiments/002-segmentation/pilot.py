#!/usr/bin/env python3
"""Exactly six frozen requests for the approved technical pilot."""
import argparse
import json
import subprocess
import sys
import time
import traceback
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
BASELINE = ROOT.parent / "001-document-reader"
sys.path.insert(0, str(BASELINE))
from reader import new_run_directory, save_json, sha256, utc_now, validate_claims
from run import runtime_snapshot, metadata_request
from prepare import check
from pilot_view import render

SELECTION = ["paragraph/P004"] + ["sentence/P004-S" + str(i).zfill(2) for i in range(1,6)]


def validate_target(payload, source, schema, target):
    result = validate_claims(payload,source,schema)
    result["exact_source_count"] = result["quote_supported_count"]
    for link in result["links"]:
        link["target_matches"] = [match for match in link["matches"]
            if target["char_start"] <= match["start_char"] and match["end_char"] <= target["char_end"]]
        if link["matches"] and not link["target_matches"]:
            result["errors"].append({"kind":"quote_outside_target","claim_index":link["claim_index"],
                                     "message":"Quote is in the source but outside the extraction target."})
    result["exact_target_count"] = sum(bool(link["target_matches"]) for link in result["links"])
    result["schema_valid"] = not any(e["kind"]=="schema" for e in result["errors"])
    return result


def aggregate(rows):
    result = {}
    for mode in ("paragraph","sentence"):
        selected = [row for row in rows if row["mode"] == mode]
        result[mode] = {
            "requests":len(selected),
            "wall_seconds_sum":round(sum(row["wall_seconds"] for row in selected),6),
            "known_input_tokens_sum":sum(row["input_tokens"] for row in selected if row["input_tokens"] is not None),
            "known_output_tokens_sum":sum(row["output_tokens"] for row in selected if row["output_tokens"] is not None),
            "missing_token_metrics_requests":sum(row["input_tokens"] is None or row["output_tokens"] is None for row in selected),
            "json_valid_requests":sum(row["json_valid"] for row in selected),
            "schema_valid_requests":sum(row["schema_valid"] for row in selected),
            "fully_passed_requests":sum(row["passed"] for row in selected),
            "claims":sum(row["claim_count"] for row in selected),
            "exact_target_quotes":sum(row["exact_target_count"] for row in selected),
        }
        for key in ("load_duration","prompt_eval_duration","eval_duration","total_duration"):
            values = [row["ollama_metrics"].get(key) for row in selected if "ollama_metrics" in row]
            result[mode][key+"_known_seconds_sum"] = sum(v for v in values if isinstance(v,int))/1e9
    return result


def capture(run, item, settings, schema, source, base):
    request_id = item["mode"] + "-" + item["target_id"]
    directory = run / request_id
    directory.mkdir(exist_ok=False)
    raw_request = (ROOT / "prepared" / item["path"]).read_bytes()
    if sha256(raw_request) != item["request_sha256"]:
        raise ValueError("Prepared request hash mismatch.")
    (directory / "request.body").write_bytes(raw_request)
    span = item["target_span"]
    text = source.decode("utf-8")
    (directory / "target.txt").write_bytes(text[span["char_start"]:span["char_end"]].encode())
    if item["context_span"]:
        context = item["context_span"]
        (directory / "context.txt").write_bytes(text[context["char_start"]:context["char_end"]].encode())
    start = time.monotonic()
    metadata = {"request_id":request_id,"mode":item["mode"],"started_at":utc_now(),
        "request_sha256":sha256(raw_request),"selection":item,
        "model":settings["model"],"model_digest":settings["expected_digest"],
        "ollama_version":settings["expected_ollama_version"],"endpoint":base+"/api/chat",
        "generation_parameters":{key:settings[key] for key in ("options","think","stream","keep_alive")},
        "timeout_seconds":settings["timeout_seconds"],"inference_attempts":1}
    save_json(directory / "started.json",metadata)
    raw_response = bytearray()
    response = None
    payload = None
    metrics = {}
    errors = []
    result = {"links":[],"claim_count":0,"exact_source_count":0,"exact_target_count":0,"schema_valid":False}
    json_valid = False
    print(json.dumps({"request":request_id,"state":"started","at":metadata["started_at"]}),flush=True)
    (directory / "response.body").write_bytes(b"")
    try:
        request = Request(base+"/api/chat",data=raw_request,headers={"Content-Type":"application/json"},method="POST")
        try:
            response = urlopen(request,timeout=settings["timeout_seconds"])
        except HTTPError as error:
            response = error
        metadata["http_status"] = response.status
        metadata["response_headers"] = dict(response.headers)
        with (directory / "response.body").open("ab") as output:
            while True:
                chunk = response.read(65536)
                if not chunk:
                    break
                output.write(chunk)
                output.flush()
                raw_response.extend(chunk)
        if response.status != 200:
            errors.append({"kind":"http","message":str(response.status)})
        envelope = json.loads(bytes(raw_response))
        save_json(directory / "response.json",envelope)
        if not isinstance(envelope,dict):
            raise ValueError("Expected response object.")
        metrics = {key:envelope.get(key) for key in ("created_at","done","done_reason","load_duration",
            "prompt_eval_count","prompt_eval_duration","eval_count","eval_duration","total_duration")}
        if envelope.get("model") != settings["model"]:
            errors.append({"kind":"model","message":"Unexpected response model."})
        if envelope.get("done") is not True or envelope.get("done_reason") != "stop":
            errors.append({"kind":"termination","message":str(envelope.get("done_reason"))})
        content = envelope.get("message",{}).get("content")
        if not isinstance(content,str):
            raise ValueError("Missing response message.content.")
        (directory / "content.txt").write_bytes(content.encode())
        try:
            payload = json.loads(content)
            json_valid = True
            save_json(directory / "claims.json",payload)
            result = validate_target(payload,source,schema,span)
            errors.extend(result.pop("errors"))
        except json.JSONDecodeError as error:
            errors.append({"kind":"content_json","message":str(error)})
    except Exception as error:
        partial = getattr(error,"partial",b"")
        if isinstance(partial,bytes) and partial:
            with (directory / "response.body").open("ab") as output:
                output.write(partial)
            raw_response.extend(partial)
        errors.append({"kind":"transport_or_response","message":repr(error)})
        (directory / "exception.txt").write_text(traceback.format_exc(),encoding="utf-8")
    finally:
        if response is not None:
            response.close()
    for index, link in enumerate(result["links"],1):
        link["claim_id"] = request_id + "-C" + str(index).zfill(3)
    result.update(errors=errors,json_valid=json_valid,semantics_reviewed=False,passed=not errors)
    metadata.update(ended_at=utc_now(),wall_seconds=round(time.monotonic()-start,6),
                    response_sha256=sha256(bytes(raw_response)),ollama_metrics=metrics)
    save_json(directory / "validation.json",result)
    save_json(directory / "metadata.json",metadata)
    row = {
        "request_id":request_id,"directory":request_id,"mode":item["mode"],
        "wall_seconds":metadata["wall_seconds"],"input_tokens":metrics.get("prompt_eval_count"),
        "output_tokens":metrics.get("eval_count"),"json_valid":json_valid,
        "schema_valid":result["schema_valid"],"claim_count":result["claim_count"],
        "exact_source_count":result["exact_source_count"],"exact_target_count":result["exact_target_count"],
        "error_count":len(errors),"passed":result["passed"],"ollama_metrics":metrics,
    }
    print(json.dumps({**row,"state":"finished"}),flush=True)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url",default="http://127.0.0.1:11435")
    args = parser.parse_args()
    check()
    lock = json.loads((ROOT / "pilot-lock.json").read_bytes())
    for relative, expected in lock["files"].items():
        if sha256((ROOT/relative).read_bytes()) != expected:
            raise ValueError("Pilot harness lock mismatch: "+relative)
    manifest = json.loads((ROOT / "prepared/request-manifest.json").read_bytes())
    lookup = {item["mode"]+"/"+item["target_id"]:item for item in manifest}
    items = [lookup[key] for key in SELECTION]
    settings = json.loads((ROOT / "protocol/settings.json").read_bytes())
    schema = json.loads((ROOT / "protocol/claims.schema.json").read_bytes())
    source = (ROOT / "source/starting-service.md").read_bytes()
    run = new_run_directory(ROOT / "pilot-runs")
    summary = {"run_id":run.name,"started_at":utc_now(),"selection":SELECTION,"results":[],"preflight_errors":[]}
    try:
        snapshot = runtime_snapshot(args.base_url,settings)
        snapshot.update(research_commit=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip(),
                        pilot_lock=lock,source_sha256=sha256(source))
        save_json(run / "runtime-before.json",snapshot)
        (run / "source.md").write_bytes(source)
        for item in items:
            summary["results"].append(capture(run,item,settings,schema,source,args.base_url))
        try:
            save_json(run / "runtime-after.json",metadata_request(args.base_url,"/api/ps"))
        except Exception as error:
            save_json(run / "runtime-after-error.json",{"error":repr(error)})
    except Exception as error:
        summary["preflight_errors"].append(repr(error))
        (run / "exception.txt").write_text(traceback.format_exc(),encoding="utf-8")
    summary["ended_at"] = utc_now()
    summary["groups"] = aggregate(summary["results"])
    summary["passed"] = len(summary["results"])==6 and not summary["preflight_errors"] and all(row["passed"] for row in summary["results"])
    save_json(run / "summary.json",summary)
    render(run)
    print(json.dumps({"run":str(run),"passed":summary["passed"]}),flush=True)
    return 0 if summary["passed"] else 1


if __name__=="__main__":
    raise SystemExit(main())
