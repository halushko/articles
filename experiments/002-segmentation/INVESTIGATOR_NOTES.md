# Investigator notes — Experiment 002 preparation

I treated this request as preparation and inspection, with an explicit stop
before model inference. I did not start Ollama.

I selected the same hierarchy-work commit referenced in the research note.
I reused its actual Segmenter and sentence splitter rather than substituting
a newly written sentence-boundary heuristic. Its coordinate behavior required
an adapter: inherited paragraph positions are not exact sentence positions.

I chose to include body metadata as a paragraph and retain the heading separately.
That is a visible experimental choice, not a human approval of its scientific
value. The examples show the same paragraph in both modes, while the prepared
set still contains all body paragraphs and sentences.

My expectation is only a hypothesis: smaller targets might reduce unrelated
claims and copied-text drift, but may also lose context, duplicate claims and
increase total prompt overhead. Sentence context adds its own leakage risk.
The unchanged schema and generation parameters are useful controls, while
changed scope instructions prevent describing this as a pure boundary-only test.

I preserved physical line wrapping. Removing it would conflate segmentation
with source normalization, especially after Experiment 001's quote failures.
I also preserved the minItems=1 schema constraint because the user required the
same schema. Its possible tendency to force claims from metadata should be
considered explicitly at review.

No claim count, correctness improvement, runtime improvement or causal effect
has been observed in Experiment 002. Its outputs are segmentation and request
artifacts. The next decision belongs at the human inspection gate.
