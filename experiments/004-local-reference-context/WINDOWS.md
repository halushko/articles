# Selected targets and exact local windows

This is a source/request review, not expected answers. The model gets fragment IDs and ordered exact text, without original offsets, annotation or diagnostic tags. Gap fragments preserve original whitespace and any intervening blocks. Full position metadata: prepared/windows/. All 12 payloads are linked below.

## D01 — previously discussed diagnostic

Reference: It; source sentence ID: internet-at-home:P003-S02.

### A

[Complete request](requests/D01/A.json). Previous sentences: 0; shortfall: 0; paragraph crossing: False.

Ordered fragment IDs: internet-at-home:P003-S02.

~~~text
It is supplied when the internet is connected.
~~~

### B

[Complete request](requests/D01/B.json). Previous sentences: 1; shortfall: 0; paragraph crossing: False.

Ordered fragment IDs: internet-at-home:P003-S01, internet-at-home:P003-S01~internet-at-home:P003-S02, internet-at-home:P003-S02.

~~~text
A fixed public IPv4 address costs UAH 80 per month and can be added to either
package. It is supplied when the internet is connected.
~~~

### C

[Complete request](requests/D01/C.json). Previous sentences: 2; shortfall: 0; paragraph crossing: True.

Ordered fragment IDs: internet-at-home:P002-S04, internet-at-home:P002-S04~internet-at-home:P003-S01, internet-at-home:P003-S01, internet-at-home:P003-S01~internet-at-home:P003-S02, internet-at-home:P003-S02.

~~~text
We will not switch your package without asking.

A fixed public IPv4 address costs UAH 80 per month and can be added to either
package. It is supplied when the internet is connected.
~~~

## D02 — previously discussed diagnostic

Reference: that; source sentence ID: connection-catch-up:P010-S01.

### A

[Complete request](requests/D02/A.json). Previous sentences: 0; shortfall: 0; paragraph crossing: False.

Ordered fragment IDs: connection-catch-up:P010-S01.

~~~text
Sales: Okay, let's take that forward.
~~~

### B

[Complete request](requests/D02/B.json). Previous sentences: 1; shortfall: 0; paragraph crossing: True.

Ordered fragment IDs: connection-catch-up:P009-S02, connection-catch-up:P009-S02~connection-catch-up:P010-S01, connection-catch-up:P010-S01.

~~~text
Date should be the actual
connection date, not whenever someone remembered to press the button.

Sales: Okay, let's take that forward.
~~~

### C

[Complete request](requests/D02/C.json). Previous sentences: 2; shortfall: 0; paragraph crossing: True.

Ordered fragment IDs: connection-catch-up:P009-S01, connection-catch-up:P009-S01~connection-catch-up:P009-S02, connection-catch-up:P009-S02, connection-catch-up:P009-S02~connection-catch-up:P010-S01, connection-catch-up:P010-S01.

~~~text
Operations: I'll put the automatic close into a card. Date should be the actual
connection date, not whenever someone remembered to press the button.

Sales: Okay, let's take that forward.
~~~

## S01 — mechanically selected additional target

Reference: it; source sentence ID: checking-the-first-connections:P002-S05.

### A

[Complete request](requests/S01/A.json). Previous sentences: 0; shortfall: 0; paragraph crossing: False.

Ordered fragment IDs: checking-the-first-connections:P002-S05.

~~~text
We should use the same names on the sales sheet; it still has giga in places.
~~~

### B

[Complete request](requests/S01/B.json). Previous sentences: 1; shortfall: 0; paragraph crossing: False.

Ordered fragment IDs: checking-the-first-connections:P002-S04, checking-the-first-connections:P002-S04~checking-the-first-connections:P002-S05, checking-the-first-connections:P002-S05.

~~~text
Giga with the fixed address showed 480.
We should use the same names on the sales sheet; it still has giga in places.
~~~

### C

[Complete request](requests/S01/C.json). Previous sentences: 2; shortfall: 0; paragraph crossing: False.

Ordered fragment IDs: checking-the-first-connections:P002-S03, checking-the-first-connections:P002-S03~checking-the-first-connections:P002-S04, checking-the-first-connections:P002-S04, checking-the-first-connections:P002-S04~checking-the-first-connections:P002-S05, checking-the-first-connections:P002-S05.

~~~text
The monthly amount was 250. Giga with the fixed address showed 480.
We should use the same names on the sales sheet; it still has giga in places.
~~~

## S02 — mechanically selected additional target

Reference: that; source sentence ID: checking-the-first-connections:P003-S01.

### A

[Complete request](requests/S02/A.json). Previous sentences: 0; shortfall: 0; paragraph crossing: False.

Ordered fragment IDs: checking-the-first-connections:P003-S01.

~~~text
I chose the address that only has the slower connection and asked for the faster
package.
~~~

### B

[Complete request](requests/S02/B.json). Previous sentences: 1; shortfall: 0; paragraph crossing: True.

Ordered fragment IDs: checking-the-first-connections:P002-S05, checking-the-first-connections:P002-S05~checking-the-first-connections:P003-S01, checking-the-first-connections:P003-S01.

~~~text
We should use the same names on the sales sheet; it still has giga in places.

I chose the address that only has the slower connection and asked for the faster
package.
~~~

### C

[Complete request](requests/S02/C.json). Previous sentences: 2; shortfall: 0; paragraph crossing: True.

Ordered fragment IDs: checking-the-first-connections:P002-S04, checking-the-first-connections:P002-S04~checking-the-first-connections:P002-S05, checking-the-first-connections:P002-S05, checking-the-first-connections:P002-S05~checking-the-first-connections:P003-S01, checking-the-first-connections:P003-S01.

~~~text
Giga with the fixed address showed 480.
We should use the same names on the sales sheet; it still has giga in places.

I chose the address that only has the slower connection and asked for the faster
package.
~~~
