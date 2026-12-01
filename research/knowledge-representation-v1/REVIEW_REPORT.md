# Design preparation report

Status: design delivered for review; no pipeline and no inference. Baseline: 29bf7b5743d20d450a58798415eee15f10cfec3e. All work is contained in research/knowledge-representation-v1/. Source documents and Experiments 001–003 remain unchanged.

Delivered: a short explanation, design rationale and boundaries, JSON Schema draft, two filled JSON/Markdown examples and an input hash lock. The two examples preserve all six original parsed Qwen outputs, including nulls, alternatives, open questions and failed quotation checks. They also contain separate agent readings, 20 field-level agent assessments and four quarantined search leads. These counts describe artifact coverage, not extraction accuracy or a new experimental result.

Static offline checks passed for:

- Both examples against the JSON Schema, including null/state consistency and separate text/negation types.
- Six embedded model outputs against the exact pinned saved artifacts; no added speaker, performer, adoption or discourse-kind values in Qwen imports.
- Twenty-six fragment exposures across the six requests against the text actually in each original user message; no hidden full-document access attributed to the model.
- All visible excerpts and four search-candidate excerpts against their original hashes, Unicode character ranges, UTF-8 byte ranges and line numbers.
- IDs, relation endpoints, assessment JSON pointers, field evidence links and the exclusion of candidate-only passages from already-visible support. Imported assessments use only fragments visible in their respective request.
- Every input listed in inputs.lock.json against the pinned commit, and no changes to existing experiment/documentation files.

These checks inspect existing files only. No Ollama or Qwen service was invoked, no new model messages were prepared for execution, and no implementation of retrieval, semantic entailment, entity merging, workflow generation or risk scoring was added.

## Review caveats

Every new interpretation and source-sufficiency label is **analytical annotation by the agent, requiring human verification**. Exact source matching proves location, not the correctness of a role assignment, condition, result, modality or approval claim. The draft's supported label is an attributed review judgment, not machine-established truth.

The examples intentionally do not resolve the legacy participant slot automatically. This avoids manufacturing a better historical extraction, but means consumers must inspect unresolved role bindings or the separate agent analysis. If a future importer makes a role assignment, that decision needs its own provenance and assessment.

Not_applicable for a separately attributed speaker of an unquoted practice report and for adoption of a purely descriptive proposition are modelling choices proposed for review. They do not turn absent authorship into known identity, authorize a practice, or prove that there are no relevant conditions. Unstated conditions/outcomes and the force of assent remain unknown or ambiguous.

A possible conflict is not a proven contradiction. Here, shift-list marking and whole-order completion may have different scopes. The schema can retain a future contradictory claim, but no semantic contradiction detector is claimed. Field vocabularies, the adequacy of evidence, entity alignment and authority/effectiveness adjudication remain research questions.

Schema validation does not enforce append-only storage, original source integrity, request visibility or semantic sufficiency by itself. Those are separate invariants/checks described in DESIGN.md. No numeric confidence, general improvement claim or risk estimate is supplied.

Review starts with README.md and the two example Markdown files; the JSON companions expose all literal source/output details. Later work should refine or reject the design explicitly and append new record/schema versions. This card stops after publication; no new reading or process-model construction is authorized by it.
