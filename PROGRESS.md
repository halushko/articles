# Implementation ledger — Лінія v0

## Customer decisions

English/Ukrainian, retry after technical signing failure, block cancellation after
payment pending refunds, accessible legacy archive, two primary role workspaces
and collapsible Simulation. Research tooling is deferred.

## Completed implementation

- Separate SQLite entity tables for application, qualification, order, agreement,
  invoice, attempts, appointment, inventory, note and public event.
- Server catalog, free connection, first-month prepayment, explicit offer acceptance.
- Clarification, lower-speed and no-IPv4 alternatives, absence of coverage.
- Persisted idempotency, invoice credit guard, transactional resource allocation.
- Scheduling, overdue display, partial activation and retry.
- Public/role-specific projections, authored notes and events, scoped reset.
- Two-role UI, English/Ukrainian, archive and auxiliary documentation.
- Local OpenAPI contract, TM Forum reference register, expanded REST/Postman/browser checks.

## Implementation rulings

- Qualification stays a logical module in the portal branch because the agreed
  branch set has no qualification branch. One container and one database remain.
- Synchronous stub commands store final attempt results. Transient running states
  are not persisted. This makes transient observation unavailable in v0.
- JSON documents use separate entity tables, unique parent indexes and
  transactionally validated references. Relational foreign-key columns are not
  introduced. Direct external database edits could bypass relationship checks.
- Demo ownership comes from role/actor headers; historical subscriber ownership
  comes from browser-preserved legacy IDs. Authentication remains simulated.
- Appointments without a visit still record a customer-promised execution interval.
- Ambiguous Kyiv wall times choose the earlier instant. Nonexistent wall times
  are rejected. Both decisions are covered by timezone regression tests.
- The selected TM Forum version pages were checked. Normative OAS conformance
  and full GB921 content remain outside the implemented adaptation.

## Independent review and fixes

A read-only reviewer found two important issues.
1. Kyiv DST conversion could shift a promised time by one hour.
   A regression covers valid pre-transition times, ambiguous and nonexistent slots.
2. A GET projection could mix records across a concurrent reset.
   A regression uses WAL and two connections to reproduce the race.
Both fixes passed their regressions.

The review also identified hardcoded UI catalog prices, missing address correction
in clarification and missing Ukrainian error labels. These were corrected.
The planned allowedActions field is deferred. Transition errors currently expose
action and currentState with a human-readable explanation.

## Verification

Initial v0 REST tests failed against the old baseline with 404, then passed after
implementation. A stale-revision test failed with 200 and passed after the guard.
The first complete browser workflow passed on the isolated preview container.
Final pinned-build verification results will be recorded before handoff.

## Preview verification completed

- 10 REST acceptance tests passed, including scoped reset and legacy preservation.
- Last-resource concurrency and consistent read/reset regression each passed.
- Kyiv DST regression passed.
- Postman executed 144 requests and 249 assertions without failures.
- Browser workflow passed form validation, both roles, signing/payment retry,
  private notes, scheduling, partial activation, English/Ukrainian and archive.
- Restart probe preserved the partial inventory, invoice, events, resource
  reservation and idempotency response and then completed the pending IPv4.
- The first browser launch on the WSL host lacked system libraries. Browser
  verification uses the pinned Playwright 1.65.1 container.

## Final pinned-build verification

Build a83401d exported the tracked component commits through prepare.sh.
A separate Compose project on port 8083 passed the following.
- V0 REST acceptance, including reset/archive — 10 tests.
- Resource concurrency and consistent read projection — 2 tests.
- Previous-model REST compatibility — 6 tests.
- Node timezone regression — passed.
- Newman — 144 requests, 249 assertions, no failures; opt-in reset skipped.
- Pinned browser test — passed, including archive search/detail/export/prefill,
  both role workspaces, Ukrainian and mobile layouts without page overflow.
- Container restart probe — passed, with preserved invoice, events,
  IPv4 reservation, idempotency response and partial completion retry.

Desktop and mobile screenshots were visually inspected outside the repository.
The primary application was updated while preserving its historical tables.
Final documentation-only repinning retains the verified runtime/test component SHAs.

## Deferred minor

Transition error payloads omit the initially proposed allowedActions list.
They include currentState/action and an explanation. State guards are enforced.

The final presentation refinement explicitly shows the accepted plan, monthly
amount and IPv4 state in the execution/active-service card. The complete browser
workflow was repeated successfully after that refinement.
