# Offline verification and reproduction

From the research worktree root:

```bash
python3 -m unittest discover -s prototypes/grammar-support-v1 -p test_support.py
python3 prototypes/grammar-support-v1/verify.py
python3 prototypes/grammar-support-v1/process_data.py
```

The last command recomputes derived output from saved raw parser records and refuses differing existing output. It does not load a parser or call an LLM. Manual assessments remain separate.

To reproduce classical parsing, use a **separate clean checkout** of the pre-run freeze commit `f42ac08`. Its results/parser must not exist; never delete the published run to make room. From that checkout:

```bash
python3 prototypes/grammar-support-v1/fetch_tools.py
docker pull eclipse-temurin@sha256:78036a6fbab65d4ec169ffc1f410f377be309e548e8fbda9152823fdac73955e
python3 prototypes/grammar-support-v1/run_parser.py
python3 prototypes/grammar-support-v1/process_data.py
```

Read fetch_tools.py for its cache location (/tmp/stanford-pcfg-4.2.0). The runner verifies hashes and pre-run inputs, compiles the bridge, and creates results/parser exclusively. It performs only PCFG parsing of source sentences and tokenization of saved reader lines. No LLM service is needed. Java token offsets, parser timing and heap samples are in raw.jsonl; heap samples are not peak resident memory measurements. Byte positions are zero-based half-open; line numbers are one-based. Token indices in dependencies are one-based (root=0); constituency ranges are zero-based half-open. Preserve the original segmentation even if the parser prefers different boundaries.
