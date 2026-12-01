# Experiment 004 — full saved responses and restored source fragments

Technical view only. An existing/visible ID does not establish semantic support. Raw response.body, request.body, content.txt and metadata are preserved in each linked attempt directory.

| Condition | Wall s | Input tokens | Output tokens | JSON/schema | Visible IDs | Errors |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| D01/A | 39.406 | 865 | 155 | True/True | 1/1 | 1 |
| D01/B | 17.144 | 967 | 201 | True/True | 1/1 | 1 |
| D01/C | 17.675 | 1057 | 210 | True/True | 1/1 | 1 |
| D02/A | 13.797 | 868 | 177 | True/True | 1/1 | 1 |
| D02/B | 16.750 | 970 | 223 | True/True | 1/1 | 1 |
| D02/C | 15.105 | 1064 | 159 | True/True | 1/1 | 0 |
| S01/A | 16.440 | 879 | 169 | True/True | 1/1 | 1 |
| S01/B | 17.870 | 977 | 240 | True/True | 1/1 | 1 |
| S01/C | 27.796 | 1071 | 360 | True/False | 3/3 | 2 |
| S02/A | 14.126 | 878 | 189 | True/True | 1/1 | 1 |
| S02/B | 14.171 | 984 | 178 | True/True | 1/1 | 0 |
| S02/C | 14.206 | 1082 | 166 | True/True | 1/1 | 1 |

## D01 — diagnostic

### A

