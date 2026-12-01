# Experiment 003 — six-request pilot report

2026-12-01. Completed exactly six inference requests in the frozen order, without retries, prompt edits, context replacement, warm-up inference or additional passes. All six HTTP calls returned 200 and ended normally. Elapsed pilot time including Docker setup: **218.595 seconds** (3 minutes 38.6 seconds), below 1,200 seconds. No request reached 180 seconds or the 1,536-output-token ceiling.

Semantic assessments below are **Codex agent annotations requiring human verification**, not gold labels or a statistical result. The preliminary source annotation was committed as **0bcd3cc** before the first request; runner commit **03aad7d** records its hash and the frozen implementation. Blank human forms and the original preparation report remain unchanged.

## Technical results

| Request, in actual order | Wall seconds | Input tokens | Output tokens | JSON/schema | Exact citations | Automatic result |
| --- | ---: | ---: | ---: | --- | --- | --- |
| A/T01 | 67.499 | 1221 | 537 | pass/pass | 5/5 | pass |
| A/T02 | 25.628 | 1164 | 324 | pass/pass | 2/4 | two citation errors |
| B/T01 | 41.076 | 1221 | 516 | pass/pass | 5/5 | pass |
| C/T01 | 25.297 | 1493 | 301 | pass/pass | 3/3 | pass |
| B/T02 | 27.740 | 1164 | 324 | pass/pass | 2/4 | two citation errors |
| C/T02 | 27.979 | 1419 | 281 | pass/pass | 3/3 | pass |

Totals: **7,682 input tokens; 2,283 output tokens; 9,965 combined**. Every response has one claim and at least one exact target citation. Twenty of 24 citation occurrences match their declared source fragment exactly. Citation occurrences include claim, reference and alternative evidence, with repeated quotations counted separately. Four of six responses pass all mechanical checks. These are not semantic accuracy rates.

| Condition | Calls | Sum wall seconds | Input tokens | Output tokens | Fully mechanically valid |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 2 | 93.127 | 2385 | 861 | 1/2 |
| B | 2 | 68.816 | 2385 | 840 | 1/2 |
| C | 2 | 53.276 | 2912 | 582 | 2/2 |

Model: qwen2.5:3b, digest 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b; Ollama 0.40.18. CPU-only execution is supported by Docker configuration, zero size_vram in all six runtime snapshots and CPU model-buffer lines in the server log. Each slot used context 8,192; logs report truncated = 0 for all six. The exact image, model metadata, options and raw envelopes are preserved in execution/pilot-001/. No model or protocol identity was substituted.

## Additional-context cost

| Target | Packet characters | Packet UTF-8 bytes | C−B input tokens | C−B output tokens | C−B wall seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| T01 | 1076 | 1081 | +272 | −215 | −15.779 |
| T02 | 1003 | 1003 | +255 | −43 | +0.239 |

The two C requests add **527 observed prompt tokens** relative to B. Packet size measures rendered source JSON, not its indentation overhead inside the full user message. Durations and token deltas are observed paired costs, not a controlled isolated benchmark: prefix caching, shorter answers and CPU scheduling affect them. In particular, faster C/T01 is not evidence that more context is computationally free or that extraction improved. Detailed prompt/load/evaluation duration deltas are in execution/technical-comparison.json.

## A/B repeatability

A and B request bodies are byte-identical for each target. T02 response content is byte-identical, including its two quotation errors. T01 differs only in open_questions: A asks what network refers to, B has an empty list. All other claim fields match. Thus the central readings repeat, but exact-output repeatability is not universal even with temperature zero and seed 42. Neither agreement nor stable errors validate truth. The reason for the small A/B difference is not established by this pilot.

Calls use independent messages, but the server remains warm and reuses prompt prefixes. Logs show cache reuse. A/T01 additionally includes about 14.423 seconds of cold model loading. This limits timing comparability and computational independence; it does not mean previous answers were included as messages.

