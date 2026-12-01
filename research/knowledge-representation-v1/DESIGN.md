# Representation design v1

## Why this structure

A flat list of extracted statements loses source authority and blends speakers with actors. Immediately merging those statements into one canonical knowledge graph would hide the very errors and contradictions the study needs to explain. The proposed compromise is an append-only collection of source fragments, readings and evidence assessments. It has identifiers and links but no workflow nodes, transitions or risk scores.

This draft is an agent design proposal, not an approved research standard. The JSON Schema describes example bundles for review, not a completed storage API. An eventual implementation could keep the same records in files or tables; selecting a database is unnecessary now.

## Records and their purpose

| Record | Purpose |
| --- | --- |
| fragment | Exact text with original file hash, character/byte positions and which requests actually contained it. |
| model_output | Literal saved structured Qwen output and original artifact references; retains reference resolutions, alternatives, questions and invalid quotes unchanged. |
| reading | One proposed proposition, its origin and separate semantic fields. Model imports and agent interpretations have distinct IDs. |
| assessment | Reviewer judgment about one field or raw-output location, linked to specific fragments and a reason; exact matching is not entailment. |
| reference | Unresolved mention or participant-role binding, possible resolutions and what information is missing. |
| relation | Alternative readings, possible conflict, reviewed contradiction, scope difference or a revision link. These concern knowledge records, not business-process transitions. |
| question | A follow-up question with missing evidence and where to look; it is not a new fact or an automatically generated next request. |
| search_candidate | A separately quarantined source passage not supplied in the original request. It is a lead for later reading, not retrospective evidence. |

Repeated A/B outputs remain separate records. Textual equality is useful for repeatability, not a reason to merge their provenance or count them as independent confirmations.

## Semantic fields

A field has state, value and evidence links. States are specified, unknown, not_applicable and ambiguous. Specified means that this reader supplied a value, **not** that it is true. Unknown, not_applicable and ambiguous carry null; alternative meanings live in linked readings/references rather than a fabricated single value. An unsupported specified value remains specified and receives an unsupported assessment; it is not erased or changed to unknown.

Evidence links attach a fragment to a field with a supports/limits/contradicts relation and rationale. Those relations are reviewer hypotheses until reviewed, not results of substring matching. Field-level assessment records keep a separate supported/partially_supported/unsupported/unassessed judgment. A role label can be an exact quote and still fail to support the proposed performer. Further reviewer assessments append and explicitly supersede earlier assessment IDs, without deleting them.

| Field | Meaning / reason for keeping it |
| --- | --- |
| author | Writer/compiler of the source statement. A document title or a participant list is not enough. |
| speaker | Person/role uttering the attributed statement, whether spoken or written. It is not automatically the compiler or the actor described by that statement. |
| performer | Actor performing the action of this proposition. For a speech act this may equal the speaker; for a report about somebody else's work it can differ. |
| action | Described act, without folding its prerequisite or outcome into it. |
| object | What the act concerns; a recording destination is not silently substituted for the thing acted on. |
| condition | An explicit applicability/prerequisite relationship. A preceding utterance or plan is not automatically an if-condition. |
| result | Stated consequence/outcome. Wishes, planned work and normative wording must not be presented as achieved results. |
| negation | Whether the described proposition is negated. null is preserved when omitted/unknown; false is not invented in an import. |
| modality | Obligation, permission, prohibition, possibility, intention or other force of the proposition. Lexical wording alone may not resolve its force. |
| statement_kind | Description of practice, operative rule, proposal, intention, decision, question, assent or report of another rule. Distinguishes discourse function from modality. |
| adoption_status | Proposed/approved/rejected/withdrawn when applicable and evidenced. Unknown if undecided. Not applicable to a purely descriptive report as a proposition; this does not establish whether the described practice was authorized. |
| applicability_scope | Which record, activity, population or time the proposition concerns, insofar as stated. Needed before comparing apparently conflicting claims. Unknown scope stays unknown. |

The draft leaves semantic string vocabularies open to preserve old output literally. The lists above are recommended interpretations, not a synonym matcher. A later controlled vocabulary requires empirical review and migration/versioning; unsupported imported values must not be dropped because they fail a newly chosen vocabulary. The draft deliberately has no numeric confidence.

Not_applicable requires a positive explanation of why the field does not belong to the proposition, not merely its absence from text. Examples: an unquoted written report does not represent a separately attributed utterance; adopting that descriptive sentence as a rule is not what the sentence claims. An unstated condition or outcome remains unknown. T02 assent leaves adoption unknown because its force is precisely what is unresolved. A missing output field never means not applicable by default.

