# Frozen request examples, v1

All six full payloads are in requests/. The common system message and schema are identical in every condition. B is byte-identical to A; only C adds source evidence. No previous answer appears. No expected answer is shown.

## T01

### A

Full user message (system instruction: protocol/instruction-v1.txt plus reading.schema.json):

~~~json
{
  "TARGET": {
    "source_id": "front-desk:P007-S01",
    "text": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
  },
  "LOCAL_CONTEXT": {
    "source_id": "T01:local",
    "text": "For the end-of-shift list we have been marking the application connected when\nthe internet works. If the static address is still with network, put the follow-up\nin the comment and pass it to the next shift. Please don't lose these in the pile\nof new applications. The new terms use \"all services\" for completion; I have not\nupdated this bit of the sheet yet because the team still asks which screen they\nare supposed to close.",
    "span": {
      "char_start": 1529,
      "char_end": 1955,
      "byte_start": 1531,
      "byte_end": 1957,
      "line_start": 29,
      "line_end": 34
    }
  },
  "DOCUMENT_PROVENANCE": {
    "document_kind": "Pilot desk sheet",
    "source_id": "front-desk:P001",
    "quote": "Copied from the pilot desk sheet, 24 November. Please add anything the next shift\nneeds rather than leaving it only in a personal chat."
  },
  "ADDITIONAL_SOURCES": []
}
~~~

### B

Full user message (system instruction: protocol/instruction-v1.txt plus reading.schema.json):

~~~json
{
  "TARGET": {
    "source_id": "front-desk:P007-S01",
    "text": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
  },
  "LOCAL_CONTEXT": {
    "source_id": "T01:local",
    "text": "For the end-of-shift list we have been marking the application connected when\nthe internet works. If the static address is still with network, put the follow-up\nin the comment and pass it to the next shift. Please don't lose these in the pile\nof new applications. The new terms use \"all services\" for completion; I have not\nupdated this bit of the sheet yet because the team still asks which screen they\nare supposed to close.",
    "span": {
      "char_start": 1529,
      "char_end": 1955,
      "byte_start": 1531,
      "byte_end": 1957,
      "line_start": 29,
      "line_end": 34
    }
  },
  "DOCUMENT_PROVENANCE": {
    "document_kind": "Pilot desk sheet",
    "source_id": "front-desk:P001",
    "quote": "Copied from the pilot desk sheet, 24 November. Please add anything the next shift\nneeds rather than leaving it only in a personal chat."
  },
  "ADDITIONAL_SOURCES": []
}
~~~

### C

Full user message (system instruction: protocol/instruction-v1.txt plus reading.schema.json):

~~~json
{
  "TARGET": {
    "source_id": "front-desk:P007-S01",
    "text": "For the end-of-shift list we have been marking the application connected when\nthe internet works."
  },
  "LOCAL_CONTEXT": {
    "source_id": "T01:local",
    "text": "For the end-of-shift list we have been marking the application connected when\nthe internet works. If the static address is still with network, put the follow-up\nin the comment and pass it to the next shift. Please don't lose these in the pile\nof new applications. The new terms use \"all services\" for completion; I have not\nupdated this bit of the sheet yet because the team still asks which screen they\nare supposed to close.",
    "span": {
      "char_start": 1529,
      "char_end": 1955,
      "byte_start": 1531,
      "byte_end": 1957,
      "line_start": 29,
      "line_end": 34
    }
  },
  "DOCUMENT_PROVENANCE": {
    "document_kind": "Pilot desk sheet",
    "source_id": "front-desk:P001",
    "quote": "Copied from the pilot desk sheet, 24 November. Please add anything the next shift\nneeds rather than leaving it only in a personal chat."
  },
  "ADDITIONAL_SOURCES": [
    {
      "source_id": "connection-catch-up:P006-S01",
      "path": "corpus/connection-catch-up.md",
      "document_kind": "Unreviewed call notes",
      "statement_status": "unreviewed excerpt; approval unknown",
      "status_source_id": "connection-catch-up:P001",
      "status_quote": "29 November, working notes. Captured during the call, not reviewed minutes.\nParticipants are identified by role because the original desk notes used initials.",
      "quote": "Operations: The desk already writes connected on the shift list."
    },
    {
      "source_id": "internet-at-home:P003-S02",
      "path": "corpus/internet-at-home.md",
      "document_kind": "Customer website copy",
      "statement_status": "unreviewed excerpt; approval unknown",
      "status_source_id": "internet-at-home:P001",
      "status_quote": "Лінія connects homes where our network is already available. Leave your address\nand a phone number and we will get back to you about the connection. A request\ndoes not commit you to taking the service.",
      "quote": "It is supplied when the internet is connected."
    }
  ]
}
~~~

