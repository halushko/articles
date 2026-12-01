# Experiment 004 — preparation, no inference

Does adding one or two preceding sentences help resolve a textual reference without introducing unsupported meaning?

- [Protocol and limits](PROTOCOL.md).
- [All 64 lexical candidates](CANDIDATES.md) / [full candidate data](prepared/candidates.json).
- [Four selected targets](prepared/targets.json); D01/D02 are previously discussed diagnostics.
- [All 12 exact source windows](WINDOWS.md), with unchanged paragraph separators.
- [Frozen request index](prepared/request-manifest.json), with paths/hashes for every A/B/C payload in requests/.
- [Separate agent preliminary annotation](manual/agent-preliminary-v1.json), requiring human verification; [blank human review form](manual/review-form-v1.json).
- [Preparation report](REPORT.md).

Each response will distinguish the reference's antecedent from the meaning/force of the assertion. An identified proposal is not automatically approved. The full knowledge representation is not sent to Qwen. No previous model answer or annotation enters requests.

From the research checkout, offline only:

~~~bash
python3 experiments/004-local-reference-context/prepare.py --check
python3 experiments/004-local-reference-context/test_prepare.py
~~~

From the local base checkout prefix paths with worktrees/research/. Both commands inspect/reconstruct frozen files; neither contacts Ollama. --freeze creates preparation artifacts exclusively and refuses to overwrite existing files; it is not an inference command. Protocol-lock-v1 hashes the final preparation; preservation-manifest protects Experiments 001–003 and the knowledge design. No inference runner or adaptive rereading pipeline is included.