## Importing Experiment 003 without rewriting its answers

The three model_outputs per example embed the saved parsed JSON unchanged and point to its pinned artifact and request. The original raw response remains in Experiment 003. projection records copy only explicit action, object, condition, result, negation and modality. Legacy participant remains in the raw output and an unresolved role-binding reference; author, speaker and performer are not retroactively filled. Old assertion modality is not automatically mapped to decision, practice or effective rule.

The model supplied claim/reference/alternative-level quotations, not per-field evidence. Imported fields therefore have empty evidence lists, not invented field citations. Separate agent assessments can inspect specific fragments to judge a copied field or the raw participant/reference slot. Their labels, evidence links and new semantic records are analytical work by the agent, not additional Qwen extraction.

An assessment target is either a JSON pointer into a reading field or a pointer into the referenced original model output. This avoids adding a permanent special participant field to the conceptual domain model merely because the legacy schema conflates roles.

## Alternatives, conflicts and history

Keep alternative readings as records, linked by alternative_reading. For a relation marked revision_of, members[0] is the new record and members[1] the retained old record. An answered or withdrawn question likewise gets a new version and explicit revision link, preserving the open question and its evidence snapshot. No latest-date-wins rule is proposed.

possible_conflict records a tension to investigate. contradicts is a reviewer claim that two propositions cannot both hold **within the same established scope and relevant time**; its evidence and rationale are mandatory. Scope differences or missing entity equivalence can prevent this conclusion. For T01, shift-list marking and full-order completion may concern different things. The example therefore records a possible conflict, not an invented proven contradiction. A source that reports an old practice and a source stating a current norm can both be faithful records even if the practice violates the norm.

A statement described as a decision is not automatically an effective rule. Adoption requires evidence of disposition, object/scope and relevant authority; operational effectiveness may require a further source. The draft can retain both claims as separate readings, with unresolved applicability. This verification is semantic, not a rule that particular job titles have authority. No rule depends on the names in these examples, prices or product names.

## LLM and external algorithm

**LLM:** proposes candidate propositions, possible speakers/performers, force/type, references and alternatives, with exact excerpts when available; explicitly leaves unknowns. It can suggest questions and search terms. Its output is a fallible reading, not the authority deciding truth, approval or identity. Experiment 003 outputs are historical observations, not rerun with the new schema.

**External algorithm:** preserves immutable source/output versions and request visibility; indexes exact spans; assigns IDs; validates shape and reference integrity; records revisions and reviewer attribution; retrieves candidate passages with a declared method; computes literal/structural differences and flags possible overlaps/conflicts. It must keep rejected or unsupported readings for explanation. Entity merging, contradiction labels, adoption and field support are not automatically established by lexical similarity or repeated LLM agreement.

No retrieval algorithm or pipeline is implemented here. The questions/search candidates are manual design examples. The earlier lexical retrieval remains untouched and can be reviewed as evidence of lost surrounding context.

## Checks that are possible now

- Validate JSON shape and state/value consistency. A specified value can still be unsupported. Unknown and not applicable have distinct states.
- Verify exact original file hashes, quote substrings, character/UTF-8 byte ranges, and request exposure. Check a quotation only against the declared source fragment, not any convenient passage elsewhere.
- Compare embedded Qwen output with its pinned saved artifact, preserving nulls, quote whitespace and original questions. Preserve invalid citations as failures, without normalizing them into successes.
- Check IDs, JSON pointers, relation endpoints and evidence links; prevent search_candidates from being used as already-visible evidence. Require two records for a relation claiming contradiction.
- Check A/B byte/JSON equality and enumerate field changes; verify append-only revision links and detect cycles/dangling IDs. None of these proves semantic correctness.

The schema cannot by itself enforce original offsets, request visibility, immutable history, role correctness or the meaning of a support relation. These need additional checks or review; this task supplies a design and static examples, not those implementations. The offline artifact checks performed for this deliverable are listed separately in REVIEW_REPORT.md.

## Unresolved semantic research

Who a pronoun denotes, whether a role is reporting or acting, whether a sentence creates a prerequisite, which outcome is achieved rather than intended, and what an assent authorizes cannot be settled by exact-quote existence. Neither can cross-document entity equivalence, sufficient authority, the effective scope of a rule, genuine contradiction versus different scope, or evidence sufficiency.

These require a defined annotation procedure, human adjudication, representative cases and evaluation of both corrections and degradations. More sources can resolve ambiguity or introduce a false association. The present examples diagnose particular possible errors; they do not measure accuracy, prove a universal reading strategy, construct the application model or estimate change risk.
