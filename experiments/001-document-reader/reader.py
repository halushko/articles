"""Single-document request construction, strict validation and source provenance."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from jsonschema import Draft202012Validator


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def save_json(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as output:
        json.dump(value, output, indent=2, ensure_ascii=False)
        output.write("\n")


def new_run_directory(root):
    name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    result = Path(root) / name
    result.mkdir(parents=True, exist_ok=False)
    return result


def verify_sources(root):
    root = Path(root)
    manifest = json.loads((root / "sources/manifest.json").read_bytes())
    for document in manifest["documents"]:
        raw = (root / "sources" / document["path"]).read_bytes()
        if len(raw) != document["byte_length"] or sha256(raw) != document["sha256"]:
            raise ValueError("Source byte mismatch: " + document["path"])
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if blob != document["git_blob"]:
            raise ValueError("Source Git blob mismatch: " + document["path"])
        raw.decode("utf-8")
    return manifest


def build_request(raw_document, instruction, schema, settings):
    system = instruction + "\n" + json.dumps(schema, ensure_ascii=False, sort_keys=True)
    return {
        "model": settings["model"],
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": raw_document.decode("utf-8")},
        ],
        "format": schema,
        "stream": settings["stream"],
        "think": settings["think"],
        "keep_alive": settings["keep_alive"],
        "options": settings["options"],
    }


def quote_matches(text, quote):
    """All exact occurrences. Character positions are Unicode code points, end-exclusive."""
    matches = []
    cursor = 0
    while True:
        start = text.find(quote, cursor)
        if start == -1:
            return matches
        end = start + len(quote)
        matches.append({
            "start_char": start, "end_char": end,
            "start_byte": len(text[:start].encode("utf-8")),
            "end_byte": len(text[:end].encode("utf-8")),
            "start_line": text.count("\n", 0, start) + 1,
            "end_line": text.count("\n", 0, end - 1) + 1,
        })
        cursor = start + 1


def validate_claims(payload, raw_document, schema):
    errors = []
    for error in sorted(Draft202012Validator(schema).iter_errors(payload),
                        key=lambda item: str(list(item.absolute_path))):
        errors.append({"kind": "schema", "path": list(error.absolute_path), "message": error.message})
    text = raw_document.decode("utf-8")
    claims = payload.get("claims", []) if isinstance(payload, dict) else []
    if not isinstance(claims, list):
        claims = []
    links = []
    for index, claim in enumerate(claims):
        quote = claim.get("quote") if isinstance(claim, dict) else None
        matches = quote_matches(text, quote) if isinstance(quote, str) and quote else []
        if not matches:
            errors.append({"kind": "quote_not_found", "claim_index": index, "quote": quote,
                           "message": "No nonempty exact contiguous occurrence in the associated source."})
        links.append({
            "claim_index": index,
            "claim_id": sha256(raw_document)[:12] + "-C" + str(index + 1).zfill(3),
            "source_sha256": sha256(raw_document),
            "match_status": "unique" if len(matches) == 1 else "multiple" if matches else "missing",
            "matches": matches,
        })
    return {"errors": errors, "links": links, "claim_count": len(claims),
            "quote_supported_count": sum(bool(link["matches"]) for link in links),
            "semantics_reviewed": False,
            "position_convention": "zero-based Unicode code points / UTF-8 bytes; end-exclusive; lines one-based"}


def verify_protocol(root):
    root = Path(root)
    lock = json.loads((root / "protocol/lock.json").read_bytes())
    for relative, expected in lock["files"].items():
        if sha256((root / relative).read_bytes()) != expected:
            raise ValueError("Frozen protocol mismatch: " + relative)
    Draft202012Validator.check_schema(json.loads((root / "protocol/claims.schema.json").read_bytes()))
    return lock
