# Scopus 2026 ISP research baseline v3

The experiment traces documentation changes into process behavior, implementation and tests, including external failure causes.

English is the default UI language. Ukrainian is selectable and persisted in the browser.
The subscriber submits an application, signs its agreement and pays a UAH 300 invoice.
The employee workspace lists all orders and allows activation only after payment.
Additional simulation controls produce subscriber refusal, signing-provider failure and bank decline.
These failures terminate an application. A new application starts a new attempt.
Provider failure is modeled as a rejected signature with reason provider_unavailable.
This baseline uses simulated roles without authentication and one container with SQLite persistence.

## REST contract

POST /api/applications accepts name and address (1–200 characters), returns 201.
GET /api/applications lists applications. GET /api/applications/{id} retrieves one.
POST /api/applications/{id}/signature accepts decision approve or reject.
POST /api/applications/{id}/payment accepts decision approve or reject.
Optional reason is confirmed, subscriber_refused, provider_unavailable or bank_declined.
POST /api/applications/{id}/activate accepts {}.
GET /api/events returns chronological identifiers, UTC timestamps, application IDs, actions, states and reasons, newest first.
POST /api/reset requires {"confirm":"RESET"}. It clears data and records a reset event.

States follow awaiting_signature → awaiting_payment → ready_to_activate → active.
Rejected signature leads to signature_refused. Rejected payment leads to payment_declined.
Invalid transitions return 409. Invalid input returns 400. Missing records return 404.
Each accepted transition and its event commit atomically. Existing v1 records remain readable.
Events begin with v2 deployment, without inventing historical events.

## Reproduction

From scopus-2026 run bash prepare.sh and docker compose up -d --build --wait.
Open http://localhost:8080. Source comes from components.lock commits.
Run python3 .scopus/source/api-tests/rest_test.py and
npx --yes newman@6.2.3 run .scopus/source/api-tests/scopus.postman_collection.json.
Docker compose down preserves the data volume.

## Progress

Implemented baseline lifecycle, refusal variants, external failure reason, operator activation,
English/Ukrainian UI, documentation tab, persisted event journal and explicit reset.
Components live in their designated worktrees and are pinned in the base branch.

## Agreed research requirements and current progress

Four workspaces are implemented: Subscriber, Operator, Documentation, Research Lab.
The operator has a searchable order queue, summary counts, subscriber detail,
agreement and invoice status, and an activation action.
Research Lab stores browser-local simulation choices. Signing and payment actions
send their selected decision and reason through the same API used by Postman.
The choice stays selected until changed. Refusal is also available directly.
Research Lab includes event evidence, exact component commits and confirmed reset.
GET /api/version returns the build manifest generated from components.lock.
Historical v1/v2 requests remain readable. Existing event evidence is retained.

| Requirement | Rule | Code | REST verification |
| --- | --- | --- | --- |
| REQ-001 | Valid application creates a pending agreement | portal.create, contracts.issue | test_invalid_input_and_list |
| REQ-002 | Signature approval issues one invoice, refusal terminates | portal.transition, signing.resolve | test_activation, test_signature_refused |
| REQ-003 | Paid invoice becomes ready, bank decline terminates | billing.resolve | test_payment_declined |
| REQ-004 | Only paid orders activate | portal.transition | test_activation |
| REQ-005 | Events commit atomically with transitions | portal.event | test_external_failure_and_events |
| REQ-006 | Provider failure records external cause | portal.transition | external failure Postman folder |
| REQ-007 | Reset requires RESET, clears data and creates reset event | portal.route | confirmation check in Postman |

State reset is destructive and is intentionally excluded from the default
Postman collection to preserve manually created research evidence.
The full reset lifecycle can be exercised against a separate disposable instance.

Impact analysis, document change proposals, process highlighting, version
comparison and automated failure explanation remain planned method capabilities.
The current process strip describes the baseline and is maintained with its rules.
All product text is English/Ukrainian. API identifiers are stable English tokens.
