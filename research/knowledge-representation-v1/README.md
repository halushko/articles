# Knowledge between document reading and a process model — draft v1

Design only, based on Experiment 003 at **29bf7b5743d20d450a58798415eee15f10cfec3e**. No model execution, process graph, risk analysis or extraction pipeline is part of this work. Experiments 001–003 are unchanged.

The proposed representation keeps three things separate: **what the source says, what a reader extracted, and whether the evidence supports that reading**. A quotation can be exact while the interpretation of its actor, condition or authority is wrong. A new reading adds a record and an assessment; it does not silently repair or erase the earlier answer.

A reading describes one proposition. It separates the writer, the speaker and the performer of the described action, then action, object, condition and result. Unknown means we do not know; not applicable means this field does not belong to this particular proposition. For example, a written practice report does not represent a separately attributed utterance, while its writer can still be unknown. A card-preparation intention and another person's assent are separate propositions.

Statement kind and adoption are separate. Describing an existing practice does not authorize it; describing a proposal does not adopt it. Assent may concern preparing a proposal rather than approving its behavior. Dates, document labels and role names are evidence to examine, not automatic authority rules. Alternative readings and possible conflicts remain visible until their scope and evidence are reviewed.

The old Qwen schema has a single participant slot. The examples retain that slot literally and leave its role assignment unresolved in imported records. The agent's role-separated interpretation is an additional, explicitly labelled record; it is not attributed to Qwen after the fact. Claim-level citations are not silently promoted to per-field support.

Read [DESIGN.md](DESIGN.md) for the choices, responsibilities and unresolved research questions; [schema.json](schema.json) for the draft structure. [T01.md](examples/T01.md) and [T02.md](examples/T02.md) are compact reviews; [T01.json](examples/T01.json) and [T02.json](examples/T02.json) contain full visible fragments, literal A/B/C outputs, proposed records, field assessments and search questions. They are **analytical annotations by the agent, requiring human verification**, not reference answers.

Information not transmitted to Qwen is isolated under search_candidates with empty available_in. It cannot support an assessment of what a saved answer had evidence for. Original artifact paths, hashes and input scope are pinned in inputs.lock.json. See [REVIEW_REPORT.md](REVIEW_REPORT.md) for the preparation checks and remaining limitations.
