#!/usr/bin/env python3
"""Append-only experiment runner. Each document causes exactly one inference request."""
import argparse
import json
import platform
import subprocess
import time
import traceback
from importlib.metadata import version
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from reader import (build_request, new_run_directory, save_json, sha256, utc_now,
                    validate_claims, verify_protocol, verify_sources)
from review import render_review

ROOT = Path(__file__).resolve().parent


def metadata_request(base, path, body=None):
    request = Request(base + path, data=None if body is None else json.dumps(body).encode(),
                      headers={"Content-Type":"application/json"})
    with urlopen(request, timeout=30) as response:
        raw = response.read()
        return json.loads(raw)


def runtime_snapshot(base, settings):
    snapshot = {
        "captured_at": utc_now(),
        "ollama": metadata_request(base, "/api/version"),
        "tags": metadata_request(base, "/api/tags"),
        "show": metadata_request(base, "/api/show", {"model":settings["model"]}),
        "python": platform.python_version(),
        "jsonschema": version("jsonschema"),
        "platform": platform.platform(),
    }
    model = next((model for model in snapshot["tags"]["models"] if model["name"] == settings["model"]), None)
    if model is None or model["digest"] != settings["expected_digest"]:
        raise ValueError("The installed model name/digest differs from the frozen protocol.")
    if snapshot["ollama"]["version"] != settings["expected_ollama_version"]:
        raise ValueError("The Ollama version differs from the frozen protocol.")
    return snapshot


