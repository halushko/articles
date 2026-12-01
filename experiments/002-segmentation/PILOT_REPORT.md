# Experiment 002 — six-request technical pilot report

Status — completed. Exactly six independent prepared requests were sent.
All six returned full HTTP 200 responses and done_reason=stop.
No retry, model switching, quotation repair or semantic grading was performed.

Run directory — pilot-runs/20261201T074815Z-6a961ef7.
Prepared requests/instructions were frozen at e393792.
The pilot harness was frozen at 5702bf0 before inference.
Source — original Experiment 001 starting-service.md from
633b36d879feaae0093a22afbb5b4729fcebd8a6.

## Per-request results

| Request | Wall seconds | Input tokens | Output tokens | JSON | Schema | Claims | Exact target quotes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| paragraph/P004 | 95.481498 | 1483 | 887 | valid | valid | 7 | 1/7 |
| sentence/P004-S01 | 20.693188 | 1542 | 152 | valid | valid | 1 | 1/1 |
| sentence/P004-S02 | 13.431035 | 1549 | 154 | valid | valid | 1 | 0/1 |
| sentence/P004-S03 | 10.745716 | 1537 | 134 | valid | valid | 1 | 1/1 |
| sentence/P004-S04 | 13.003259 | 1549 | 157 | valid | valid | 1 | 0/1 |
| sentence/P004-S05 | 11.248041 | 1541 | 140 | valid | valid | 1 | 0/1 |

All nine citation failures were quote_not_found in the exact original source.
There were no context-only/outside-target quotation cases in this pilot.
The first seven paragraph-mode records and five sentence-mode records are raw
returned records. They have not been semantically matched or deduplicated.

## Separate group totals

| Metric | One paragraph request | Five sentence requests |
| --- | --- | --- |
| Client wall seconds, sum | 95.481498 | 69.121239 |
| Reported input tokens, sum | 1483 | 7718 |
| Reported output tokens, sum | 887 | 737 |
| Missing token metrics | 0 | 0 |
| JSON/schema-valid requests | 1/1 | 5/5 |
| Requests passing every mechanical check | 0/1 | 2/5 |
| Raw records | 7 | 5 |
| Exact target-supported records | 1/7 | 2/5 |
| Ollama load seconds, sum | 12.637525226 | 0.012533161 |
| Ollama prompt-evaluation seconds, sum | 19.067178 | 16.955111 |
| Ollama generation seconds, sum | 63.727878 | 51.923198 |
| Ollama total seconds, sum | 95.462788203 | 69.098636009 |

The complete pilot used 164.602737 client-wall seconds across requests,
9201 reported input tokens and 1624 reported output tokens.
Group sums preserve repeated prompts/context. They are not deduplicated costs.
Model token counts are Ollama prompt_eval_count and eval_count.
Wall time uses the client monotonic clock and includes response handling.
Preflight metadata calls and repository publication are outside these sums.

## Runtime and controls

The model/schema/options are unchanged from the frozen Experiment 001 CPU profile.
Model qwen2.5:3b, digest
357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b.
Ollama 0.40.18, image
sha256:1cabd20e1762a7a8444bf4a7110b346d923cd77ab6c97c984434140638c913ec.
Thinking=false; temperature=0; seed=42; num_ctx=8192; num_predict=6144;
num_thread=8; num_batch=128; num_gpu=0; top_k=1; top_p=1;
repeat_penalty=1; keep_alive=10m; timeout=1200 seconds.
The container had 8 CPUs, an 8-GiB memory limit and read-only existing weights.

Requests were sent as the exact bytes of the prepared JSON files.
Each contained only its frozen system message, target and allowed paragraph
context. Earlier model answers were never added to subsequent requests.
The server log contains exactly six POST /api/chat entries.

The paragraph ran first and incurred a cold model load. The later sentence
requests benefited from a resident model and potentially prefix caching.
Generation sizes and target scopes also differ. These observed totals are not
a randomized or controlled latency benchmark and do not establish a semantic
quality improvement.

## Artifacts and manual comparison

The run retains source.md and a directory for each of the six attempts.
Each includes request.body, target.txt, context.txt when present, response.body,
response.json, content.txt, claims.json, started.json, metadata.json and
validation.json. Validation failures remain in their original files.

- comparison.html displays paragraph records and sentence records side by side.
- comparison.md provides readable tables and each complete extracted record.
- comparison.json provides request IDs, raw fields, source positions and
  semantic_judgement=null for independent manual assessment.
- summary.json contains per-request and group metrics.
- artifact-integrity.json records offline byte/hash/token/evidence checks.
- runtime-before/after.json and ollama-server.log retain engine evidence.

No semantic judgement has been assigned to an extracted record. Exact quote
matching is only a mechanical provenance check. Actor/action interpretation,
negation, modality, omissions, context-derived fields and semantic duplicates
remain for the separate manual evaluation requested by the user.

The six-request pilot is complete. The other 30 prepared requests were not run.

## Offline verification and explicit replay

From scopus-2026-research:

    python3 experiments/002-segmentation/verify_pilot.py experiments/002-segmentation/pilot-runs/20261201T074815Z-6a961ef7
    python3 experiments/002-segmentation/pilot_test.py
    python3 experiments/002-segmentation/prepare.py --check

An explicit future replay uses a new append-only directory and again sends
exactly these six requests.

    docker compose -f experiments/001-document-reader/ollama-cpu.compose.yaml up -d
    python3 experiments/002-segmentation/pilot.py
