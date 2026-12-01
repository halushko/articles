# Experiment 003 — saved-response review

Automatic technical view only. Semantic judgments belong to the separately labelled agent assessment and require human verification.

| Request | Wall s | Input tokens | Output tokens | JSON | Schema | Exact citations | Claims with target evidence | Errors |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | ---: |
| A/T01 | 67.499 | 1221 | 537 | True | True | 5/5 | 1/1 | 0 |
| A/T02 | 25.628 | 1164 | 324 | True | True | 2/4 | 1/1 | 2 |
| B/T01 | 41.076 | 1221 | 516 | True | True | 5/5 | 1/1 | 0 |
| C/T01 | 25.297 | 1493 | 301 | True | True | 3/3 | 1/1 | 0 |
| B/T02 | 27.740 | 1164 | 324 | True | True | 2/4 | 1/1 | 2 |
| C/T02 | 27.979 | 1419 | 281 | True | True | 3/3 | 1/1 | 0 |

## T01

### A

Raw artifacts: execution/pilot-001/01-A-T01/.

Errors:

~~~json
[]
~~~

Claim A/T01/C01:

~~~json
{
  "participant": "front-desk",
  "action": "mark",
  "object": "application connected",
  "condition": "internet works",
  "result": "end-of-shift list",
  "negation": null,
  "modality": "assertion",
  "reference_resolutions": [
    {
      "mention": "internet works",
      "resolution": "the internet works",
      "evidence": [
        {
          "source_id": "front-desk:P007-S01",
          "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
        },
        {
          "source_id": "T01:local",
          "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works. If the static address is still with network, put the follow-up\nin the comment and pass it to the next shift. Please don't lose these in the pile\nof new applications. The new terms use \"all services\" for completion; I have not\nupdated this bit of the sheet yet because the team still asks which screen they\nare supposed to close."
        }
      ]
    }
  ],
  "evidence": [
    {
      "source_id": "front-desk:P007-S01",
      "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
    },
    {
      "source_id": "T01:local",
      "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works. If the static address is still with network, put the follow-up\nin the comment and pass it to the next shift. Please don't lose these in the pile\nof new applications. The new terms use \"all services\" for completion; I have not\nupdated this bit of the sheet yet because the team still asks which screen they\nare supposed to close."
    }
  ],
  "alternatives": [
    {
      "reading": "internet is working",
      "evidence": [
        {
          "source_id": "front-desk:P007-S01",
          "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
        }
      ]
    }
  ],
  "open_questions": [
    "What does 'network' refer to in the context of the end-of-shift list?"
  ]
}
~~~


### B

Raw artifacts: execution/pilot-001/03-B-T01/.

Errors:

~~~json
[]
~~~

Claim B/T01/C01:

~~~json
{
  "participant": "front-desk",
  "action": "mark",
  "object": "application connected",
  "condition": "internet works",
  "result": "end-of-shift list",
  "negation": null,
  "modality": "assertion",
  "reference_resolutions": [
    {
      "mention": "internet works",
      "resolution": "the internet works",
      "evidence": [
        {
          "source_id": "front-desk:P007-S01",
          "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
        },
        {
          "source_id": "T01:local",
          "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works. If the static address is still with network, put the follow-up\nin the comment and pass it to the next shift. Please don't lose these in the pile\nof new applications. The new terms use \"all services\" for completion; I have not\nupdated this bit of the sheet yet because the team still asks which screen they\nare supposed to close."
        }
      ]
    }
  ],
  "evidence": [
    {
      "source_id": "front-desk:P007-S01",
      "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
    },
    {
      "source_id": "T01:local",
      "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works. If the static address is still with network, put the follow-up\nin the comment and pass it to the next shift. Please don't lose these in the pile\nof new applications. The new terms use \"all services\" for completion; I have not\nupdated this bit of the sheet yet because the team still asks which screen they\nare supposed to close."
    }
  ],
  "alternatives": [
    {
      "reading": "internet is working",
      "evidence": [
        {
          "source_id": "front-desk:P007-S01",
          "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
        }
      ]
    }
  ],
  "open_questions": []
}
~~~


### C

Raw artifacts: execution/pilot-001/04-C-T01/.

Errors:

~~~json
[]
~~~

Claim C/T01/C01:

~~~json
{
  "participant": "Operations",
  "action": "write connected",
  "object": "shift list",
  "condition": "internet works",
  "result": "mark application connected",
  "negation": null,
  "modality": "assertion",
  "reference_resolutions": [
    {
      "mention": "connected",
      "resolution": "application connected",
      "evidence": [
        {
          "source_id": "front-desk:P007-S01",
          "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
        }
      ]
    }
  ],
  "evidence": [
    {
      "source_id": "front-desk:P007-S01",
      "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
    }
  ],
  "alternatives": [
    {
      "reading": "mark application connected",
      "evidence": [
        {
          "source_id": "front-desk:P007-S01",
          "quote": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
        }
      ]
    }
  ],
  "open_questions": [
    "Does 'connected' refer to the application or the internet connection?"
  ]
}
~~~