## Target T01 — marking an application connected

The target reports a desk practice: marking an application connected on the shift list when the internet works. Local context explicitly mentions pending static addresses and a distinction from completion under the new terms. The preliminary annotation permits a contextual desk-team reading of we, while exact personnel remain unknown.

| Changed inference or representation | A/B → C | Supplied source and adequacy | Uncertainty / unsupported meaning |
| --- | --- | --- | --- |
| Performer | front-desk → Operations | connection-catch-up:P006-S01 says **Operations reports that the desk writes connected**. It does not establish that Operations performs that writing. C cites only target evidence for the claim, not this external quote. | Provisional actor degradation / unsupported inference. Speaker and reported actor are conflated; exact we remains unresolved. |
| Action/object/result allocation | mark / application connected / end-of-shift list → write connected / shift list / mark application connected | Target and the call quote support recording a label. They do not make the list a downstream result. | C removes A/B's poor result slot, a partial representational correction. C's object is now the destination, and result mostly repeats action; not a fully corrected extraction. |
| Reference resolution | internet works → the internet works becomes connected → application connected | Exact target supports these lexical paraphrases. | Neither is substantive resolution of the actor or completion-policy scope. No inference that all services are active is warranted. |
| Uncertainty | A's network question disappears in B; C asks whether connected refers to application or internet | No new source was supplied to B. Target explicitly names application; the practical meaning of connected versus full completion remains open. | Question disappearance is not a demonstrated resolution. C adds a broad question but misses the main actor and whole-package distinctions. |
| Evidence and alternatives | C drops the full local paragraph and changes a paraphrase alternative | All retained quotations are exact. | Citation mechanics pass, but external support for the changed actor is missing. Paraphrases are not competing interpretations. |

Stable units: condition internet works and assertion of a reported practice. All modes use null negation, whereas the preliminary annotation uses false for no explicit negation; this encoding difference requires adjudication, not an automatic factual-error label. None explicitly claims the full order is complete, so do not invent that stronger model error. The failure is omission of relevant scope/status distinctions and the unsupported actor change.

## Target T02 — Sales taking a proposal forward

The target is Sales' assent to progressing something. The preceding Operations text provides a plausible antecedent, an automatic-close card, but does not settle the force/scope of take that forward. The after-call paragraph in the original document explicitly asks about approval; that paragraph was **not** supplied in any request and is not treated as evidence the model saw.

| Changed inference or representation | A/B → C | Supplied source and adequacy | Uncertainty / unsupported meaning |
| --- | --- | --- | --- |
| Card as condition | put into a card → put the automatic close into a card | T02:local contains Operations' planned action, not an explicit conditional dependency for Sales. | Wording expansion only; unsupported conditional structure persists. |
| Result | date is the actual connection date → take that forward | Local date wording belongs to Operations and is normative. The target supports Sales' utterance, not a realized date outcome. | C removes an imported date-result claim, a partial correction, but substitutes a tautological result; an explicit outcome remains unknown. |
| Reference evidence | Same connection-date paraphrase, different evidence | C cites close-on-connection:P003-S01 exactly: keep the date from the network result. Proposed-story metadata says acceptance wording is still discussed. | Supports a proposed source for the date, not Sales approval. Crucial that is still not explicitly resolved with alternatives. |
| Exact quotations | A/B rewrite local line breaks; C removes that claim citation and uses an exact external reference quote | A/B replace the newline after actual with a space in two quotation occurrences. Exact matching correctly rejects them. C's quotations match. | Citation mechanics improve without establishing semantic correction. Original failures are retained, not normalized away. |
| Open question | No question → What is the connection date from the network result? | The supplied date quote gives no concrete date. | A concrete date is reasonably left unknown, but this peripheral uncertainty does not address approval versus continued preparation. |
| Alternatives | Full target repeated → take that forward repeated | Literal target supports the wording. | Neither answer preserves genuine competing interpretations. |