[Full request](pilot-001/01-D01-A/request.body) · [Raw response](pilot-001/01-D01-A/response.body) · [Metadata](pilot-001/01-D01-A/metadata.json) · [Validation](pilot-001/01-D01-A/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "internet-at-home:P003-S02",
  "possible_antecedents": [
    {
      "reading": "It is supplied when the internet is connected.",
      "fragment_ids": [
        "internet-at-home:P003-S02"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The reference 'It' is clearly resolved to the sentence fragment provided, which states that 'It is supplied when the internet is connected.'",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The assertion is clear and can be interpreted as 'The internet is supplied when it is connected.'"
  },
  "remaining_uncertainty": []
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "reference_mismatch",
    "expected": "It",
    "actual": "internet-at-home:P003-S02"
  }
]
~~~

Returned source ID internet-at-home:P003-S02; original span {'char_start': 668, 'char_end': 714, 'byte_start': 677, 'byte_end': 723, 'line_start': 17, 'line_end': 17}; whitespace-only=False.

~~~text
It is supplied when the internet is connected.
~~~

### B

[Full request](pilot-001/02-D01-B/request.body) · [Raw response](pilot-001/02-D01-B/response.body) · [Metadata](pilot-001/02-D01-B/metadata.json) · [Validation](pilot-001/02-D01-B/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "internet-at-home:P003-S02",
  "possible_antecedents": [
    {
      "reading": "It is supplied when the internet is connected.",
      "fragment_ids": [
        "internet-at-home:P003-S02"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The fragment 'It' is resolved to the sentence 'It is supplied when the internet is connected.' as it is the only logical antecedent within the given scope.",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The fragment 'It' refers to 'It is supplied when the internet is connected.'"
  },
  "remaining_uncertainty": [
    "The fragment 'It' could potentially refer to other sentences within the given scope, but the provided context clearly indicates that 'It' refers to the sentence about internet connection."
  ]
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "reference_mismatch",
    "expected": "It",
    "actual": "internet-at-home:P003-S02"
  }
]
~~~

Returned source ID internet-at-home:P003-S02; original span {'char_start': 668, 'char_end': 714, 'byte_start': 677, 'byte_end': 723, 'line_start': 17, 'line_end': 17}; whitespace-only=False.

~~~text
It is supplied when the internet is connected.
~~~

### C

[Full request](pilot-001/03-D01-C/request.body) · [Raw response](pilot-001/03-D01-C/response.body) · [Metadata](pilot-001/03-D01-C/metadata.json) · [Validation](pilot-001/03-D01-C/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "internet-at-home:P003-S02",
  "possible_antecedents": [
    {
      "reading": "It is supplied when the internet is connected.",
      "fragment_ids": [
        "internet-at-home:P003-S02"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The fragment 'It' is most plausibly referring to 'It is supplied when the internet is connected.' as it is the closest and most relevant context to the occurrence of 'It' in the target.",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The fragment 'It' is interpreted as 'It is supplied when the internet is connected.'"
  },
  "remaining_uncertainty": [
    "The fragment 'It' could potentially refer to other parts of the text, but the closest and most relevant context is 'It is supplied when the internet is connected.'"
  ]
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "reference_mismatch",
    "expected": "It",
    "actual": "internet-at-home:P003-S02"
  }
]
~~~

Returned source ID internet-at-home:P003-S02; original span {'char_start': 668, 'char_end': 714, 'byte_start': 677, 'byte_end': 723, 'line_start': 17, 'line_end': 17}; whitespace-only=False.

~~~text
It is supplied when the internet is connected.
~~~


## D02 — diagnostic

### A

[Full request](pilot-001/04-D02-A/request.body) · [Raw response](pilot-001/04-D02-A/response.body) · [Metadata](pilot-001/04-D02-A/metadata.json) · [Validation](pilot-001/04-D02-A/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "connection-catch-up:P010-S01",
  "possible_antecedents": [
    {
      "reading": "that",
      "fragment_ids": [
        "connection-catch-up:P010-S01"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The fragment 'that' is directly referenced within the sentence 'Sales: Okay, let's take that forward.'",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The fragment 'that' refers to the phrase 'that forward' in the sentence 'Sales: Okay, let's take that forward.'"
  },
  "remaining_uncertainty": [
    "The sentence structure does not provide additional context for the use of 'that'."
  ]
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "reference_mismatch",
    "expected": "that",
    "actual": "connection-catch-up:P010-S01"
  }
]
~~~

Returned source ID connection-catch-up:P010-S01; original span {'char_start': 1421, 'char_end': 1458, 'byte_start': 1421, 'byte_end': 1458, 'line_start': 31, 'line_end': 31}; whitespace-only=False.

~~~text
Sales: Okay, let's take that forward.
~~~

### B

[Full request](pilot-001/05-D02-B/request.body) · [Raw response](pilot-001/05-D02-B/response.body) · [Metadata](pilot-001/05-D02-B/metadata.json) · [Validation](pilot-001/05-D02-B/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "connection-catch-up:P010-S01",
  "possible_antecedents": [
    {
      "reading": "the actual connection date",
      "fragment_ids": [
        "connection-catch-up:P009-S02"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The reference 'that' in 'Sales: Okay, let's take that forward.' is resolved to 'the actual connection date' from the previous sentence, as indicated by the text 'Date should be the actual connection date, not whenever someone remembered to press the button.'",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The reference 'that' in the sentence 'Sales: Okay, let's take that forward.' is clearly referring to 'the actual connection date' mentioned in the previous sentence."
  },
  "remaining_uncertainty": [
    "The text does not provide any information about the connection date being forward or related to the sales process."
  ]
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "reference_mismatch",
    "expected": "that",
    "actual": "connection-catch-up:P010-S01"
  }
]
~~~

Returned source ID connection-catch-up:P009-S02; original span {'char_start': 1324, 'char_end': 1419, 'byte_start': 1324, 'byte_end': 1419, 'line_start': 28, 'line_end': 29}; whitespace-only=False.

~~~text
Date should be the actual
connection date, not whenever someone remembered to press the button.
~~~

### C

[Full request](pilot-001/06-D02-C/request.body) · [Raw response](pilot-001/06-D02-C/response.body) · [Metadata](pilot-001/06-D02-C/metadata.json) · [Validation](pilot-001/06-D02-C/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "that",
  "possible_antecedents": [
    {
      "reading": "the actual connection date",
      "fragment_ids": [
        "connection-catch-up:P009-S02"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The reference 'that' is resolved to 'the actual connection date' from the fragment 'connection-catch-up:P009-S02'.",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The actual connection date is being discussed."
  },
  "remaining_uncertainty": [
    "The fragment does not provide context for the 'that' referring to a different date."
  ]
}
~~~

Mechanical errors:

~~~json
[]
~~~

Returned source ID connection-catch-up:P009-S02; original span {'char_start': 1324, 'char_end': 1419, 'byte_start': 1324, 'byte_end': 1419, 'line_start': 28, 'line_end': 29}; whitespace-only=False.

~~~text
Date should be the actual
connection date, not whenever someone remembered to press the button.
~~~


## S01 — additional, mechanically selected

### A

[Full request](pilot-001/07-S01-A/request.body) · [Raw response](pilot-001/07-S01-A/response.body) · [Metadata](pilot-001/07-S01-A/metadata.json) · [Validation](pilot-001/07-S01-A/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "checking-the-first-connections:P002-S05",
  "possible_antecedents": [
    {
      "reading": "it still has giga in places.",
      "fragment_ids": [
        "checking-the-first-connections:P002-S05"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The reference text 'it still has giga in places.' is clearly referring to 'it' in the target fragment, which is used in the context of the sales sheet.",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The assertion is clear that 'it' refers to 'giga in places' in the context of the sales sheet."
  },
  "remaining_uncertainty": []
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "reference_mismatch",
    "expected": "it",
    "actual": "checking-the-first-connections:P002-S05"
  }
]
~~~

Returned source ID checking-the-first-connections:P002-S05; original span {'char_start': 352, 'char_end': 429, 'byte_start': 352, 'byte_end': 429, 'line_start': 8, 'line_end': 8}; whitespace-only=False.

~~~text
We should use the same names on the sales sheet; it still has giga in places.
~~~

### B

[Full request](pilot-001/08-S01-B/request.body) · [Raw response](pilot-001/08-S01-B/response.body) · [Metadata](pilot-001/08-S01-B/metadata.json) · [Validation](pilot-001/08-S01-B/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "checking-the-first-connections:P002-S05",
  "possible_antecedents": [
    {
      "reading": "it still has giga in places",
      "fragment_ids": [
        "checking-the-first-connections:P002-S05"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The fragment 'it still has giga in places' is the only one that provides a clear antecedent for the reference 'it'. The text 'We should use the same names on the sales sheet; it still has giga in places.' directly refers to 'it' as 'it still has giga in places'.",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The assertion is clear as 'it' is directly referenced in the sentence 'We should use the same names on the sales sheet; it still has giga in places.'"
  },
  "remaining_uncertainty": [
    "The text does not provide additional context or information about the 'it' that is being referred to."
  ]
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "reference_mismatch",
    "expected": "it",
    "actual": "checking-the-first-connections:P002-S05"
  }
]
~~~

Returned source ID checking-the-first-connections:P002-S05; original span {'char_start': 352, 'char_end': 429, 'byte_start': 352, 'byte_end': 429, 'line_start': 8, 'line_end': 8}; whitespace-only=False.

~~~text
We should use the same names on the sales sheet; it still has giga in places.
~~~

### C

[Full request](pilot-001/09-S01-C/request.body) · [Raw response](pilot-001/09-S01-C/response.body) · [Metadata](pilot-001/09-S01-C/metadata.json) · [Validation](pilot-001/09-S01-C/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "checking-the-first-connections:P002-S05",
  "possible_antecedents": [
    {
      "reading": "The monthly amount was 250.",
      "fragment_ids": [
        "checking-the-first-connections:P002-S03"
      ]
    },
    {
      "reading": "Giga with the fixed address showed 480.",
      "fragment_ids": [
        "checking-the-first-connections:P002-S04"
      ]
    },
    {
      "reading": "We should use the same names on the sales sheet; it still has giga in places.",
      "fragment_ids": [
        "checking-the-first-connections:P002-S05"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The reference 'it' in the target sentence is most likely referring to 'it' in the previous sentence 'We should use the same names on the sales sheet; it still has giga in places.' because it maintains the context of the discussion about the sales sheet and the presence of 'giga'.",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The reference 'it' in the target sentence is interpreted as referring to 'it' in the previous sentence 'We should use the same names on the sales sheet; it still has giga in places.'"
  },
  "remaining_uncertainty": [
    "The reference could also be referring to the 'monthly amount' mentioned earlier, but the context of the discussion about the sales sheet and the presence of 'giga' in the previous sentence provides a stronger indication."
  ]
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "schema",
    "path": [
      "possible_antecedents"
    ],
    "message": "[{'reading': 'The monthly amount was 250.', 'fragment_ids': ['checking-the-first-connections:P002-S03']}, {'reading': 'Giga with the fixed address showed 480.', 'fragment_ids': ['checking-the-first-connections:P002-S04']}, {'reading': 'We should use the same names on the sales sheet; it still has giga in places.', 'fragment_ids': ['checking-the-first-connections:P002-S05']}] is too long"
  },
  {
    "kind": "reference_mismatch",
    "expected": "it",
    "actual": "checking-the-first-connections:P002-S05"
  }
]
~~~

Returned source ID checking-the-first-connections:P002-S03; original span {'char_start': 284, 'char_end': 311, 'byte_start': 284, 'byte_end': 311, 'line_start': 7, 'line_end': 7}; whitespace-only=False.

~~~text
The monthly amount was 250.
~~~

Returned source ID checking-the-first-connections:P002-S04; original span {'char_start': 312, 'char_end': 351, 'byte_start': 312, 'byte_end': 351, 'line_start': 7, 'line_end': 7}; whitespace-only=False.

~~~text
Giga with the fixed address showed 480.
~~~

Returned source ID checking-the-first-connections:P002-S05; original span {'char_start': 352, 'char_end': 429, 'byte_start': 352, 'byte_end': 429, 'line_start': 8, 'line_end': 8}; whitespace-only=False.

~~~text
We should use the same names on the sales sheet; it still has giga in places.
~~~


## S02 — additional, mechanically selected

### A

[Full request](pilot-001/10-S02-A/request.body) · [Raw response](pilot-001/10-S02-A/response.body) · [Metadata](pilot-001/10-S02-A/metadata.json) · [Validation](pilot-001/10-S02-A/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "checking-the-first-connections:P003-S01",
  "possible_antecedents": [
    {
      "reading": "the address",
      "fragment_ids": [
        "checking-the-first-connections:P003-S01"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The reference text 'that' is resolved to 'the address' as it is the closest and most logical antecedent within the given fragment.",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The assertion is clear that the person chose the address with the slower connection and requested a faster package."
  },
  "remaining_uncertainty": [
    "The identity of the person making the choice and the exact nature of the connections (e.g., internet, delivery) are not specified."
  ]
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "reference_mismatch",
    "expected": "that",
    "actual": "checking-the-first-connections:P003-S01"
  }
]
~~~

Returned source ID checking-the-first-connections:P003-S01; original span {'char_start': 431, 'char_end': 520, 'byte_start': 431, 'byte_end': 520, 'line_start': 10, 'line_end': 11}; whitespace-only=False.

~~~text
I chose the address that only has the slower connection and asked for the faster
package.
~~~

### B

[Full request](pilot-001/11-S02-B/request.body) · [Raw response](pilot-001/11-S02-B/response.body) · [Metadata](pilot-001/11-S02-B/metadata.json) · [Validation](pilot-001/11-S02-B/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "that",
  "possible_antecedents": [
    {
      "reading": "the address that only has the slower connection and asked for the faster package.",
      "fragment_ids": [
        "checking-the-first-connections:P003-S01"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The reference 'that' is resolved to the sentence fragment 'the address that only has the slower connection and asked for the faster package.' from the target occurrence.",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The assertion is clear as the reference is resolved to a specific sentence fragment."
  },
  "remaining_uncertainty": [
    "The remaining uncertainty is empty as the supplied text provides sufficient context to resolve the reference."
  ]
}
~~~

Mechanical errors:

~~~json
[]
~~~

Returned source ID checking-the-first-connections:P003-S01; original span {'char_start': 431, 'char_end': 520, 'byte_start': 431, 'byte_end': 520, 'line_start': 10, 'line_end': 11}; whitespace-only=False.

~~~text
I chose the address that only has the slower connection and asked for the faster
package.
~~~

### C

[Full request](pilot-001/12-S02-C/request.body) · [Raw response](pilot-001/12-S02-C/response.body) · [Metadata](pilot-001/12-S02-C/metadata.json) · [Validation](pilot-001/12-S02-C/validation.json)

Complete parsed model reading:

~~~json
{
  "reference": "checking-the-first-connections:P003-S01",
  "possible_antecedents": [
    {
      "reading": "the address that only has the slower connection",
      "fragment_ids": [
        "checking-the-first-connections:P003-S01"
      ]
    }
  ],
  "resolution": "resolved",
  "explanation": "The reference fragment 'that' is resolved to 'the address that only has the slower connection' as it is the only clear antecedent within the scope of the provided fragments.",
  "assertion_interpretation": {
    "status": "clear",
    "summary": "The speaker chose the address with the slower connection and requested a faster package."
  },
  "remaining_uncertainty": []
}
~~~

Mechanical errors:

~~~json
[
  {
    "kind": "reference_mismatch",
    "expected": "that",
    "actual": "checking-the-first-connections:P003-S01"
  }
]
~~~

Returned source ID checking-the-first-connections:P003-S01; original span {'char_start': 431, 'char_end': 520, 'byte_start': 431, 'byte_end': 520, 'line_start': 10, 'line_end': 11}; whitespace-only=False.

~~~text
I chose the address that only has the slower connection and asked for the faster
package.
~~~