## T02

### A

Raw artifacts: execution/pilot-001/02-A-T02/.

Errors:

~~~json
[
  {
    "kind": "quote_not_in_declared_fragment",
    "claim_index": 0,
    "path": "evidence/1",
    "source_id": "T02:local"
  },
  {
    "kind": "quote_not_in_declared_fragment",
    "claim_index": 0,
    "path": "reference_resolutions/0/evidence/0",
    "source_id": "T02:local"
  }
]
~~~

Claim A/T02/C01:

~~~json
{
  "participant": "Sales",
  "action": "take forward",
  "object": "automatic close",
  "condition": "put into a card",
  "result": "date is the actual connection date",
  "negation": null,
  "modality": "assertion",
  "reference_resolutions": [
    {
      "mention": "connection date",
      "resolution": "actual connection date",
      "evidence": [
        {
          "source_id": "T02:local",
          "quote": "Date should be the actual connection date, not whenever someone remembered to press the button."
        }
      ]
    }
  ],
  "evidence": [
    {
      "source_id": "connection-catch-up:P010-S01",
      "quote": "Sales: Okay, let's take that forward."
    },
    {
      "source_id": "T02:local",
      "quote": "Operations: I'll put the automatic close into a card. Date should be the actual connection date, not whenever someone remembered to press the button."
    }
  ],
  "alternatives": [
    {
      "reading": "Sales: Okay, let's take that forward.",
      "evidence": [
        {
          "source_id": "connection-catch-up:P010-S01",
          "quote": "Sales: Okay, let's take that forward."
        }
      ]
    }
  ],
  "open_questions": []
}
~~~


### B

Raw artifacts: execution/pilot-001/05-B-T02/.

Errors:

~~~json
[
  {
    "kind": "quote_not_in_declared_fragment",
    "claim_index": 0,
    "path": "evidence/1",
    "source_id": "T02:local"
  },
  {
    "kind": "quote_not_in_declared_fragment",
    "claim_index": 0,
    "path": "reference_resolutions/0/evidence/0",
    "source_id": "T02:local"
  }
]
~~~

Claim B/T02/C01:

~~~json
{
  "participant": "Sales",
  "action": "take forward",
  "object": "automatic close",
  "condition": "put into a card",
  "result": "date is the actual connection date",
  "negation": null,
  "modality": "assertion",
  "reference_resolutions": [
    {
      "mention": "connection date",
      "resolution": "actual connection date",
      "evidence": [
        {
          "source_id": "T02:local",
          "quote": "Date should be the actual connection date, not whenever someone remembered to press the button."
        }
      ]
    }
  ],
  "evidence": [
    {
      "source_id": "connection-catch-up:P010-S01",
      "quote": "Sales: Okay, let's take that forward."
    },
    {
      "source_id": "T02:local",
      "quote": "Operations: I'll put the automatic close into a card. Date should be the actual connection date, not whenever someone remembered to press the button."
    }
  ],
  "alternatives": [
    {
      "reading": "Sales: Okay, let's take that forward.",
      "evidence": [
        {
          "source_id": "connection-catch-up:P010-S01",
          "quote": "Sales: Okay, let's take that forward."
        }
      ]
    }
  ],
  "open_questions": []
}
~~~


### C

Raw artifacts: execution/pilot-001/06-C-T02/.

Errors:

~~~json
[]
~~~

Claim C/T02/C01:

~~~json
{
  "participant": "Sales",
  "action": "take forward",
  "object": "automatic close",
  "condition": "put the automatic close into a card",
  "result": "take that forward",
  "negation": null,
  "modality": "assertion",
  "reference_resolutions": [
    {
      "mention": "connection date",
      "resolution": "actual connection date",
      "evidence": [
        {
          "source_id": "close-on-connection:P003-S01",
          "quote": "Please keep the connection date from the network result."
        }
      ]
    }
  ],
  "evidence": [
    {
      "source_id": "connection-catch-up:P010-S01",
      "quote": "Sales: Okay, let's take that forward."
    }
  ],
  "alternatives": [
    {
      "reading": "take that forward",
      "evidence": [
        {
          "source_id": "connection-catch-up:P010-S01",
          "quote": "Sales: Okay, let's take that forward."
        }
      ]
    }
  ],
  "open_questions": [
    "What is the connection date from the network result?"
  ]
}
~~~

