# Investigator notes — Experiment 001

Author — Codex, acting as implementation agent.
Purpose — preserve my decisions and interpretation of the experiment for later
analysis. This file is separate from Qwen output, validation results and a human
gold standard. Entries distinguish observations from interpretations.
Earlier entries describe what was known at that time and should be read in order.

## 2026-11-30 — Before inference

### Observations

The repository's research note describes claim extraction before reconciliation
or process construction. The user selected three files at a precise commit.
The source README identifies this as a deliberately synthetic, incomplete corpus.

WSL exposed 16 logical CPUs, about 15 GiB RAM and no GPU execution device.
No Ollama server was reachable initially. Existing Docker stores already contained
qwen3:4b and qwen2.5:3b. The installed Ollama image reported 0.40.18.
Qwen3's installed metadata declared thinking.values=[true].

### My decisions

I chose qwen3:4b Q4_K_M because it was already installed and its weight size fit
the available memory. I used an 8-CPU / 10-GiB container and a 24,576-token
context, with a 12,288-token generation ceiling and a 1,800-second timeout.

I froze a general instruction and JSON schema in commit
d4fc5a86129d7d1ae724ff0d9c79bea16c3cef39 before sending the first document.
Each request contains only the common instruction/schema and one complete
original document. There are no few-shot answers or inter-document chat history.

I deliberately retained unknowns, ambiguity, utterance character and decision
status as separate fields. This follows the research objective, but it increases
the output and reasoning burden compared with extracting only subject/action/object.

### Limitations of my position

I implemented the preceding provider mockup and therefore knew its intended
behavior. I also read the selected documents while designing the extraction
protocol. I cannot describe myself as a blinded reviewer.

That prior implementation was excluded from the model requests. The actual
request artifacts allow inspection of the precise information provided to Qwen.
A general wording and frozen prompt reduce uncontrolled changes during the run,
but do not demonstrate absence of experimenter bias in choosing the fields.

## 2026-11-30T21:24Z — Slow first request

### Observations

The first request started at 21:03:31.844Z. After about 21 minutes it had generated
roughly 6,100 tokens and was still active. Its recent speed was around
3.2 tokens/second. The token counter continued to advance.

The container used about 5.9 GiB of its 10-GiB allowance and near its 8-CPU quota.
The loaded model reported size_vram=0. Available WSL memory remained substantial.
There was no completed response body to examine.

### My interpretation

The request was progressing rather than demonstrably hung. The immediate
constraint appeared to be execution time, rather than memory capacity.
The declining token rate made completing three full responses under this
configuration a doubtful operational choice.

I selected for memory fit and model capability without adequately establishing
CPU throughput first. In retrospect, choosing a compulsory thinking regime
for the first small CPU baseline was too costly.

The live token count does not distinguish reasoning from final JSON. I cannot
yet tell whether the model is reasoning at length, producing many claims,
repeating itself, or approaching a normal end. A claim that it is specifically
looping would go beyond the observed evidence.

### Decision

I told the user that I would wait for the first response or its original timeout.
If it failed to complete, I would retain that failed experience and use the
already installed non-thinking Qwen2.5 3B under a separately frozen profile.

## 2026-11-30T21:27Z — Prepared CPU fallback

### Observations and decision

The installed qwen2.5:3b is 3.1B Q4_K_M, digest
357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b.
Its weights occupy about 1.9 GB. It exposes no thinking capability metadata.

I prepared an 8-CPU / 8-GiB container on a separate localhost port and retrieved
metadata only. No Qwen2.5 inference had been sent at this point.
The fallback uses think=false, num_ctx=8192, num_predict=6144 and a 1,200-second
timeout. Other generation controls remain the same.

Commit e5fb855 froze that profile before any possible Qwen2.5 inference.
The original instruction, schema, reader and original configuration remain
byte-for-byte unchanged. Both profile histories will be retained if the
fallback is used. Switching models would be a feasibility recovery and would
not constitute a controlled comparison of extraction accuracy.

## 2026-11-30T21:30Z — Published checkpoint

