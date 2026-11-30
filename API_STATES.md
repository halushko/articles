# Лінія API 0.1.0 — entity states and persistence

All codes below belong to the local teaching API.

| Entity | States and transitions | Guards |
| --- | --- | --- |
| Application | submitted → in_review → awaiting_acceptance → accepted | Operator claim, qualification, subscriber accepts offerRevision |
| Application | in_review/awaiting_acceptance → awaiting_clarification → in_review | Public question and subscriber answer with optional corrected address |
| Application | in_review → unavailable | No coverage, reason no_coverage |
| Application | Any pre-acceptance nonterminal → cancelled | Cancellation reason |
| Qualification attempt | qualified / alternative / needs_clarification / unqualified / error | Each synchronous check creates an immutable result record and new offerRevision |
| Product order | acknowledged → in_progress → completed | Signature, payment, work readiness and complete activation |
| Product order | in_progress → blocked / partial → completed | Retry of execution; paid invoice retained |
| Product order | acknowledged/in_progress → cancelled | Signature refusal or deliberate cancellation before payment |
| Agreement | pending → signed / refused | Technical failure leaves pending with failed signing attempt |
| Invoice | unpaid → paid | Declined/failed attempts leave unpaid |
| Signing attempt | succeeded / refused / failed | An immutable result for each synchronous command |
| Payment attempt | succeeded / declined / failed | Paid invoices cannot accept another credit |
| Internet inventory | pending / failed → active | Active internet is preserved during subsequent retries |
| IPv4 item | pending / failed → active | The allocated address and item state are independent fields |
| Inventory execution | active / partial / failed | Drives completed / partial / blocked order |
| Appointment | agreed | New interval replaces current values and appends old interval to history |

Qualification is synchronous in this baseline. Transient running/requested states
are represented by the command transaction rather than persisted records.
The UI process stage is derived, without an independently editable aggregate state.
Dates and actual activation timestamps retain their separate meanings.

Every entity record has an ID, JSON body and revision in its own SQLite table.
Unique expression indexes enforce one order per application and one agreement,
invoice and inventory per order. The service validates links within a transaction.
This implementation uses validated JSON links rather than separate foreign-key
columns. This choice keeps the teaching model compact while preserving atomic
business commands and unique parent relationships.

Mutations use BEGIN IMMEDIATE. Reads use one explicit deferred transaction for a
consistent projection. SQLite rollback and the unique resource row serialize
allocation. Persisted replay responses implement Idempotency-Key.
An optional expectedRevision rejects stale commands. The UI sends it.

A declined payment is an attempt outcome, not a terminal application state.
All four price combinations are stored in minor UAH, with server-authoritative
catalog snapshots. Sending a forged amount does not override the catalog.

GET application/order returns linked entities, attempts and public events.
Only the operator receives notes. Subscriber access checks subscriberId against
X-Demo-Actor. Historical ownership follows the browser's X-Legacy-Ids allowlist.
These headers intentionally emulate roles and browser history without passwords.

Successful commands produce events with actorId, role, createdAt, correlationId,
source, action, state and reason. Qualification includes simulation configuration.
Resource shortage or provider failure is explicit evidence for an external cause.

HTTP 400 is invalid input or missing idempotency key. Field errors include fields.
HTTP 403 requires another role. HTTP 404 is an absent or inaccessible entity.
HTTP 409 is an illegal transition, stale offer/revision, conflicting request key,
already-paid invoice, missing activation prerequisites or refund restriction.

Legacy /api endpoints retain the preceding model for reproducibility of its tests.
The v0 archive is read-only. Old behavior is not reinterpreted as a v0 lifecycle.
The application schema initializes idempotently and preserves original tables.
