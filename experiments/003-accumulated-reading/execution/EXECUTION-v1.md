# Approved pilot execution record v1

The subsequent user instruction authorizes exactly the six frozen requests, not a new protocol or retrieval revision. The preparation gate is passed. Original protocol-lock-v1.json and all objects it protects remain unchanged.

The agent preliminary annotation was committed as 0bcd3cc before creating any Experiment 003 model response. It is a fallible agent interpretation requiring human verification, not adjudicated gold, and is never included in requests or retrieval. It distinguishes what the model sees from a full-source observation that is withheld from requests.

pilot.py will verify frozen artifacts and runner hashes, create execution/pilot-001 exclusively, start the pinned Experiment 001 CPU Docker service and verify Ollama/model identity. Setup is inside the 1,200-second pilot deadline. No download, alternate model, warm-up inference, retry or additional pass is allowed. API metadata calls are not inference calls. All six original request bodies and unchanged retrieval packets are copied into attempt directories; supplied-sources.json specifies which quotations actually enter each condition (A/B do not receive the copied C packet).

Per-call hard wall timeout is enforced by a process alarm as well as the HTTP timeout. Failed calls retain partial raw responses and errors; the service is restarted after transport failure to cancel remaining server work before proceeding without retry. An overall safety/identity failure stops rather than violating the frozen budget. Actual token counts and context requirements are checked as soon as the non-streaming envelope supplies them. Overflow is recorded as failure; no prompt is truncated or repaired by this runner. Backend truncation/context configuration is inspected in captured server logs and runtime metadata. Token counts unavailable on a failed request remain unknown, never zero measurements.

The original schema is sent byte-for-byte as part of each frozen payload. Citation validation requires exact declared source IDs and exact unchanged fragment substrings, mapped back to all original occurrences within the supplied fragment. A citation under a local-context ID does not satisfy the stricter target-ID evidence requirement. This checks attribution mechanics, not semantic correctness. Agent post-run evaluation is separate and provisional.

Reproduction commands from the research checkout:

~~~bash
python3 experiments/003-accumulated-reading/prepare.py --check
python3 experiments/003-accumulated-reading/test_prepare.py
python3 experiments/003-accumulated-reading/test_pilot.py
# One authorized inference execution only; refuses if pilot-001 already exists:
python3 experiments/003-accumulated-reading/pilot.py
~~~

After this card, use the saved artifacts for analysis. Do not rerun or create another pilot without a separate task. The hard-coded append-only directory intentionally prevents an accidental repeat.
