# Full reader tasks and answers

Unchanged source/question/content; IDs below are external bookkeeping, not included in the model messages.

| Task | Seconds | Input tokens | Output tokens | Transport/termination errors |
| --- | ---: | ---: | ---: | --- |
| P001-mentions | 14.930 | 101 | 11 | 0 |
| P001-actions | 1.804 | 97 | 14 | 0 |
| P002-mentions | 3.053 | 133 | 16 | 0 |
| P002-actions | 2.517 | 129 | 22 | 0 |
| P003-mentions | 4.700 | 137 | 15 | 0 |
| P003-actions | 4.091 | 133 | 16 | 0 |
| P004-mentions | 7.176 | 138 | 14 | 0 |
| P004-actions | 6.087 | 134 | 31 | 0 |
| P005-mentions | 3.132 | 116 | 2 | 0 |
| P005-actions | 2.436 | 112 | 9 | 0 |
| P006-mentions | 4.452 | 115 | 14 | 0 |
| P006-actions | 3.178 | 111 | 12 | 0 |
| P007-mentions | 9.929 | 163 | 35 | 0 |
| P007-actions | 6.295 | 159 | 31 | 0 |
| P008-mentions | 6.072 | 113 | 24 | 0 |
| P008-actions | 1.733 | 109 | 7 | 0 |
| followup-Q0050 | 3.206 | 106 | 9 | 0 |
| followup-Q0002 | 4.602 | 105 | 12 | 0 |
| followup-Q0051 | 3.634 | 102 | 8 | 0 |

## P001-mentions

Source: front-desk; {'char_start': 35, 'char_end': 170, 'byte_start': 37, 'byte_end': 172, 'line_start': 3, 'line_end': 4}.

~~~text
Copied from the pilot desk sheet, 24 November. Please add anything the next shift
needs rather than leaving it only in a personal chat.
~~~

Question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full answer:

~~~text
Pilot desk sheet
next shift
personal chat
~~~

[Request](run/P001-mentions/request.body) · [Raw envelope](run/P001-mentions/response.body) · [Metrics/errors](run/P001-mentions/metadata.json)

## P001-actions

Source: front-desk; {'char_start': 35, 'char_end': 170, 'byte_start': 37, 'byte_end': 172, 'line_start': 3, 'line_end': 4}.

~~~text
Copied from the pilot desk sheet, 24 November. Please add anything the next shift
needs rather than leaving it only in a personal chat.
~~~

Question: Which actions are described here, if any? Use short expressions copied from the text, one per line. If none are described, say so.

Full answer:

~~~text
Use short expressions copied from the text, one per line.
None
~~~

[Request](run/P001-actions/request.body) · [Raw envelope](run/P001-actions/response.body) · [Metrics/errors](run/P001-actions/metadata.json)

## P002-mentions

Source: front-desk; {'char_start': 172, 'char_end': 472, 'byte_start': 174, 'byte_end': 474, 'line_start': 6, 'line_end': 9}.

~~~text
Take the request when you start dealing with it, otherwise two of us end up
calling the same person. Check the flat as well as the building. We have already
had an address come back with a different entrance and it looked like a duplicate.
The customer can correct the details when we ask a question.
~~~

Question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full answer:

~~~text
customer
flat
building
same person
different entrance
duplicate
we
~~~

[Request](run/P002-mentions/request.body) · [Raw envelope](run/P002-mentions/response.body) · [Metrics/errors](run/P002-mentions/metadata.json)

## P002-actions

Source: front-desk; {'char_start': 172, 'char_end': 472, 'byte_start': 174, 'byte_end': 474, 'line_start': 6, 'line_end': 9}.

~~~text
Take the request when you start dealing with it, otherwise two of us end up
calling the same person. Check the flat as well as the building. We have already
had an address come back with a different entrance and it looked like a duplicate.
The customer can correct the details when we ask a question.
~~~

Question: Which actions are described here, if any? Use short expressions copied from the text, one per line. If none are described, say so.

Full answer:

~~~text
Take the request
Check the flat
Check the building
We have already had
The customer can correct
~~~

[Request](run/P002-actions/request.body) · [Raw envelope](run/P002-actions/response.body) · [Metrics/errors](run/P002-actions/metadata.json)

## P003-mentions

Source: front-desk; {'char_start': 474, 'char_end': 783, 'byte_start': 476, 'byte_end': 785, 'line_start': 11, 'line_end': 14}.

~~~text
The gigabit selection is a wish until the address has been checked. For buildings
where we only have a hundred, call or send the lower option back. Do the same for
the white IP if it is unavailable. The customer needs to see the new monthly
amount. Avoid agreeing a different package only in an internal note.
~~~

Question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full answer:

~~~text
buildings
white IP
customer
gigabit
internal note
~~~

[Request](run/P003-mentions/request.body) · [Raw envelope](run/P003-mentions/response.body) · [Metrics/errors](run/P003-mentions/metadata.json)

## P003-actions

Source: front-desk; {'char_start': 474, 'char_end': 783, 'byte_start': 476, 'byte_end': 785, 'line_start': 11, 'line_end': 14}.

