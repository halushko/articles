# Literal expression proposals

These are not canonical entities or confirmed actions. Source occurrence is mechanical; role/type/meaning remains unverified. Repeated labels are not merged.

## Mention proposals

| Record | Task | Expression | Original character ranges |
| --- | --- | --- | --- |
| M0000 | P001-mentions | next shift | 106:116 |
| M0001 | P001-mentions | personal chat | 156:169 |
| M0002 | P002-mentions | customer | 416:424 |
| M0003 | P002-mentions | flat | 283:287 |
| M0004 | P002-mentions | building | 303:311 |
| M0005 | P002-mentions | same person | 260:271 |
| M0006 | P002-mentions | different entrance | 361:379 |
| M0007 | P002-mentions | duplicate | 401:410 |
| M0008 | P002-mentions | we | 454:456 |
| M0009 | P003-mentions | buildings | 546:555 |
| M0010 | P003-mentions | white IP | 642:650 |
| M0011 | P003-mentions | customer | 677:685 |
| M0012 | P003-mentions | gigabit | 478:485 |
| M0013 | P003-mentions | internal note | 769:782 |
| M0014 | P004-mentions | form | 801:805 |
| M0015 | P004-mentions | customer | 969:977 |
| M0016 | P004-mentions | request | 952:959 |
| M0017 | P004-mentions | technical check | 869:884 |
| M0018 | P004-mentions | network | 893:900 |
| M0019 | P004-mentions | engineer | 1080:1088 |
| M0020 | P006-mentions | contract | 1318:1326 |
| M0021 | P006-mentions | money | 1331:1336 |
| M0022 | P006-mentions | connection | 1358:1368 |
| M0023 | P006-mentions | payment | 1390:1397 |
| M0024 | P006-mentions | invoice | 1487:1494 |
| M0025 | P006-mentions | bank | 1417:1421 |
| M0026 | P006-mentions | provider | 1437:1445 |
| M0027 | P007-mentions | applications | 1779:1791 |
| M0028 | P007-mentions | internet | 1611:1619 |
| M0029 | P007-mentions | static address | 1634:1648 |
| M0030 | P007-mentions | network | 1663:1670 |
| M0031 | P007-mentions | new applications | 1775:1791 |
| M0032 | P007-mentions | team | 1899:1903 |
| M0033 | P007-mentions | all services | 1812:1824 |
| M0034 | P007-mentions | end-of-shift list | 1537:1554 |
| M0035 | P007-mentions | next shift | 1724:1734 |
| M0036 | P007-mentions | sheet | 1877:1882 |
| M0037 | P008-mentions | Customer-facing notes | 1957:1978 |
| M0038 | P008-mentions | Customer | 1957:1965 |
## Action-expression proposals

| Record | Task | Expression | Original character ranges |
| --- | --- | --- | --- |
| A0000 | P002-actions | Take the request | 172:188 |
| A0001 | P002-actions | Check the flat | 273:287 |
| A0002 | P002-actions | The customer can correct | 412:436 |
| A0003 | P004-actions | The date on the form | 785:805 |
| A0004 | P008-actions | Customer-facing notes | 1957:1978 |

## Unaligned responses

Nothing is silently fixed; full raw answers remain in READINGS.md.

### P001-mentions

~~~json
[
  {
    "raw_line": "Pilot desk sheet",
    "attempted_expression": "Pilot desk sheet",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P001-actions

~~~json
[
  {
    "raw_line": "Use short expressions copied from the text, one per line.",
    "attempted_expression": "Use short expressions copied from the text",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Use short expressions copied from the text, one per line.",
    "attempted_expression": "one per line.",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "None",
    "attempted_expression": "None",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P002-actions

~~~json
[
  {
    "raw_line": "Check the building",
    "attempted_expression": "Check the building",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "We have already had",
    "attempted_expression": "We have already had",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P003-actions

~~~json
[
  {
    "raw_line": "Check the address",
    "attempted_expression": "Check the address",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Send the lower option back",
    "attempted_expression": "Send the lower option back",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Agree a different package",
    "attempted_expression": "Agree a different package",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P004-actions

~~~json
[
  {
    "raw_line": "The date from the technical check",
    "attempted_expression": "The date from the technical check",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Put the agreed window on the request",
    "attempted_expression": "Put the agreed window on the request",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "For remote work there is still a promised time",
    "attempted_expression": "For remote work there is still a promised time",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P005-actions

~~~json
[
  {
    "raw_line": "reschedule",
    "attempted_expression": "reschedule",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "keep old arrangement",
    "attempted_expression": "keep old arrangement",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "none",
    "attempted_expression": "none",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P006-actions

~~~json
[
  {
    "raw_line": "Check the invoice",
    "attempted_expression": "Check the invoice",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Pass the connection",
    "attempted_expression": "Pass the connection",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Red payment attempt",
    "attempted_expression": "Red payment attempt",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P007-mentions

~~~json
[
  {
    "raw_line": "Participants: None",
    "attempted_expression": "None",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P007-actions

~~~json
[
  {
    "raw_line": "Mark the application connected",
    "attempted_expression": "Mark the application connected",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Put follow-up in the comment",
    "attempted_expression": "Put follow-up in the comment",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Pass to next shift",
    "attempted_expression": "Pass to next shift",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Use \"all services\" for completion",
    "attempted_expression": "Use \"all services\" for completion",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Not updated the sheet yet",
    "attempted_expression": "Not updated the sheet yet",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P008-mentions

~~~json
[
  {
    "raw_line": "Desk notes",
    "attempted_expression": "Desk notes",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Equipment details",
    "attempted_expression": "Equipment details",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Shift handover",
    "attempted_expression": "Shift handover",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Calling back",
    "attempted_expression": "Calling back",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Delay",
    "attempted_expression": "Delay",
    "reason": "no_exact_original_substring"
  },
  {
    "raw_line": "Changed date",
    "attempted_expression": "Changed date",
    "reason": "no_exact_original_substring"
  }
]
~~~

### P008-actions

~~~json
[
  {
    "raw_line": "Desk notes",
    "attempted_expression": "Desk notes",
    "reason": "no_exact_original_substring"
  }
]
~~~
