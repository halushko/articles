# Лінія — v0 product brief

Date 2026-11-30. Agreed implementation baseline for the teaching ISP.
This English specification consolidates the supplied design proposal and the
subsequent customer decisions. The original proposal remains in the conversation.

## Scope and language

A subscriber account and an operator portal are the two primary demonstration
roles. English is the default language, with a Ukrainian switch. Auxiliary
documentation and a collapsible Simulation panel support manual experiments.
Research impact analysis and automated failure explanation are deferred.

The visual language uses Inter, 16px body text, 28–32px headings, an 8px spacing
grid, 44–48px controls, light surfaces and a compact connection mark.
Colors are #3157E5, #18243B, #F5F7FB, #FFFFFF, #DEE4EE, #17866A,
#A46B13 and #C24646. State colors always have text labels.

## Catalog and application

| Offering | Monthly UAH |
| --- | --- |
| Internet 100, up to 100 Mbps | 250 |
| Internet 1000, up to 1000 Mbps | 400 |
| Optional static public IPv4 | +80 |

Exactly one base plan and at most one IPv4 option per connection point.
The user must explicitly choose a base plan. IPv4 alone is invalid.
Connection is free. The first month is prepaid after signature.
The server calculates prices using a versioned catalog and stores the accepted
offer snapshot. The browser reads the same catalog for its summary.

The form contains city, street, building, optional apartment, name, phone,
optional email and optional preferred date. Prepared addresses exercise gigabit,
100-Mbps-only and no-coverage responses. Each creation has an idempotency key.

## Qualification and agreement

The operator takes ownership, requests clarification if needed, and checks
commercial eligibility and technical feasibility. The result stores its UTC
time, configured stub response, available speed, IPv4 pool availability,
estimated date and visit requirement.

The check allocates no network resource. The subscriber explicitly accepts a
versioned proposal, including a lower-speed plan or removal of unavailable IPv4.
Acceptance creates one product order and agreement. Declining the alternative
cancels the application. No coverage ends it with an explanation.

Desired date, technical estimate and agreed interval have distinct fields.
The operator records the customer-agreed interval, including work without a
visit. Rescheduling requires a public reason and retains prior intervals.
Overdue status is computed from interval end, without changing order state.
UI time is Europe/Kyiv, storage has explicit offsets. An ambiguous DST slot
uses the earlier instant. A nonexistent local time is rejected.

## Contract, payment and execution

An agreement is pending, signed or refused. A technical signing-provider
failure leaves it pending and creates a failed attempt. The subscriber can retry.
A deliberate refusal cancels the unfulfilled order.

A signed agreement creates one unpaid invoice for the first month. Payment
attempts are succeeded, declined or failed. An unsuccessful attempt leaves
the invoice unpaid and permits retry. A paid invoice is credited exactly once.
Cancellation after payment is blocked pending a future refund process.

Activation requires accepted terms, signed agreement, paid invoice, an agreed
interval and ready work. The operator can simulate success, network failure,
IPv4 failure, or pool exhaustion during execution. IPv4 is reserved during
execution with a transactional resource pool. Addresses use 192.0.2.10–29.

Active internet and active IPv4 are distinct results. An IPv4 failure after
internet success leaves a partial order. Retry executes the unfinished option,
preserves the active internet date and does not charge again. Internet inventory
has its actual activation timestamp. An IPv4 address stays absent until reserved.

## Operator and evidence

Queue search includes application number, name, phone and address. Filters cover
effective state, assignee and promised interval/overdue status. Narrow screens
prioritize application number, state and due date. A selected request opens a
detail workspace with qualification, scheduling, paperwork and execution.

Public events contain UTC time, actor, role, action, reason and correlation ID.
Internal notes have authors and are returned only in the operator projection.
The simulated role headers are a teaching access boundary.

## Historical applications and reset

Previous-model applications are preserved in an archive with search, state filter,
detail view and JSON export. Starting a new application from an archived record
copies the name and address for correction, then requires missing contacts and
explicit plan selection. It preserves sourceLegacyId and uses a new ID.
Signatures, payments and activation are not transferred.

Normal reset removes v0 data and records one reset event. The archive remains.
Removing historical data additionally requires scope all and DELETE ARCHIVE.
Each client operation uses the same REST command as Postman.

## Acceptance coverage

- Both speeds, each with and without IPv4; reject IPv4 alone.
- No coverage, address clarification, lower speed, exhausted IPv4 pool with
  alternative acceptance or cancellation.
- Signature, refusal and retry after signing-provider failure.
- Payment decline/failure followed by success, idempotent and concurrent replay.
- Activation guard checks, scheduling and rescheduling, overdue work.
- Network failure, partial IPv4 activation, loss of pool resources and safe retry.
- Private notes, archive and scoped reset.
- Restart durability for state, event evidence and replay keys.
- English/Ukrainian and desktop/mobile browser workflows.

TM Forum entity responsibilities and selected versions are in API_REGISTER.md.
Local codes and transitions are in API_STATES.md and openapi-v0.json.
