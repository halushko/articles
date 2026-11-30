# Working product documentation

The product-document input set is the explicit list in documentation.json.
Read the listed sources with their dates, audiences and decision status.

Preserve the different voices and incomplete information in this corpus.
Flag contradictory statements and ask for the missing business decision when
implementation depends on it. Record an approved resolution separately with its
provenance. Proposals remain proposals until an explicit decision is supplied.

The archived primary specification belongs to
archive/scopus-2026-primary-docs. Keep it out of the working input set and out of
generated summaries of the working documents. The archive is retained solely as
the original snapshot.

Keep runtime/openapi-v0.json as the build's machine contract. Add or remove
working documents through documentation.json so the portal and file-based
readers receive the same source set. Synthetic provenance is recorded in README.
