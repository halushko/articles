# Experiment 002 — preparation report

Status — awaiting human inspection. Model requests sent — 0.
The full extraction batch has not been started.

## Prepared result

The original Experiment 001 starting-service.md is preserved byte-for-byte:
2224 UTF-8 bytes, 2219 Unicode code points, originating at documentation commit
633b36d879feaae0093a22afbb5b4729fcebd8a6.

The prior hierarchy segmenter was reused from
32d46b055c4d2dcbf01d92a3c87c3e49971c7328 on 2026-06-sermentation.
The selected upstream Python files are vendored unmodified, with Git blob
IDs and SHA-256 checksums. Full segmenter output is saved for audit.

Preparation produced 1 heading, 8 body paragraphs and 28 sentences.
The proposed full batch would contain 8 paragraph requests and 28 sentence
requests. No expected model claims have been prepared.

| Paragraph | Source lines | Sentences |
| --- | --- | --- |
| P001 | 3 | 2 |
| P002 | 5–8 | 4 |
| P003 | 10–13 | 3 |
| P004 | 15–19 | 5 |
| P005 | 21–24 | 5 |
| P006 | 26–29 | 3 |
| P007 | 31–34 | 3 |
| P008 | 36–38 | 3 |

Each segment has exact original character and UTF-8 byte offsets and source
line numbers. Parent links connect each sentence to its containing paragraph.
The original heading and all separators remain recorded.
Concatenating heading/paragraph units and separators reconstructs all source bytes.

## Why an alignment adapter is necessary

The upstream normalizer can change NFKC and line endings. On this fixed source
normalization is verified to be the identity. The adapter stops on a mismatch.

The upstream sentence fragments retain paragraph-level positions. The original
split_sentences function is reused to determine sentence text and boundaries,
then that unchanged text is located sequentially inside its original paragraph.
These exact sentence spans are recorded separately from inherited upstream spans.
Single-sentence paragraphs receive an explicit sentence target through the same
splitter, even when the full Segmenter omits a redundant child fragment.

No normalized prose or process-split fragments are supplied to the reader.

## Modes and examples

Paragraph mode supplies the entire original paragraph as the target.
Sentence mode supplies one original sentence as the target and the full original
paragraph as context. The mode instruction limits extraction to the target.
Context may resolve its meaning but cannot become an additional extraction target.

The examples use P004 and P004-S02. In sentence mode “The amount…” is accompanied
by the paragraph containing the signature and first-month payment description.
prepared/request-examples.md shows the exact user messages.
prepared/request-examples.json and the request files contain the complete system
messages, schema, model options and user content.

The general extraction instruction is retained with a versioned target/context
wrapper. Schema and all Experiment 001 CPU generation parameters are unchanged.
protocol/lock.json freezes source, upstream code, instructions, prepared requests
and preparation code before any future model call.

## Verification completed

Four offline tests passed for exact spans, sentence-versus-parent positions,
repeated-text alignment and mode/baseline parameter invariants.
prepare.py --check reproduced the frozen segmentation and request bytes.
Source reconstruction and inherited schema/settings byte equality also passed.

## Questions made visible for review

- P001 is body metadata and is included. The heading is recorded but not a target.
- The inherited minItems=1 constraint remains. Some targets may have no substantive
  extractable claim; a forced claim would be a validity risk.
- Sentence-mode field interpretation can depend on context, while the unchanged
  schema has only one target quote and no per-field context citations.
- The comparison changes scope instructions and available context along with
  segment size. A future result should not be attributed solely to boundaries.
- Physical source line breaks remain inside sentences and quotations.
- A complete future batch is 36 independent requests. Runtime and benefit are
  unmeasured. Preparation does not authorize execution.

The card ends at the requested inspection gate. The segmentation and examples
are ready for review by the user or another repository-reading agent.
