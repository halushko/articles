# Experiment 004 — one completed pilot

**12 independent requests, no retries or context changes; 231.261 seconds including preflight, Docker setup and Ollama shutdown.** No requests were skipped. Frozen protocol/input commit: 3d6207c61829dd0f1d045a946d5bab865af6b631; executor committed before inference as eef5a07. The original preparation, annotation, source documents, knowledge design and Experiments 001–003 remain unchanged.

The tables below are **analytical annotation by the Codex agent, requiring human verification**, not reference answers or computed method accuracy. Judgments inspect each saved response and the text actually supplied to it. They are not scores from string matching against the preliminary annotation. Well-founded non-resolution would be acceptable; a vague caveat does not automatically make an otherwise unsupported resolved claim sound.

## Diagnostic targets — previously discussed, not independent validation

| Target | What Qwen decided in A / B / C | Supplied source basis | Reference and assertion uncertainty | Unsupported content / change |
| --- | --- | --- | --- | --- |
| D01, It is supplied… | A: resolved to the target sentence itself; summary changes the supplied object to internet. B/C: still resolved to the target sentence, with vague caveats about other text. | All cite internet-at-home:P003-S02, which contains the pronoun but no named antecedent. B/C also contain P003-S01, explicitly naming a fixed public IPv4 address; Qwen does not use it as the antecedent. | The answer does not establish a referent. A should remain unresolved on its available text. B/C have a usable noun but instead repeat the target. Their vague caveats do not explain why the named noun is ignored. Supplier and actual delivery are unstated. | A adds an unsupported internet-as-supplied-object meaning. B/C remove that particular summary but replace it with a circular paraphrase. No justified reference improvement; no new named actor, prerequisite or explicit approval claim. |
| D02, take that forward | A: resolved to that/that forward in the target. B/C: resolved to actual connection date; assertion labelled clear. | A cites only connection-catch-up:P010-S01. B/C cite P009-S02, the date requirement. C also supplies P009-S01, the plan to put automatic close into a card, but it is not used in the explanation. | The date requirement is a plausible topic, not an established uniquely determined scope of assent. In C, card preparation, date wording and the combined proposal remain competing scopes. The question about a different date misses this uncertainty. A coarse justified resolution could be acceptable without proving approval, but that distinction is not explained here. | A→B gains a real, relevant source candidate, yet still overstates unique resolution. B→C preserves that narrow reading. No explicit release-approval assertion or new performer is present; the issue is omitted force/scope qualification, not an invented approval sentence. |

A valid ID in these responses often points only to the sentence containing the reference. That establishes location, not an antecedent relationship. In D01 the new local context is available but ignored; no cross-document retrieval failure is involved in this experiment. In D02 a relevant predecessor is used, but candidate scope and force remain underjustified.

## Additional targets — fixed lexical selection, overlapping sources

| Target | What Qwen decided in A / B / C | Supplied source basis | Reference and assertion uncertainty | Unsupported content / change |
| --- | --- | --- | --- | --- |
| S01, sheet … it still has giga | A/B: resolved to the it-still-has-giga predicate/target, rather than clearly selecting the sheet. A's summary even says it refers to giga in places. C: three sentence-sized antecedents under resolved, including the monthly amount and numeric example. | checking-the-first-connections:P002-S05 itself names the sales sheet. B adds P002-S04; C adds P002-S03 as well. Every cited ID exists in its window, but numeric neighbors do not establish these antecedent relations. | Mentioning the sheet as context is not a clear identity selection. B's claim of missing information overlooks the available same-sentence noun. C's added alternatives are not reasoned uncertainty; it still says resolved/clear and calls the target a previous sentence. Who we denotes and the force/authority of should remain unstated. | Failure persists A→B. C adds unsupported numeric antecedents, a source-order error and a schema inconsistency. This is extra error, not a claimed degradation from an already correct A/B reference. No specific actor, new business condition or approved policy was invented. |
| S02, address that only has … | A: the address. B: an overlong address phrase including and asked for the faster package. C: the address with the slower connection. All say resolved. | All cite checking-the-first-connections:P003-S01. Its same-sentence relative clause supports address. No preceding sentence is needed. | The coarse referent is justified in all three. A reasonably leaves the person's identity/exact connections unspecified. B conflates a specific fragment with semantic clarity and has a less precise candidate span; it might misattach the asking action, but this is not proof it attributes agency to an address. C's summary preserves the explicit reported actions. An empty uncertainty list need not imply unknown identity or exact speeds are known. | Coarse reference result is preserved, without demonstrated benefit from added context. B has possible local phrase/scope degradation, requiring adjudication; C returns a cleaner span/summary. No explicit new job role, approval, actual activation or exact speed is added. |