~~~text
The gigabit selection is a wish until the address has been checked. For buildings
where we only have a hundred, call or send the lower option back. Do the same for
the white IP if it is unavailable. The customer needs to see the new monthly
amount. Avoid agreeing a different package only in an internal note.
~~~

Question: Which actions are described here, if any? Use short expressions copied from the text, one per line. If none are described, say so.

Full answer:

~~~text
Check the address
Send the lower option back
Agree a different package
~~~

[Request](run/P003-actions/request.body) · [Raw envelope](run/P003-actions/response.body) · [Metrics/errors](run/P003-actions/metadata.json)

## P004-mentions

Source: front-desk; {'char_start': 785, 'char_end': 1089, 'byte_start': 787, 'byte_end': 1091, 'line_start': 16, 'line_end': 19}.

~~~text
The date on the form is the day the person would like us to come. The date from
the technical check is when network think it can be done. Put the agreed window
on the request once the customer has accepted. For remote work there is still a
promised time, even though nobody needs to wait for an engineer.
~~~

Question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full answer:

~~~text
form
customer
request
technical check
network
engineer
~~~

[Request](run/P004-mentions/request.body) · [Raw envelope](run/P004-mentions/response.body) · [Metrics/errors](run/P004-mentions/metadata.json)

## P004-actions

Source: front-desk; {'char_start': 785, 'char_end': 1089, 'byte_start': 787, 'byte_end': 1091, 'line_start': 16, 'line_end': 19}.

~~~text
The date on the form is the day the person would like us to come. The date from
the technical check is when network think it can be done. Put the agreed window
on the request once the customer has accepted. For remote work there is still a
promised time, even though nobody needs to wait for an engineer.
~~~

Question: Which actions are described here, if any? Use short expressions copied from the text, one per line. If none are described, say so.

Full answer:

~~~text
The date on the form
The date from the technical check
Put the agreed window on the request
For remote work there is still a promised time
~~~

[Request](run/P004-actions/request.body) · [Raw envelope](run/P004-actions/response.body) · [Metrics/errors](run/P004-actions/metadata.json)

## P005-mentions

Source: front-desk; {'char_start': 1091, 'char_end': 1307, 'byte_start': 1093, 'byte_end': 1309, 'line_start': 21, 'line_end': 23}.

~~~text
When moving a slot, write the reason for the customer. A note saying "rescheduled"
does not tell them whether they need to be home tomorrow. Keep the old arrangement
visible for the next person who opens the request.
~~~

Question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full answer:

~~~text
None
~~~

[Request](run/P005-mentions/request.body) · [Raw envelope](run/P005-mentions/response.body) · [Metrics/errors](run/P005-mentions/metadata.json)

## P005-actions

Source: front-desk; {'char_start': 1091, 'char_end': 1307, 'byte_start': 1093, 'byte_end': 1309, 'line_start': 21, 'line_end': 23}.

~~~text
When moving a slot, write the reason for the customer. A note saying "rescheduled"
does not tell them whether they need to be home tomorrow. Keep the old arrangement
visible for the next person who opens the request.
~~~

Question: Which actions are described here, if any? Use short expressions copied from the text, one per line. If none are described, say so.

Full answer:

~~~text
reschedule
keep old arrangement
none
~~~

[Request](run/P005-actions/request.body) · [Raw envelope](run/P005-actions/response.body) · [Metrics/errors](run/P005-actions/metadata.json)

## P006-mentions

Source: front-desk; {'char_start': 1309, 'char_end': 1527, 'byte_start': 1311, 'byte_end': 1529, 'line_start': 25, 'line_end': 27}.

~~~text
Once the contract and money are sorted, pass the connection for execution. A red
payment attempt can mean a bank rejection or a provider problem. If they paid
already, check the invoice before asking them to repeat it.
~~~

Question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full answer:

~~~text
contract
money
connection
payment
invoice
bank
provider
~~~

[Request](run/P006-mentions/request.body) · [Raw envelope](run/P006-mentions/response.body) · [Metrics/errors](run/P006-mentions/metadata.json)

## P006-actions

Source: front-desk; {'char_start': 1309, 'char_end': 1527, 'byte_start': 1311, 'byte_end': 1529, 'line_start': 25, 'line_end': 27}.

~~~text
Once the contract and money are sorted, pass the connection for execution. A red
payment attempt can mean a bank rejection or a provider problem. If they paid
already, check the invoice before asking them to repeat it.
~~~

Question: Which actions are described here, if any? Use short expressions copied from the text, one per line. If none are described, say so.

Full answer:

~~~text
Check the invoice
Pass the connection
Red payment attempt
~~~

[Request](run/P006-actions/request.body) · [Raw envelope](run/P006-actions/response.body) · [Metrics/errors](run/P006-actions/metadata.json)

## P007-mentions

Source: front-desk; {'char_start': 1529, 'char_end': 1955, 'byte_start': 1531, 'byte_end': 1957, 'line_start': 29, 'line_end': 34}.

