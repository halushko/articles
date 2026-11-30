# Лінія — teaching ISP v0

English by default, Ukrainian selectable. Two workspaces provide subscriber and
operator roles. A collapsible Simulation panel controls external outcomes.
The baseline is intended for manual and REST experiments on a reproducible
business process. Documentation-impact research is deferred.

## Start and stop

From the repository root on scopus-2026 run the following.

```bash
bash prepare.sh
docker compose up -d --build --wait
docker compose ps
```

Open http://localhost:8080. Stop with docker compose down. State stays in the
existing applications volume, including the legacy archive.
SCOPUS_PORT can select another localhost port.

prepare.sh exports the exact component SHAs in components.lock. Local uncommitted
component edits are excluded. The build manifest is available at /api/version
and the Documentation link. Source schema, local API and catalog versions are
included. The local OpenAPI JSON is served at /api/openapi-v0.json.

## Manual workflow

1. Choose a prepared address or enter one. Select Internet 100 or Internet 1000,
   optionally static IPv4. Enter contacts and submit the application.
2. Switch to Operator portal, find the application and open it. Take ownership.
   Choose any Simulation outcomes, then Check availability.
3. Switch to Subscriber account, open Application details, review the available
   offer and confirm terms. Alternatives explicitly change the accepted price.
4. Sign the agreement. Confirm or decline payment using the Demo actions.
   Bank decline and provider failure allow another attempt. Switch the simulation
   to Success before retrying if a persistent failure outcome was selected.
5. The operator records the interval agreed with the subscriber, marks work ready
   and activates services. A partial IPv4 result leaves active internet visible
   and the order open for another activation attempt.

The prepared-address selector sets the browser's network stub response as well
as populating the address. The Simulation panel can override it independently.
IPv4 availability at qualification and pool loss at execution are separate controls.
Simulation choices persist in the browser until changed.

Operator identity can switch between Olena and Andrii. Events retain the acting
identity. Internal notes are excluded from subscriber API projections.
Roles are simulated using headers. This is a localhost teaching application.

## Historical data

Archive provides search, state filter, readable details and JSON export.
Subscriber history uses original IDs retained in the same browser. The operator
can inspect all historical entries.
Starting from an archived record requires filling missing fields and selecting
a new plan. The original record, payment and signature stay with the old model.
Normal reset preserves the archive. Archive deletion requires additional consent.

## Specification and API

- ISP_v0_Design_Brief.md contains the consolidated agreed brief.
- API_STATES.md documents independent states, commands and transactional behavior.
- API_REGISTER.md records selected TM Forum versions and adaptation boundaries.
- openapi-v0.json defines the local REST contract.
- plans/2026-11-30-linea-v0.md preserves planning and customer decisions.
- PROGRESS.md records verification evidence and implementation choices.

## Verification

Use a disposable project to exercise destructive reset and isolate resource pools.
The available static pool contains 20 teaching IPv4 addresses.

```bash
SCOPUS_PORT=8082 docker compose -p linea-v0-tests up -d --build --wait
BASE_URL=http://localhost:8082 ALLOW_RESET=1 python3 .scopus/source/api-tests/v0_test.py
PYTHONPATH=.scopus/source/portal python3 .scopus/source/api-tests/inventory_test.py
PYTHONPATH=.scopus/source/portal:.scopus/source/contracts:.scopus/source/signing:.scopus/source/billing python3 .scopus/source/api-tests/read_consistency_test.py
node .scopus/source/api-tests/time_test.mjs
npx --yes newman@6.2.3 run .scopus/source/api-tests/linea-v0.postman_collection.json --env-var baseUrl=http://localhost:8082
```

Import linea-v0.postman_collection.json into Postman and run all folders.
baseUrl chooses the target. Reset is skipped unless allowReset is explicitly true.
The default collection creates fixtures and preserves them for inspection.

Browser checks use Playwright 1.65.1 with a compatible Chromium installation.

```bash
BASE_URL=http://localhost:8082 node .scopus/source/api-tests/v0_ui_test.cjs
```

The tests also include the previous-model collection and REST suite for legacy
API behavior. They are separate from v0 acceptance.

For a local browser runner, install the api-tests package dependencies with
npm install, then npx playwright install --with-deps chromium, and run npm run
test:ui from that component with BASE_URL set. On WSL the dependency installation
may request sudo. A compatible Playwright container can provide those libraries
without installing them on the host.

To verify restart durability on the disposable project, execute the following
after the acceptance collection. Keep the same BASE_URL for both probe commands.

```bash
BASE_URL=http://localhost:8082 python3 .scopus/source/api-tests/persistence_probe.py seed
docker compose -p linea-v0-tests restart
BASE_URL=http://localhost:8082 python3 .scopus/source/api-tests/persistence_probe.py verify
```
