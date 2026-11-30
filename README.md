# Scopus 2026 ISP research baseline v2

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
