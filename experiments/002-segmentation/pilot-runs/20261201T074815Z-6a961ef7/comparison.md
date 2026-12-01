# Experiment 002 technical pilot

Semantic assessment is pending. Counts are raw returned records, without semantic deduplication.

| Request | Seconds | Input tokens | Output tokens | JSON/schema | Target quotes/claims |
| --- | --- | --- | --- | --- | --- |
| paragraph-P004 | 95.481 | 1483 | 887 | True/True | 1/7 |
| sentence-P004-S01 | 20.693 | 1542 | 152 | True/True | 1/1 |
| sentence-P004-S02 | 13.431 | 1549 | 154 | True/True | 0/1 |
| sentence-P004-S03 | 10.746 | 1537 | 134 | True/True | 1/1 |
| sentence-P004-S04 | 13.003 | 1549 | 157 | True/True | 0/1 |
| sentence-P004-S05 | 11.248 | 1541 | 140 | True/True | 0/1 |

## paragraph

### paragraph-P004

#### paragraph-P004-C001

Semantic judgement: unreviewed; exact target quote.

~~~json
{
  "participant": "The customer",
  "speaker": null,
  "action": "signs the agreement",
  "object": "the agreement",
  "condition": null,
  "result": "the customer pays for the first month",
  "negation": null,
  "modality": "assertion",
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "The customer signs the agreement and pays for the first month.",
  "unknowns": [],
  "ambiguities": []
}
~~~

#### paragraph-P004-C002

Semantic judgement: unreviewed; quote failed target check.

~~~json
{
  "participant": "The customer",
  "speaker": null,
  "action": "pays for the first month",
  "object": null,
  "condition": null,
  "result": null,
  "negation": null,
  "modality": "assertion",
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "The customer pays for the first month.",
  "unknowns": [],
  "ambiguities": []
}
~~~

#### paragraph-P004-C003

Semantic judgement: unreviewed; quote failed target check.

~~~json
{
  "participant": "The customer",
  "speaker": null,
  "action": "selects a package",
  "object": "the selected package",
  "condition": null,
  "result": null,
  "negation": null,
  "modality": "assertion",
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "The amount is the price of the selected package together with the additional services in the offer.",
  "unknowns": [],
  "ambiguities": []
}
~~~

#### paragraph-P004-C004

Semantic judgement: unreviewed; quote failed target check.

~~~json
{
  "participant": "The customer",
  "speaker": null,
  "action": "pays for the additional services",
  "object": "the additional services",
  "condition": null,
  "result": null,
  "negation": null,
  "modality": "assertion",
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "The amount is the price of the selected package together with the additional services in the offer.",
  "unknowns": [],
  "ambiguities": []
}
~~~

#### paragraph-P004-C005

Semantic judgement: unreviewed; quote failed target check.

~~~json
{
  "participant": "The customer",
  "speaker": null,
  "action": "pays for the first month",
  "object": null,
  "condition": null,
  "result": null,
  "negation": null,
  "modality": "assertion",
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "The customer pays for the first month.",
  "unknowns": [],
  "ambiguities": []
}
~~~

#### paragraph-P004-C006

Semantic judgement: unreviewed; quote failed target check.

~~~json
{
  "participant": "The customer",
  "speaker": null,
  "action": "refuses the contract",
  "object": null,
  "condition": null,
  "result": null,
  "negation": null,
  "modality": "assertion",
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "A problem obtaining the signature does not in itself mean that the customer has refused the contract.",
  "unknowns": [],
  "ambiguities": []
}
~~~

#### paragraph-P004-C007

Semantic judgement: unreviewed; quote failed target check.

~~~json
{
  "participant": "The customer",
  "speaker": null,
  "action": "explicitly refuses the contract",
  "object": null,
  "condition": null,
  "result": null,
  "negation": null,
  "modality": "assertion",
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "An explicit refusal ends the order before fulfilment.",
  "unknowns": [],
  "ambiguities": []
}
~~~


## sentence

### sentence-P004-S01

#### sentence-P004-S01-C001

Semantic judgement: unreviewed; exact target quote.

~~~json
{
  "participant": "customer",
  "speaker": "the system",
  "action": "signs",
  "object": "the agreement",
  "condition": "the customer has signed the agreement and paid for the first month",
  "result": "the customer has paid for the first month",
  "negation": null,
  "modality": "assertion",
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "The customer signs the agreement and pays for the first month.",
  "unknowns": [],
  "ambiguities": []
}
~~~

### sentence-P004-S02

#### sentence-P004-S02-C001

Semantic judgement: unreviewed; quote failed target check.

~~~json
{
  "participant": null,
  "speaker": "the document",
  "action": "define",
  "object": "amount",
  "condition": "the amount is defined",
  "result": "the amount is the price of the selected package together with the additional services in the offer",
  "negation": null,
  "modality": null,
  "statement_type": "definition",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "The amount is the price of the selected package together with the additional services in the offer.",
  "unknowns": [],
  "ambiguities": []
}
~~~

### sentence-P004-S03

#### sentence-P004-S03-C001

Semantic judgement: unreviewed; exact target quote.

~~~json
{
  "participant": null,
  "speaker": "The text",
  "action": "assertion",
  "object": "an unsuccessful payment",
  "condition": "is not payment",
  "result": "an unsuccessful payment is not payment",
  "negation": null,
  "modality": null,
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "An unsuccessful payment is not payment.",
  "unknowns": [],
  "ambiguities": []
}
~~~

### sentence-P004-S04

#### sentence-P004-S04-C001

Semantic judgement: unreviewed; quote failed target check.

~~~json
{
  "participant": "the customer",
  "speaker": "the customer",
  "action": "has refused the contract",
  "object": "the contract",
  "condition": "a problem obtaining the signature",
  "result": "an explicit refusal ends the order before fulfilment",
  "negation": false,
  "modality": "possibility",
  "statement_type": "observation",
  "decision_status": "unresolved",
  "temporal_scope": null,
  "scope": null,
  "quote": "An problem obtaining the signature does not in itself mean that the customer has refused the contract.",
  "unknowns": [],
  "ambiguities": []
}
~~~

### sentence-P004-S05

#### sentence-P004-S05-C001

Semantic judgement: unreviewed; quote failed target check.

~~~json
{
  "participant": null,
  "speaker": "the document",
  "action": "refuse",
  "object": "the order",
  "condition": "the customer has refused the contract",
  "result": "the order is not fulfilled",
  "negation": null,
  "modality": "assertion",
  "statement_type": "observation",
  "decision_status": null,
  "temporal_scope": null,
  "scope": null,
  "quote": "An explicit refusal ends the order before fulfilment.",
  "unknowns": [],
  "ambiguities": []
}
~~~
