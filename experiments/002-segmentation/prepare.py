#!/usr/bin/env python3
"""Offline Experiment 002 preparation. This module contains no model/API client."""
import argparse
import hashlib
import json
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "vendor"))
from fragment_segmenter import Segmenter
from fragment_segmenter.normalizer import normalize_document_text
from fragment_segmenter.partitioners.markdown_rule import MarkdownRulePartitioner
from fragment_segmenter.sentence_splitter import split_sentences

MARKERS = ("<<<TARGET>>>", "<<<END_TARGET>>>", "<<<CONTEXT>>>", "<<<END_CONTEXT>>>")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def span(text, start, end):
    return {
        "char_start": start, "char_end": end,
        "byte_start": len(text[:start].encode("utf-8")),
        "byte_end": len(text[:end].encode("utf-8")),
        "line_start": text.count("\n", 0, start) + 1,
        "line_end": text.count("\n", 0, max(start, end - 1)) + 1,
    }


def align_span(text, fragment, start, end):
    location = text.find(fragment, start, end)
    if not fragment or location < 0:
        raise ValueError("Cannot align an unchanged upstream segment within its parent.")
    return span(text, location, location + len(fragment))


def verify_inputs():
    previous = ROOT.parent / "001-document-reader"
    source = (ROOT / "source/starting-service.md").read_bytes()
    original = (previous / "sources/corpus/starting-service.md").read_bytes()
    if source != original:
        raise ValueError("Experiment 001 source bytes differ.")
    previous_manifest = json.loads((previous / "sources/manifest.json").read_bytes())
    origin = next(item for item in previous_manifest["documents"] if item["path"] == "corpus/starting-service.md")
    if digest(source) != origin["sha256"]:
        raise ValueError("Source digest differs from the pinned corpus.")
    for old, new in [("cpu-settings.json","settings.json"), ("claims.schema.json","claims.schema.json"),
                     ("instruction.txt","experiment-001-instruction.txt")]:
        if (previous / "protocol" / old).read_bytes() != (ROOT / "protocol" / new).read_bytes():
            raise ValueError("Inherited protocol bytes differ: " + old)
    manifest = json.loads((ROOT / "vendor/manifest.json").read_bytes())
    for item in manifest["files"]:
        raw = (ROOT / item["vendored_path"]).read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if digest(raw) != item["sha256"] or blob != item["git_blob"]:
            raise ValueError("Vendored upstream code differs: " + item["vendored_path"])
    return source, origin, manifest


def build_request(mode, target, parent, schema, settings):
    inherited = (ROOT / "protocol/experiment-001-instruction.txt").read_bytes().decode()
    ending = "The user message contains the complete original document, with no other documents.\nThe JSON schema follows.\n"
    if not inherited.endswith(ending):
        raise ValueError("Unexpected Experiment 001 wrapper.")
    base = inherited.removesuffix(ending)
    common = (ROOT / "protocol/target-common-v2.txt").read_bytes().decode()
    mode_file = "paragraph-v1.txt" if mode == "paragraph" else "sentence-context-v1.txt"
    mode_instruction = (ROOT / "protocol" / mode_file).read_bytes().decode()
    system = common + "\n" + base + "\n" + mode_instruction + "\nThe JSON schema follows.\n" + json.dumps(schema, ensure_ascii=False, sort_keys=True)
    content = "MODE: " + mode + "\nTARGET_ID: " + target["id"] + "\n<<<TARGET>>>\n" + target["text"] + "\n<<<END_TARGET>>>"
    if mode == "sentence":
        content += "\n\nCONTEXT_PARAGRAPH_ID: " + parent["id"] + "\n<<<CONTEXT>>>\n" + parent["text"] + "\n<<<END_CONTEXT>>>"
    return {
        "model": settings["model"],
        "messages": [{"role":"system","content":system},{"role":"user","content":content}],
        "format": schema, "stream": settings["stream"], "think": settings["think"],
        "keep_alive": settings["keep_alive"], "options": settings["options"],
    }