def extract_document(run, source, root, settings, instruction, schema, base):
    slug = Path(source["path"]).stem
    directory = run / slug
    directory.mkdir(exist_ok=False)
    raw_document = (root / "sources" / source["path"]).read_bytes()
    (directory / "source.md").write_bytes(raw_document)
    payload = build_request(raw_document, instruction, schema, settings)
    request_body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    (directory / "request.body").write_bytes(request_body)
    save_json(directory / "request.json", payload)
    start = time.monotonic()
    metadata = {
        "started_at": utc_now(), "source": source, "model":settings["model"],
        "model_digest":settings["expected_digest"], "ollama_version":settings["expected_ollama_version"],
        "endpoint":base + settings["endpoint"], "request_sha256":sha256(request_body),
        "generation_parameters":{key:settings[key] for key in ("options","think","stream","keep_alive")},
        "inference_request_count":1,
    }
    response_body = bytearray()
    errors = []
    validation = {"errors": [], "links": [], "claim_count":0, "quote_supported_count":0,
                  "semantics_reviewed":False}
    envelope = None
    response = None
    print(json.dumps({"document":source["path"],"state":"started","at":metadata["started_at"]}), flush=True)
    try:
        request = Request(metadata["endpoint"], data=request_body,
                          headers={"Content-Type":"application/json"}, method="POST")
        try:
            response = urlopen(request, timeout=settings["timeout_seconds"])
        except HTTPError as error:
            response = error
        metadata["http_status"] = response.status
        metadata["response_headers"] = dict(response.headers)
        with (directory / "response.body").open("xb") as raw_output:
            while True:
                chunk = response.read(65536)
                if not chunk:
                    break
                raw_output.write(chunk)
                raw_output.flush()
                response_body.extend(chunk)
        if metadata["http_status"] != 200:
            errors.append({"kind":"http","message":"HTTP " + str(metadata["http_status"])})
        try:
            envelope = json.loads(bytes(response_body))
            save_json(directory / "response.json", envelope)
        except (ValueError, UnicodeError) as error:
            errors.append({"kind":"envelope_json","message":str(error)})
        if not isinstance(envelope, dict):
            errors.append({"kind":"envelope_format","message":"Expected an Ollama response object."})
        if isinstance(envelope, dict):
            if envelope.get("model") != settings["model"]:
                errors.append({"kind":"response_model","message":"Response model differs from the requested model."})
            metadata["ollama_metrics"] = {key:envelope.get(key) for key in (
                "created_at","done","done_reason","total_duration","load_duration",
                "prompt_eval_count","prompt_eval_duration","eval_count","eval_duration")}
            if not envelope.get("done"):
                errors.append({"kind":"incomplete","message":"Ollama did not report done=true."})
            if envelope.get("done_reason") != "stop":
                errors.append({"kind":"termination","message":str(envelope.get("done_reason"))})
            message = envelope.get("message", {})
            content = message.get("content") if isinstance(message, dict) else None
            if not isinstance(content, str):
                errors.append({"kind":"missing_content","message":"No string message.content."})
            else:
                (directory / "content.txt").write_bytes(content.encode("utf-8"))
                try:
                    claims = json.loads(content)
                    save_json(directory / "claims.json", claims)
                    validation = validate_claims(claims, raw_document, schema)
                except (ValueError, UnicodeError) as error:
                    errors.append({"kind":"content_json","message":str(error)})
    except Exception as error:
        partial = getattr(error, "partial", b"")
        if isinstance(partial, bytes) and partial:
            with (directory / "response.body").open("ab") as raw_output:
                raw_output.write(partial)
            response_body.extend(partial)
        errors.append({"kind":"transport_or_capture","message":repr(error)})
        (directory / "exception.txt").write_text(traceback.format_exc(), encoding="utf-8")
        if not (directory / "response.body").exists():
            (directory / "response.body").write_bytes(b"")
    finally:
        if response is not None:
            response.close()
        metadata["ended_at"] = utc_now()
        metadata["wall_seconds"] = round(time.monotonic() - start, 6)
        metadata["response_byte_length"] = len(response_body)
        metadata["response_sha256"] = sha256(bytes(response_body))
    validation["errors"] = errors + validation["errors"]
    validation["passed"] = not validation["errors"]
    save_json(directory / "validation.json", validation)
    save_json(directory / "metadata.json", metadata)
    result = {"document":source["path"],"directory":slug,
              "claim_count":validation["claim_count"],
              "quote_supported_count":validation["quote_supported_count"],
              "error_count":len(validation["errors"]), "passed":validation["passed"],
              "wall_seconds":metadata["wall_seconds"]}
    print(json.dumps({**result,"state":"finished"}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:11434")
    parser.add_argument("--document", choices=[
        "corpus/starting-service.md","corpus/network-handover.md","corpus/connection-catch-up.md"])
    args = parser.parse_args()
    run = new_run_directory(ROOT / "runs")
    summary = {"run_id":run.name, "started_at":utc_now(), "results":[], "preflight_errors":[]}
    try:
        lock = verify_protocol(ROOT)
        manifest = verify_sources(ROOT)
        settings = json.loads((ROOT / "protocol/settings.json").read_bytes())
        instruction = (ROOT / "protocol/instruction.txt").read_bytes().decode("utf-8")
        schema = json.loads((ROOT / "protocol/claims.schema.json").read_bytes())
        snapshot = runtime_snapshot(args.base_url.rstrip("/"), settings)
        snapshot["protocol_lock"] = lock
        snapshot["research_commit"] = subprocess.check_output(
            ["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
        snapshot["runner_sha256"] = sha256(Path(__file__).read_bytes())
        save_json(run / "runtime-before.json", snapshot)
        for source in manifest["documents"]:
            if args.document and args.document != source["path"]:
                continue
            summary["results"].append(extract_document(
                run, source, ROOT, settings, instruction, schema, args.base_url.rstrip("/")))
        try:
            save_json(run / "runtime-after.json", {
                "captured_at":utc_now(), "ps":metadata_request(args.base_url.rstrip("/"), "/api/ps")})
        except Exception as error:
            save_json(run / "runtime-after-error.json", {"error":repr(error)})
    except Exception as error:
        summary["preflight_errors"].append(repr(error))
        (run / "exception.txt").write_text(traceback.format_exc(), encoding="utf-8")
    summary["ended_at"] = utc_now()
    summary["passed"] = not summary["preflight_errors"] and bool(summary["results"]) and all(
        result["passed"] for result in summary["results"])
    save_json(run / "summary.json", summary)
    render_review(run)
    print(json.dumps({"run":str(run),"passed":summary["passed"],"review":str(run/"review.html")}),flush=True)
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
