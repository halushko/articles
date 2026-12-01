# Classical grammar support v1

One offline check of **Stanford Parser 4.2.0, LexicalizedParser with englishPCFG.ser.gz** against managed-reading-v1 at bcb6a4c. No Qwen, Ollama, other LLM or additional reader inference. The unchanged front-desk source, existing 28 sentence boundaries, all eight saved action answers and all 27 nonempty answer lines are retained. No corpus case is omitted by anticipated difficulty or outcome.

RULES.md and rules.json define general structural review rules before corpus parsing. They distinguish a short label from a source-grounded assertion. Warnings are not adjudicated reader errors. The original Stanford Dependencies basic representation is requested explicitly; no UD conversion. Constituency/POS use Penn Treebank labels. Stanford Morphology supplies rule-based source lemmas, not a separate neural tagger.

Java is run in a pinned eclipse-temurin 17 JDK container with no network, two CPUs, 4 GiB memory ceiling and -Xmx2g. The parser is forced to -PCFG, doDep=false and reranker=null. The original distribution requires Java 8+; the FAQ documents that englishPCFG is an unlexicalized grammar and typed dependencies are produced from trees. The loaded component/flags are saved in stderr, not inferred from the package name.

Downloads are not committed: toolchain.json pins the official archive, runtime image, extracted JAR and grammar with locally measured SHA-256 values. These are integrity pins, not claims of independently published checksums. LICENSE.stanford-parser.txt is retained. The initial guessed legacy archive filename returned 404; the exact 4.2.0 link from Stanford's release list succeeded. No alternative parser was substituted.

Restore the cache with fetch_tools.py if needed, then use the pinned Java image. run_parser.py creates results/parser exclusively and performs only classical parsing/tokenization. It refuses existing results. Its metadata records full commands, resources and errors. The source/model never changes to accommodate a sentence. A model download is not a model execution.

Alignment and warning processing is separate from parsing. It restores tokens via Java UTF-16 offsets into original Unicode/UTF-8 ranges; parser-normalized tokens and lemmas are explicitly derivative. Analysis preserves every raw reader line and all candidate sentence mappings. An ordered token/lemma match does not prove role or event identity. Scope of not/only/avoid is not established by lexical occurrence.

Official sources:
- https://stanfordnlp.github.io/CoreNLP/tools_lex_parser.html
- https://stanfordnlp.github.io/CoreNLP/tools_parser_faq.html
- https://nlp.stanford.edu/software/dependencies_manual.pdf

See REPORT.md for results and recommendations, REVIEW.md for the complete sentence/answer/support/warning table, and results/ for raw trees, tags, dependencies, mappings and manual agent review. No process model or risk score is built.