def prepare(write=True):
    raw, origin, upstream = verify_inputs()
    text = raw.decode("utf-8")
    if normalize_document_text(text) != text:
        raise ValueError("Upstream normalization changes this source; an explicit mapping is required.")
    if any(marker in text for marker in MARKERS):
        raise ValueError("A protocol delimiter occurs in the source.")
    blocks = MarkdownRulePartitioner().partition("starting-service", text)
    fragments = Segmenter("markdown").segment("starting-service", text)
    schema = json.loads((ROOT / "protocol/claims.schema.json").read_bytes())
    settings = json.loads((ROOT / "protocol/settings.json").read_bytes())
    headings, paragraphs, sentences, segments = [], [], [], []
    for block in blocks:
        start, end = block.source_position.char_start, block.source_position.char_end
        if block.block_type == "heading":
            original = text[start:end].strip()
            heading = {"id":"H" + str(len(headings)+1).zfill(3),"kind":"heading",
                       "text":original,"parsed_title":block.text,"span":align_span(text,original,start,end),
                       "upstream_block_id":block.id}
            headings.append(heading)
            segments.append(heading)
            continue
        if block.block_type != "paragraph":
            raise ValueError("Unexpected block type for this fixed source: " + block.block_type)
        paragraph = {"id":"P" + str(len(paragraphs)+1).zfill(3),"kind":"paragraph",
                     "text":block.text,"span":align_span(text,block.text,start,end),
                     "upstream_block_id":block.id,"upstream_source_position":asdict(block.source_position)}
        paragraphs.append(paragraph)
        segments.append(paragraph)
        cursor = paragraph["span"]["char_start"]
        parts = split_sentences(paragraph["text"])
        for index, sentence_text in enumerate(parts,1):
            position = align_span(text,sentence_text,cursor,paragraph["span"]["char_end"])
            sentence = {
                "id":paragraph["id"] + "-S" + str(index).zfill(2),"kind":"sentence",
                "paragraph_id":paragraph["id"],"text":sentence_text,
                "span":position,"paragraph_span":paragraph["span"],
                "sentence_count_in_paragraph":len(parts),
            }
            cursor = position["char_end"]
            sentences.append(sentence)
    gaps = []
    cursor = 0
    for segment in sorted(segments,key=lambda item:item["span"]["char_start"]):
        if cursor < segment["span"]["char_start"]:
            end = segment["span"]["char_start"]
            gaps.append({"text":text[cursor:end],"span":span(text,cursor,end)})
        cursor = segment["span"]["char_end"]
    if cursor < len(text):
        gaps.append({"text":text[cursor:],"span":span(text,cursor,len(text))})
    if any(gap["text"].strip() for gap in gaps):
        raise ValueError("Unaccounted non-whitespace source content.")
    requests = []
    for mode, targets in [("paragraph",paragraphs),("sentence",sentences)]:
        for target in targets:
            parent = target if mode == "paragraph" else next(p for p in paragraphs if p["id"] == target["paragraph_id"])
            request = build_request(mode,target,parent,schema,settings)
            requests.append({
                "mode":mode,"target_id":target["id"],"target_text":target["text"],
                "target_span":target["span"],"context_id":None if mode=="paragraph" else parent["id"],
                "context_span":None if mode=="paragraph" else parent["span"],
                "path":"requests/"+mode+"/"+target["id"]+".json","request":request,
            })
    bundle = {
        "source":origin,"source_character_count":len(text),
        "position_convention":"zero-based Unicode code points / UTF-8 bytes, end-exclusive; lines one-based",
        "upstream":{"commit":upstream["commit"],"normalization_is_identity":True,
                    "full_segmenter_invoked":True,
                    "sentence_span_policy":"Re-align unchanged split_sentences output within the exact parent paragraph. Upstream inherited sentence positions are not used as exact sentence positions."},
        "segments":segments,"headings":headings,"paragraphs":paragraphs,
        "sentences":sentences,"separators":gaps,"requests":requests,
    }
    if write:
        save_bundle(bundle,blocks,fragments)
    return bundle