~~~text
For the end-of-shift list we have been marking the application connected when
the internet works. If the static address is still with network, put the follow-up
in the comment and pass it to the next shift. Please don't lose these in the pile
of new applications. The new terms use "all services" for completion; I have not
updated this bit of the sheet yet because the team still asks which screen they
are supposed to close.
~~~

Question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full answer:

~~~text
Participants: None
Objects: applications, internet, static address, network, new applications, team
Labels: all services, end-of-shift list, next shift, sheet
~~~

[Request](run/P007-mentions/request.body) · [Raw envelope](run/P007-mentions/response.body) · [Metrics/errors](run/P007-mentions/metadata.json)

## P007-actions

Source: front-desk; {'char_start': 1529, 'char_end': 1955, 'byte_start': 1531, 'byte_end': 1957, 'line_start': 29, 'line_end': 34}.

~~~text
For the end-of-shift list we have been marking the application connected when
the internet works. If the static address is still with network, put the follow-up
in the comment and pass it to the next shift. Please don't lose these in the pile
of new applications. The new terms use "all services" for completion; I have not
updated this bit of the sheet yet because the team still asks which screen they
are supposed to close.
~~~

Question: Which actions are described here, if any? Use short expressions copied from the text, one per line. If none are described, say so.

Full answer:

~~~text
Mark the application connected
Put follow-up in the comment
Pass to next shift
Use "all services" for completion
Not updated the sheet yet
~~~

[Request](run/P007-actions/request.body) · [Raw envelope](run/P007-actions/response.body) · [Metrics/errors](run/P007-actions/metadata.json)

## P008-mentions

Source: front-desk; {'char_start': 1957, 'char_end': 2170, 'byte_start': 1959, 'byte_end': 2172, 'line_start': 36, 'line_end': 38}.

~~~text
Customer-facing notes and our own comments are different fields. Anything about
calling back, a delay or a changed date needs to reach the customer. Equipment
details and shift handover can stay in the desk notes.
~~~

Question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full answer:

~~~text
Customer-facing notes
Desk notes
Equipment details
Shift handover
Customer
Calling back
Delay
Changed date
~~~

[Request](run/P008-mentions/request.body) · [Raw envelope](run/P008-mentions/response.body) · [Metrics/errors](run/P008-mentions/metadata.json)

## P008-actions

Source: front-desk; {'char_start': 1957, 'char_end': 2170, 'byte_start': 1959, 'byte_end': 2172, 'line_start': 36, 'line_end': 38}.

~~~text
Customer-facing notes and our own comments are different fields. Anything about
calling back, a delay or a changed date needs to reach the customer. Equipment
details and shift handover can stay in the desk notes.
~~~

Question: Which actions are described here, if any? Use short expressions copied from the text, one per line. If none are described, say so.

Full answer:

~~~text
Customer-facing notes
Desk notes
~~~

[Request](run/P008-actions/request.body) · [Raw envelope](run/P008-actions/response.body) · [Metrics/errors](run/P008-actions/metadata.json)

## followup-Q0050

Source: front-desk; {'char_start': 35, 'char_end': 272, 'byte_start': 37, 'byte_end': 274, 'line_start': 3, 'line_end': 7}.

~~~text
Copied from the pilot desk sheet, 24 November. Please add anything the next shift
needs rather than leaving it only in a personal chat.

Take the request when you start dealing with it, otherwise two of us end up
calling the same person.
~~~

Question: What does occurrence 1 of ‘it’ in sentence 2 refer to?

Full answer:

~~~text
It refers to dealing with the requests.
~~~

[Request](run/followup-Q0050/request.body) · [Raw envelope](run/followup-Q0050/response.body) · [Metrics/errors](run/followup-Q0050/metadata.json)

## followup-Q0002

Source: close-on-connection; {'char_start': 189, 'char_end': 478, 'byte_start': 191, 'byte_end': 480, 'line_start': 6, 'line_end': 9}.

~~~text
The operator currently has to look at a working internet connection while the
request is still open. This makes the queue look like we have missed the connection
and the next shift calls the subscriber again. We'd like the request to finish
automatically when internet activation succeeds.
~~~

Question: What does this text say about ‘next shift’, if anything?

Full answer:

~~~text
It refers to the next shift calling the subscriber again.
~~~

[Request](run/followup-Q0002/request.body) · [Raw envelope](run/followup-Q0002/response.body) · [Metrics/errors](run/followup-Q0002/metadata.json)

## followup-Q0051

Source: front-desk; {'char_start': 82, 'char_end': 312, 'byte_start': 84, 'byte_end': 314, 'line_start': 3, 'line_end': 7}.

~~~text
Please add anything the next shift
needs rather than leaving it only in a personal chat.

Take the request when you start dealing with it, otherwise two of us end up
calling the same person. Check the flat as well as the building.
~~~

Question: What does occurrence 1 of ‘it’ in sentence 2 refer to?

Full answer:

~~~text
It refers to taking the request.
~~~

[Request](run/followup-Q0051/request.body) · [Raw envelope](run/followup-Q0051/response.body) · [Metrics/errors](run/followup-Q0051/metadata.json)
