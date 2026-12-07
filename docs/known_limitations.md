# Known limitations and next validation tasks

- Complex PDF table layouts may be split or misaligned; inspect original source and retain row evidence.
- OCR requires Tesseract installed on the host and configured in PATH.
- Excel formula values depend on cached workbook values; macros are not executed.
- Web search uses an unofficial HTML endpoint and can be blocked/rate-limited. Use an approved search API in production.
- The hybrid RAG is TF-IDF + lexical matching, not a hosted embedding model.
- The rule-based ESG mapper covers a small metric vocabulary and needs extension for the target reporting framework.
- Emission factors are demonstration-only; replace with documented authoritative factors and units.
- The included compliance rules are examples, not a full legal/regulatory framework.
- Accuracy requires ground-truth labels representative of the evaluation population.
- User approval workflow is represented through review status and trace; a role-based multi-user approval system is not included.