At the user's request I pushed f5692a5 to scopus-2026-research. It contains the
original protocol, fallback profile, source snapshots, sent request, runtime
metadata and a checkpoint explicitly marked in_progress. There was no complete
first model answer at that checkpoint. The report was still marked running.

## 2026-11-30T21:31:46Z — Current assessment

The first generation had reached about 7,200 tokens, with a recent speed near
2.3 tokens/second. The 30-minute client timeout was close.

My view is that this first configuration is a poor default for a small local
reading experiment on this machine, even if this response eventually completes.
That is an assessment of feasibility under these settings, not evidence about
the model's extraction accuracy. No completed claim set has yet been inspected.

## Interpretation boundaries for subsequent analysis

- Exact citation matching establishes that a string occurs in the source.
  It does not establish a correct actor, condition, polarity or decision status.
- A question or proposal in the corpus must not be silently converted into an
  approved product rule. The model's classification will require review.
- Nulls and explicit ambiguities can be appropriate outcomes, not extraction defects.
- Missing quotes, malformed output, truncation, transport timeout and deliberate
  controller shutdown must remain distinct in the report.
- If a running server is deliberately stopped during recovery, subsequent
  connection failures must be attributed to that action.
- The first request includes a cold start. Comparing wall times without the
  returned load/prompt/generation metrics would be misleading.
- One small synthetic corpus and one sample per document cannot measure precision,
  recall, model superiority or the research method's scientific novelty.
- Subsequent human corrections belong in separate annotations. Raw model answers
  and the frozen extraction protocol remain the original experimental evidence.

## 2026-11-30T21:35Z — Observed timeout and controlled recovery

The first Qwen3 request produced no response body and ended with a timeout.
Its recorded monotonic wall duration is 1800.120096 seconds. The UTC timestamps
span about 1882 seconds; the cause of that clock discrepancy is unverified.
Elapsed-time analysis should use the monotonic measurement and preserve both.

I deliberately stopped the original server after that timeout. The second
document had already started and failed after about 38.8 seconds during shutdown.
The third HTTP attempt then failed immediately because the server was stopped.
These last two transport errors are consequences of my recovery action.
They do not establish that Qwen3 independently failed to read those documents.

The entire failed run, including empty response bodies, errors, requests,
checkpoint and source copies, is retained. recovery-decision.json records why
the controller stopped the server.

At 21:35:56.469Z I started the separately frozen CPU profile with qwen2.5:3b.
The instruction and schema are unchanged. This is a new run with independent
requests, without feedback from the aborted generation.

## Authorization note

The user authorized autonomous actions on branches created by this agent within
the preceding 24 hours, and prohibited changes to other branches.
For this card my write/publication scope is the locally created
scopus-2026-research branch. Other branch contents remain outside that scope.

## 2026-11-30T21:46Z — Completed CPU answer and final stopping decision

The CPU profile completed starting-service.md in 580.974041 seconds.
It returned 27 claims in schema-valid JSON. Strict source matching found
10 exact quotations and rejected 17. The model stopped normally rather than
hitting its generation limit.

I interpreted the user's instruction to stop after another unsuccessful result
as including failure of the exact-citation criterion. I stopped the second
container at that point. The next document had already started automatically;
its later interruption and the third connection refusal are controller effects.
I did not start another profile or ask the model to repair its answer.

My post-hoc inspection found that 13 rejected quotes differ only in whitespace,
2 also differ in case, and 2 are not recovered by either normalization. One of
the last two joins source sentences in a different order; another changes a
semicolon to a period. These observations explain mechanical failures without
legitimizing the altered quotation or modifying the original validation.

The first exact-supported claim also assigns a document label as participant
and speaker and a date as condition. I consider that a probable semantic issue.
It illustrates why finding the quote is insufficient to validate interpretation.

My conclusion is limited. The harness produced auditable failure evidence and
one reviewable candidate set. It did not deliver the three complete sets
originally requested. The run demonstrates that this frozen configuration fails
its provenance criterion on this sample. It does not settle the scientific
method's usefulness or isolate the causal effect of model size or thinking.

The model containers were removed after logs were saved, while existing weight
stores were retained. The final report records the stopping decision and
reproduction commands. No further live model experiment is planned in this card.