Persistent units: Sales as speaker/performer of assent is supported; take forward is literal. Automatic close is a plausible antecedent but is unqualified. Assertion modality and empty substantive alternatives omit the important intention/assent and approval-scope uncertainty. No answer explicitly says approved for release: the assessment concerns flattened modality and insufficient qualification, not an invented explicit approval statement.

## Usefulness of retrieved context

The unchanged ranking and selected packets remain in prepared/ and are copied into every attempt directory, including weak/ambiguous quotations. supplied-sources.json distinguishes the actual model inputs: copied C packets in A/B directories are archival material, not transmitted context.

- T01 call note is relevant but largely redundant. Its speaker label is a plausible contamination route for the new Operations actor, but this single comparison cannot prove a causal mechanism.
- T01 website sentence, It is supplied when the internet is connected, loses the preceding static-IPv4 antecedent. It is insufficient on its own to identify It. First-paragraph provenance selection also misses the website's final draft-copy note. C makes no visible claim using that sentence; absence of a citation does not prove it had no influence.
- T02 proposed-story date quote is relevant to an adjacent date issue, not enough to resolve Sales' assent. Its Proposed metadata is useful caution, but C does not explicitly use it to qualify the decision.
- T02 finance quote matches sales/connection words but introduces an unspecified extra. The source status says charging questions are open; this is weak evidence for the target relation. C makes no explicit finance-dependent conclusion.

The agreed service-completion clause and proposed story's pending-decision passage are potentially more informative but were not selected. This is a source-search limitation, recorded with exact original positions in manual/agent-context-review-v1.json. They were not added retrospectively. The retrieval rule worked as frozen; relevance and sufficient surrounding context were not guaranteed.

## Separate failure categories and provisional outcome

**Search:** lexical matches, sentence boundaries and two-record limit lose antecedents and decision/completion context. **Reading:** role attribution, slot allocation, modal force and reference scope remain problematic; T01 adds an unsupported actor. **Citation:** two whitespace-rewritten quotes repeat in T02 A/B; C uses exact quotes. **Repeatability:** T02 repeats wholly; T01 repeats its central record but drops a peripheral question.

Provisional labels include persistent errors, partial corrections, one actor degradation/new unsupported inference, and a legitimately unknown concrete date. There is no defensible aggregate improvement score from two selected targets and an agent-only review. Better quotation validity in C coexists with an actor regression. The pilot does **not** demonstrate general improvement from accumulated evidence, nor does it establish model stubbornness as the cause of persistent errors.

manual/agent-comparison-v1.json enumerates all 29 changed top-level fields across A→B, A→C and B→C, with before/after values, transmitted source fragments/positions, sources actually cited by the model, sufficiency, uncertainty and provisional labels. Overlapping A→C/B→C rows are not independent outcomes. manual/agent-context-review-v1.json separately evaluates retrieval. execution/REVIEW.md presents every complete extracted record and validation error side by side by target. Raw responses, including failed validations, remain in the run directory.

## Verification and closure

Offline checks verify the original protocol lock, runner lock, exact request/context copies, all Experiment 001–002 preservation hashes, annotation timing/hash, quote-to-source byte mappings, six server chat-log entries, time/token ceilings and no logged prompt truncation. Eight offline unit tests cover preparation and citation validation. No inference was retried and there is no second pilot directory.

To reproduce the **analysis of saved results**, from the research checkout:

~~~bash
python3 experiments/003-accumulated-reading/verify_run.py
python3 experiments/003-accumulated-reading/review.py
python3 experiments/003-accumulated-reading/test_prepare.py
python3 experiments/003-accumulated-reading/test_pilot.py
~~~

From the base local checkout, prefix these paths with worktrees/research/. The inference runner intentionally refuses to overwrite pilot-001. This card is closed after the six calls. Further readings, retrieval improvements or model trials require a separate task.
