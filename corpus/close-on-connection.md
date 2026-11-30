# LINEA-17 — close the request when the connection works

Status: Proposed. Entered 30 November after the connection catch-up.
Owner: Operations. Acceptance wording still being discussed.

The operator currently has to look at a working internet connection while the
request is still open. This makes the queue look like we have missed the connection
and the next shift calls the subscriber again. We'd like the request to finish
automatically when internet activation succeeds.

Please keep the connection date from the network result. Retrying the remaining
bits should not move the broadband start date or ask for another payment.

For acceptance I had written "subscriber is connected, request leaves the open
queue, services are visible in the account". The static IP case needs a look.
Is the remaining work on the same request or does it go somewhere else? There
is no separate IP follow-up card on the desk screen at the moment.

Sales would like the customer to see that they can use the internet. Finance has
asked about the first invoice where the extra is late. The call did not settle
whether "request" here means the original application or the whole paid order.

Waiting for the decision on partial connections before this goes to development.
