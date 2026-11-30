# Лінія — working documents

The current product documents are listed in documentation.json and stored in corpus/.
They include customer copy, service terms, desk notes, internal correspondence and
work still being discussed. Each source keeps its own wording and status. Dates
in the documents belong to the scenario, rather than their Git upload time.

This is a synthetic working corpus for a fictional provider. People, conversations
and observations are simulated. It has not been collected from a real operator.
It deliberately includes incomplete descriptions, older instructions, differing
terminology and unresolved positions. A discussion entry is not evidence that a
change has been approved or implemented.

## Reading the documents

- Customer service page — corpus/internet-at-home.md
- Connection terms — corpus/starting-service.md
- Operator's desk sheet — corpus/front-desk.md
- Network handover — corpus/network-handover.md
- Finance note — corpus/first-invoice.md
- Connection catch-up notes — corpus/connection-catch-up.md
- Proposed automation story — corpus/close-on-connection.md
- QA notebook — corpus/checking-the-first-connections.md
- Shift message — corpus/evening-shift.md

The application Documentation page reads this same working set. The text retains
unresolved points for readers to identify and clarify. Implemented behavior can
be inspected in the product code and verified by execution.

## Keeping the working set

When a proposal is decided, record the decision and its source. Preserve the
earlier note or discussion as history. A cleaner wording alone does not resolve
a conflict about price, delivery, payment or completion of an order.

The preceding consolidated specification and implementation records are retained
on the separate archive/scopus-2026-primary-docs branch at commit
1446390caf804b7b5e9d9aa13b80caf17797f616. They are excluded from the current
document index. That archive records the original baseline and is not an input
to work with this corpus.

runtime/openapi-v0.json is a machine contract used by the running application.
It is outside the product-document index. This relocation preserves the existing
API artifact while the Docker build reads it from its new location.

## Running the product

Use the scopus-2026 branch for Compose and the pinned component revisions.

    bash prepare.sh
    docker compose up -d --build --wait

Open http://localhost:8080. The product keeps its English/Ukrainian interface;
documents retain their source language, including a short Ukrainian shift note.
