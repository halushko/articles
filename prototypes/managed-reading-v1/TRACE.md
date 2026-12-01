# Automatically selected followup traces

Mechanical routing, not validated semantic links. Every raw primary answer, gap reason, chosen source and followup is preserved. Agent judgments belong to REPORT.md, separately.

## Q0050 — reference

Original source fragment (front-desk:P001):

~~~text
Copied from the pilot desk sheet, 24 November. Please add anything the next shift
needs rather than leaving it only in a personal chat.
~~~

Primary question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full primary answer:

~~~text
Pilot desk sheet
next shift
personal chat
~~~

Registered gap: reference_unbound. Reason: lexical reference candidate; no referent binding recorded, not proof the reader failed.

Selected word: it; original mention span: {'char_start': 143, 'char_end': 145, 'byte_start': 145, 'byte_end': 147, 'line_start': 4, 'line_end': 4}. Whole target sentence with up to one predecessor/follower; no cross-document text.

Chosen original source (front-desk):

~~~text
Copied from the pilot desk sheet, 24 November. Please add anything the next shift
needs rather than leaving it only in a personal chat.

Take the request when you start dealing with it, otherwise two of us end up
calling the same person.
~~~

Followup question: What does occurrence 1 of ‘it’ in sentence 2 refer to?

Full answer:

~~~text
It refers to dealing with the requests.
~~~

Stored task: followup-Q0050. Final status: candidate_answer_recorded_unverified; semantic resolution accepted: false.

## Q0002 — object

Original source fragment (front-desk:P001):

~~~text
Copied from the pilot desk sheet, 24 November. Please add anything the next shift
needs rather than leaving it only in a personal chat.
~~~

Primary question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full primary answer:

~~~text
Pilot desk sheet
next shift
personal chat
~~~

Registered gap: object_description_unknown. Reason: literal mention recorded; no accepted description relation, which initial task did not request.

Literal label: next shift. All ranked block candidates:

1. close-on-connection:P002; corpus/close-on-connection.md; exact occurrences=1; start=189.
2. front-desk:P007; corpus/front-desk.md; exact occurrences=1; start=1529.
3. front-desk:P001; corpus/front-desk.md; exact occurrences=1; start=35.

Chosen original source (close-on-connection):

~~~text
The operator currently has to look at a working internet connection while the
request is still open. This makes the queue look like we have missed the connection
and the next shift calls the subscriber again. We'd like the request to finish
automatically when internet activation succeeds.
~~~

Followup question: What does this text say about ‘next shift’, if anything?

Full answer:

~~~text
It refers to the next shift calling the subscriber again.
~~~

Stored task: followup-Q0002. Final status: candidate_answer_recorded_unverified; semantic resolution accepted: false.

## Q0051 — reference

Original source fragment (front-desk:P002):

~~~text
Take the request when you start dealing with it, otherwise two of us end up
calling the same person. Check the flat as well as the building. We have already
had an address come back with a different entrance and it looked like a duplicate.
The customer can correct the details when we ask a question.
~~~

Primary question: Which participants, objects or labels are mentioned here, if any? Use short expressions copied from the text, one per line. If none are identifiable, say so.

Full primary answer:

~~~text
customer
flat
building
same person
different entrance
duplicate
we
~~~

Registered gap: reference_unbound. Reason: lexical reference candidate; no referent binding recorded, not proof the reader failed.

Selected word: it; original mention span: {'char_start': 217, 'char_end': 219, 'byte_start': 219, 'byte_end': 221, 'line_start': 6, 'line_end': 6}. Whole target sentence with up to one predecessor/follower; no cross-document text.

Chosen original source (front-desk):

~~~text
Please add anything the next shift
needs rather than leaving it only in a personal chat.

Take the request when you start dealing with it, otherwise two of us end up
calling the same person. Check the flat as well as the building.
~~~

Followup question: What does occurrence 1 of ‘it’ in sentence 2 refer to?

Full answer:

~~~text
It refers to taking the request.
~~~

Stored task: followup-Q0051. Final status: candidate_answer_recorded_unverified; semantic resolution accepted: false.