def save_bundle(bundle, blocks, fragments):
    output = ROOT / "prepared"
    output.mkdir(exist_ok=True)
    split = {key:value for key,value in bundle.items() if key != "requests"}
    (output / "segmentation.json").write_bytes(encode(split))
    (output / "upstream-blocks.json").write_bytes(encode([asdict(block) for block in blocks]))
    (output / "upstream-fragments.json").write_bytes(encode([fragment.to_dict() for fragment in fragments]))
    manifest = []
    for item in bundle["requests"]:
        raw = encode(item["request"])
        path = output / item["path"]
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(raw)
        manifest.append({key:value for key,value in item.items() if key not in ("request","target_text")} | {"request_sha256":digest(raw)})
    (output / "request-manifest.json").write_bytes(encode(manifest))
    lines = ["# Experiment 002 — segmentation preview","",
             "Status — prepared for review. No model requests have been sent.","",
             f"Paragraphs: {len(bundle['paragraphs'])}. Sentences: {len(bundle['sentences'])}.",
             "Coordinates are Unicode characters / UTF-8 bytes, end-exclusive.",""]
    for paragraph in bundle["paragraphs"]:
        p = paragraph["span"]
        lines += ["## "+paragraph["id"],"",
                  f"Chars [{p['char_start']}, {p['char_end']}), bytes [{p['byte_start']}, {p['byte_end']}), lines {p['line_start']}–{p['line_end']}.",
                  "","~~~text",paragraph["text"],"~~~","",
                  "| Sentence | Chars | Bytes | Lines |","| --- | --- | --- | --- |"]
        for sentence in [item for item in bundle["sentences"] if item["paragraph_id"]==paragraph["id"]]:
            s = sentence["span"]
            lines.append(f"| {sentence['id']} | [{s['char_start']}, {s['char_end']}) | [{s['byte_start']}, {s['byte_end']}) | {s['line_start']}–{s['line_end']} |")
        for sentence in [item for item in bundle["sentences"] if item["paragraph_id"]==paragraph["id"]]:
            lines += ["", "### " + sentence["id"], "", "~~~text",sentence["text"],"~~~",""]
    (output / "segmentation-preview.md").write_text("\n".join(lines),encoding="utf-8")
    selected = next(p for p in bundle["paragraphs"] if "The customer signs the agreement" in p["text"])
    sentence = [s for s in bundle["sentences"] if s["paragraph_id"]==selected["id"]][1]
    examples = [next(item for item in bundle["requests"] if item["mode"]=="paragraph" and item["target_id"]==selected["id"]),
                next(item for item in bundle["requests"] if item["mode"]=="sentence" and item["target_id"]==sentence["id"])]
    review = ["# Request examples for human inspection","",
              "These are actual prepared API payloads. No expected output or model answer is included.",
              "The same paragraph illustrates both modes. The second sentence refers to the amount; its context is retained.",""]
    for item in examples:
        review += ["## "+item["mode"]+" · "+item["target_id"],"",
                   "Full request: "+item["path"],"",
                   "### User message","","~~~text",item["request"]["messages"][1]["content"],"~~~",""]
    review += ["## System instruction assembly","",
               "target-common-v2.txt + Experiment 001 instruction minus its complete-document wrapper + mode instruction + unchanged JSON schema.",
               "The full system message is stored in each request JSON.",""]
    (output / "request-examples.md").write_text("\n".join(review),encoding="utf-8")
    (output / "request-examples.json").write_bytes(encode(examples))


def freeze():
    destination = ROOT / "protocol/lock.json"
    if destination.exists():
        raise ValueError("Protocol is already frozen. Use --check.")
    bundle = prepare()
    files = [
        path for path in ROOT.rglob("*") if path.is_file()
        and "__pycache__" not in path.parts and path.name != "lock.json"
        and (path.parts[len(ROOT.parts)] in ("protocol","source","vendor","prepared") or path.name in ("prepare.py","test_prepare.py"))
    ]
    lock = {
        "experiment":"002-segmentation","status":"awaiting_human_review_no_inference",
        "frozen_at":datetime.now(timezone.utc).isoformat(),"model_requests_sent":0,
        "baseline_experiment":"001-document-reader CPU profile",
        "source_commit":bundle["source"]["source_commit"],"upstream_commit":bundle["upstream"]["commit"],
        "paragraph_request_count":len(bundle["paragraphs"]),"sentence_request_count":len(bundle["sentences"]),
        "files":{str(path.relative_to(ROOT)):digest(path.read_bytes()) for path in sorted(files)},
    }
    destination.write_bytes(encode(lock))
    print(json.dumps({key:lock[key] for key in ("status","paragraph_request_count","sentence_request_count","model_requests_sent")}))


def check():
    lock = json.loads((ROOT / "protocol/lock.json").read_bytes())
    for relative, expected in lock["files"].items():
        if digest((ROOT / relative).read_bytes()) != expected:
            raise ValueError("Frozen preparation mismatch: " + relative)
    bundle = prepare(write=False)
    saved = json.loads((ROOT / "prepared/segmentation.json").read_bytes())
    if saved != {key:value for key,value in bundle.items() if key!="requests"}:
        raise ValueError("Segmentation is not reproducible.")
    for item in bundle["requests"]:
        if (ROOT / "prepared" / item["path"]).read_bytes() != encode(item["request"]):
            raise ValueError("Request is not reproducible: " + item["path"])
    print("PASS frozen source, vendored code, segmentation, schema, model parameters and request payloads. No inference.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--freeze",action="store_true")
    action.add_argument("--check",action="store_true")
    args = parser.parse_args()
    freeze() if args.freeze else check()