## T02

### A

Full user message (system instruction: protocol/instruction-v1.txt plus reading.schema.json):

~~~json
{
  "TARGET": {
    "source_id": "connection-catch-up:P010-S01",
    "text": "Sales: Okay, let's take that forward."
  },
  "LOCAL_CONTEXT": {
    "source_id": "T02:local",
    "text": "Operations: I'll put the automatic close into a card. Date should be the actual\nconnection date, not whenever someone remembered to press the button.\n\nSales: Okay, let's take that forward.",
    "span": {
      "char_start": 1270,
      "char_end": 1458,
      "byte_start": 1270,
      "byte_end": 1458,
      "line_start": 28,
      "line_end": 31
    }
  },
  "DOCUMENT_PROVENANCE": {
    "document_kind": "Unreviewed call notes",
    "source_id": "connection-catch-up:P001",
    "quote": "29 November, working notes. Captured during the call, not reviewed minutes.\nParticipants are identified by role because the original desk notes used initials."
  },
  "ADDITIONAL_SOURCES": []
}
~~~

### B

Full user message (system instruction: protocol/instruction-v1.txt plus reading.schema.json):

~~~json
{
  "TARGET": {
    "source_id": "connection-catch-up:P010-S01",
    "text": "Sales: Okay, let's take that forward."
  },
  "LOCAL_CONTEXT": {
    "source_id": "T02:local",
    "text": "Operations: I'll put the automatic close into a card. Date should be the actual\nconnection date, not whenever someone remembered to press the button.\n\nSales: Okay, let's take that forward.",
    "span": {
      "char_start": 1270,
      "char_end": 1458,
      "byte_start": 1270,
      "byte_end": 1458,
      "line_start": 28,
      "line_end": 31
    }
  },
  "DOCUMENT_PROVENANCE": {
    "document_kind": "Unreviewed call notes",
    "source_id": "connection-catch-up:P001",
    "quote": "29 November, working notes. Captured during the call, not reviewed minutes.\nParticipants are identified by role because the original desk notes used initials."
  },
  "ADDITIONAL_SOURCES": []
}
~~~

### C

Full user message (system instruction: protocol/instruction-v1.txt plus reading.schema.json):

~~~json
{
  "TARGET": {
    "source_id": "connection-catch-up:P010-S01",
    "text": "Sales: Okay, let's take that forward."
  },
  "LOCAL_CONTEXT": {
    "source_id": "T02:local",
    "text": "Operations: I'll put the automatic close into a card. Date should be the actual\nconnection date, not whenever someone remembered to press the button.\n\nSales: Okay, let's take that forward.",
    "span": {
      "char_start": 1270,
      "char_end": 1458,
      "byte_start": 1270,
      "byte_end": 1458,
      "line_start": 28,
      "line_end": 31
    }
  },
  "DOCUMENT_PROVENANCE": {
    "document_kind": "Unreviewed call notes",
    "source_id": "connection-catch-up:P001",
    "quote": "29 November, working notes. Captured during the call, not reviewed minutes.\nParticipants are identified by role because the original desk notes used initials."
  },
  "ADDITIONAL_SOURCES": [
    {
      "source_id": "close-on-connection:P003-S01",
      "path": "corpus/close-on-connection.md",
      "document_kind": "Proposed story",
      "statement_status": "unreviewed excerpt; approval unknown",
      "status_source_id": "close-on-connection:P001",
      "status_quote": "Status: Proposed. Entered 30 November after the connection catch-up.\nOwner: Operations. Acceptance wording still being discussed.",
      "quote": "Please keep the connection date from the network result."
    },
    {
      "source_id": "first-invoice:P004-S02",
      "path": "corpus/first-invoice.md",
      "document_kind": "Finance correspondence",
      "statement_status": "unreviewed excerpt; approval unknown",
      "status_source_id": "first-invoice:P001",
      "status_quote": "Finance note circulated on 28 November. The paragraphs about late static delivery\nare questions for the next catch-up, rather than a new charging policy.",
      "quote": "The\ninvoice contains the extra, but sales say \"provided at connection\"."
    }
  ]
}
~~~

