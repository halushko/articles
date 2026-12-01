# Grammar support rules v1 — fixed before corpus parsing

One tool only: Stanford Parser 4.2.0 LexicalizedParser, englishPCFG.ser.gz.
No neural reranker, dependency parser, POS tagger pipeline, LLM or new reader run.
The source sentence IDs/bounds and saved answers are the bcb6a4c artifacts.
All 28 sentences and every nonempty line of all eight saved action answers are included;
no examples are selected by expected success. The original source includes a heading;
that unchanged heading is retained, while the existing sentence index covers all body sentences.

G1. Store predicate-to-grammatical-subject/complement dependencies and constituency
spans. Their presence suggests text to keep near a short label; grammatical subject
is not automatically a business performer. Copular predicates may be nouns/adjectives.

G2. nsubjpass/auxpass indicate passive structure candidates. An explicit by phrase
can supply a grammatical agent candidate; absent agents remain unknown. A subjectless
VB-root with an S/VP shape is an imperative candidate, not proof of a named executor.
Fragments and tagging mistakes can resemble commands.

G3. Preserve attached advcl and its marker, and other clausal links, with original
text/token positions. if, when, once, until and similar markers describe linguistic
relations; no rule promotes them to application prerequisites or process order.

G4. Preserve neg, modal MD/aux, restrictors and a governing verb linked to the aligned
predicate. avoid plus an attached -ing clause is a documented verb construction.
A word match on avoid/not/only triggers review only; attachment and scope remain
parser hypotheses. Missing context in a name is not by itself a reader error.

G5. For reporting predicates with ccomp/xcomp and attributed vmod structures, retain
both grammatical layers, subjects where available, and complements. Do not unify
a reported actor with the reporting subject, or infer authorship/approval.

G6. A nominal label with no predicate inside it is not automatically wrong. Keep
the containing clause/copular state and flag that a label alone is not a full
assertion. No verb does not mean no meaningful state/event.

G7. Independently audit every source sentence. Flag sensitive source structures
(negation, modal, subordinate/control/reporting context) without a linked action
proposal. This is a coverage/review flag, not a semantic omission count.

Alignment first preserves exact spans, then offers separate case/whitespace-token
and source-lemma/ordered-gap candidates within the original paragraph. It never
rewrites a saved answer. Multiple matches remain alternatives; bounded search
overflow is explicit. None/instruction echoes and unalignable expressions remain
rows. Stanford tokenizer originalText and UTF-16 offsets are mapped to original
Unicode and UTF-8 positions, including quotes, contractions and physical line wraps.
No normalization replaces source bytes.

Dependencies: **original Stanford Dependencies, basic, Extras.NONE** only.
No UD labels or silent conversion. POS/constituency labels are Penn Treebank style.
Default punctuation exclusion in basic dependencies is not loss of the tokens:
all tokenizer tokens and the full phrase tree remain saved.

Official grounding:
- [Stanford parser FAQ: PCFG and tree-to-dependency conversion](https://stanfordnlp.github.io/CoreNLP/tools_parser_faq.html).
- [Original Stanford Dependencies manual](https://nlp.stanford.edu/software/dependencies_manual.pdf).
- [Cambridge: avoid + -ing](https://dictionary.cambridge.org/grammar/british-grammar/word-patterns-avoid-doing-something).
- [Cambridge: passives and agents](https://dictionary.cambridge.org/grammar/british-grammar/passives).
- [Cambridge: imperative clauses](https://dictionary.cambridge.org/grammar/british-grammar/imperative).

These motivate limited structural rules, not a general entailment/negation-scope
algorithm. Human semantic review follows the run and is separately labelled.
