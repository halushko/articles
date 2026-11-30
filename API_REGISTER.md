# TM Forum reference register

Checked 2026-11-30. The selected versions guide responsibility boundaries.
The delivered contract is local OpenAPI 3.1.0, version 0.1.0. It adapts a subset
of concepts and does not claim TM Forum OAS conformance or certification.

| Reference | Selected version | Local responsibility | Adaptation boundary |
| --- | --- | --- | --- |
| TMF620 | 5.0.0 | catalog.catalog / quote | Two base offerings and one option, local JSON schema |
| TMF679 | 5.0.0 | qualification.evaluate commercial result | Catalog combination eligibility, no external customer policy integration |
| TMF645 | 5.0.0 | qualification.evaluate technical result | Synchronous configured availability, estimate and visit need |
| TMF622 | 5.0.0 | v0.Service accepted terms and order commands | Local product order and positions, synchronous commands |
| TMF641 | 4.2.0 | order workReady and inventory execution | Work readiness and execution responsibility, no separate TMF serviceOrder endpoint |
| TMF640 | 4.0.0 | inventory.activate | Stubbed internet/IPv4 results and transactional resource allocation |
| TMF637 | 5.0.0 | inventory table and snapshots | Active internet and optional IPv4 linked to ordered offer |
| TMF646 | 4.0.0 | appointments.interval | Agreed interval and rescheduling history, no external appointment scheduler |
| TMFC009 | 1.2.0 | qualification boundary | Qualification checks availability without allocating resources |
| GB921 eTOM | 26.0.0 | Process decomposition | Ordering, qualification and fulfilment responsibilities |

TMFC009 distinguishes resource feasibility from allocation and includes delivery
date and appointment feasibility. The local qualifier follows this boundary.
The public directory was consulted. Full normative GB921 content requires access
and has not been imported into this project.

Official version pages used for selection follow. The version-page URLs are the
source references. TM Forum OAS files have not been vendored or hash-pinned.
This is an explicit limit on standards verification. Our local API artifact is
tracked and reproduced by the documentation component SHA.

- [TMF620 5.0](https://www.tmforum.org/open-digital-architecture/open-apis/product-catalog-management-api-TMF620/v5.0)
- [TMF679 5.0](https://www.tmforum.org/open-digital-architecture/open-apis/product-offering-qualification-management-api-TMF679/v5.0)
- [TMF645 5.0](https://www.tmforum.org/open-digital-architecture/open-apis/product-catalog-management-api-TMF645/v5.0)
- [TMF622 5.0](https://www.tmforum.org/open-digital-architecture/open-apis/product-offering-qualification-management-api-TMF622/v5.0)
- [TMF641 4.2](https://www.tmforum.org/open-digital-architecture/open-apis/service-ordering-management-api-tmf641/v4.2)
- [TMF640 4.0](https://www.tmforum.org/open-digital-architecture/open-apis/resource-inventory-management-api-TMF640/v4.0)
- [TMF637 5.0](https://www.tmforum.org/open-digital-architecture/open-apis/product-inventory-management-api-tmf637/v5.0)
- [TMF646 4.0](https://www.tmforum.org/open-digital-architecture/open-apis/account-management-api-TMF646/v4.0)
- [TMFC009 1.2.0](https://www.tmforum.org/oda/directory/components-map/core-commerce-management/TMFC009)
- [GB921 v26 models](https://www.tmforum.org/resources/model-suite/gb921-business-process-framework-etom-models-suite-v26-0/)
