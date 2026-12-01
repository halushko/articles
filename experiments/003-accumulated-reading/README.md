# Experiment 003 — preparation only

Read PROTOCOL.md, REPORT.md and examples.md. Prepared requests are complete Ollama payloads, not illustrative expected answers. No model has been run for Experiment 003.

From the repository root:

~~~bash
python3 experiments/003-accumulated-reading/prepare.py --check
python3 experiments/003-accumulated-reading/test_prepare.py
~~~

From the local base checkout, prefix paths with worktrees/research/ instead. These commands only verify frozen offline artifacts; they do not execute the pilot.

source/ preserves the full nine-document corpus. prepared/ contains exact source positions, literal memory and retrieval decisions. requests/A, B and C contain the six frozen requests. protocol/ contains versioned settings, schemas and instruction. manual/ and expected-answers/ are excluded from model input by construction. Original experiment results are covered by preservation-manifest.json.