S01 and S02 came from one document; S02/B,C include S01's target. They are not independent random observations. The possible S02/B scope issue is recorded for human review rather than counted as a confirmed reversal of a correct referent. Assessments retain unsupported readings and conditional alternatives instead of repairing the original output.

## Mechanical results and cost — not semantic accuracy

- JSON parsed in all 12 responses. The frozen schema passed in 11; S01/C returned three antecedents despite resolved requiring exactly one. Structured-output mode did not prevent this particular conditional-schema violation. The raw answer is preserved without repair.
- All **14 returned ID occurrences** belong to their respective request windows and were restored programmatically to exact source text with original Unicode/UTF-8 positions and source hashes. This is not 14 supported antecedents.
- Ten answers put the target sentence ID in reference instead of copying the selected word. Only D02/C and S02/B echo the reference correctly and pass all mechanical checks. Those two mechanical successes are not automatically semantic successes.
- All 12 HTTP responses returned 200 and normal stop; no timeout, output-limit stop, truncation, parameter mismatch or budget stop occurred. The inference server log records exactly 12 chat requests, with no retry or warm-up generation.
- Total measured input: **11,662 tokens**; output: **2,427 tokens**. Maximum observed input 1,082, output 360; maximum request wall time 39.406 seconds. Each is below its frozen ceiling. Time/token/load/prompt/evaluation metrics and bytes are saved for every attempt.

| Target | A input/output tokens | B input/output tokens | C input/output tokens | A/B/C wall seconds |
| --- | ---: | ---: | ---: | --- |
| D01 | 865 / 155 | 967 / 201 | 1057 / 210 | 39.406 / 17.144 / 17.675 |
| D02 | 868 / 177 | 970 / 223 | 1064 / 159 | 13.797 / 16.750 / 15.105 |
| S01 | 879 / 169 | 977 / 240 | 1071 / 360 | 16.440 / 17.870 / 27.796 |
| S02 | 878 / 189 | 984 / 178 | 1082 / 166 | 14.126 / 14.171 / 14.206 |

Source-window and full-message byte sizes remain in the original manifest and execution/technical-summary.json. Input growth is observed separately from output growth; latency includes different output lengths, cold loading and reused prefix cache. The first call loads the model, and cache reuse is logged. The fixed A→B→C order does not support an isolated causal timing claim.

The model is qwen2.5:3b, digest 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b; Ollama 0.40.18, pinned original Docker image, CPU only. Runtime snapshots show the expected digest, zero VRAM and context 8192. Available engine logs match the fixed CPU/sampler settings; original request options are byte-identical to the frozen settings. Ollama was stopped, and container-after.json confirms Running=false. The original read-only model store is retained.

## Interpretation and closure

The two diagnostics did not show a well-founded antecedent resolution gain: D01 ignored an available antecedent and D02 overcommitted to one scope. S01 acquired additional errors with more context; S02 already supported its relative reference within A. These are case-specific agent judgments, not an overall method accuracy or a direct comparison with Experiments 001–003. The evidence does not establish why the model often treats a target sentence as its own antecedent; prompt/interface interpretation is a hypothesis for later work, not a measured cause or authorization to rerun.

Actor, condition and adoption additions were inspected across explanation, candidate readings, summaries and uncertainty lists. No explicit new named performer, business prerequisite or release-approval fact was found. The possible S02/B grammatical attachment issue and unrepresented D02 force ambiguity remain review questions. The strongest clear new semantic additions concern the supplied object in D01/A and numeric antecedents in S01/C.

[Full model responses, validation errors and restored source text](execution/FULL_RESPONSES.md) · [Structured agent assessments and comparisons](execution/agent-analysis-v1.json) · [Technical metrics](execution/technical-summary.json). Every attempt directory preserves request.body, response.body, parsed output, unchanged window, original source slice, hashes and timing/model metadata. The preliminary annotation remains separately preserved exactly as before the run; no annotation was transmitted to the model.

Offline checks confirm original Git/protocol/runner hashes, exact request/window copies, order, one-attempt records, source restoration, budget ceilings, 12 server calls and stopped Ollama. Ten preparation/runner unit tests pass. To reproduce saved-result checks and views without inference, from the research checkout:

~~~bash
python3 experiments/004-local-reference-context/verify_saved.py
python3 experiments/004-local-reference-context/review_saved.py
python3 experiments/004-local-reference-context/test_prepare.py
python3 experiments/004-local-reference-context/test_runner.py
~~~

Prefix paths with worktrees/research/ from the base local checkout. Do not invoke run_pilot.py again: the append-only run directory refuses reuse. The card ends after this single run; no extra model passes were performed or proposed for automatic execution.
