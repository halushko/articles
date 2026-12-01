# Request examples for human inspection

These are actual prepared API payloads. No expected output or model answer is included.
The same paragraph illustrates both modes. The second sentence refers to the amount; its context is retained.

## paragraph · P004

Full request: requests/paragraph/P004.json

### User message

~~~text
MODE: paragraph
TARGET_ID: P004
<<<TARGET>>>
The customer signs the agreement and pays for the first month. The amount is the
price of the selected package together with the additional services in the offer.
An unsuccessful payment is not payment. A problem obtaining the signature does
not in itself mean that the customer has refused the contract. An explicit refusal
ends the order before fulfilment.
<<<END_TARGET>>>
~~~

## sentence · P004-S02

Full request: requests/sentence/P004-S02.json

### User message

~~~text
MODE: sentence
TARGET_ID: P004-S02
<<<TARGET>>>
The amount is the
price of the selected package together with the additional services in the offer.
<<<END_TARGET>>>

CONTEXT_PARAGRAPH_ID: P004
<<<CONTEXT>>>
The customer signs the agreement and pays for the first month. The amount is the
price of the selected package together with the additional services in the offer.
An unsuccessful payment is not payment. A problem obtaining the signature does
not in itself mean that the customer has refused the contract. An explicit refusal
ends the order before fulfilment.
<<<END_CONTEXT>>>
~~~

## System instruction assembly

target-common-v2.txt + Experiment 001 instruction minus its complete-document wrapper + mode instruction + unchanged JSON schema.
The full system message is stored in each request JSON.
