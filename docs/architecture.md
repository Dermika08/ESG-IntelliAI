# \# ESG-IntelliAI — System Architecture

# 

# \## 1. High-Level Architecture

# 

# ```mermaid

# flowchart TD

# &#x20;   U\[User] --> UI\[Streamlit Dashboard]

# &#x20;   U --> API\[FastAPI Backend]

# 

# &#x20;   UI --> API

# &#x20;   API --> ST\[Document Storage]

# &#x20;   API --> DB\[(SQLite Database)]

# 

# &#x20;   API --> OR\[Orchestrator Agent]

# &#x20;   OR --> PL\[Planner Agent]

# &#x20;   PL --> EX\[Document Extraction Agent]

# 

# &#x20;   EX --> RE\[Research Agent]

# &#x20;   RE --> WS\[Web Search Agent]

# &#x20;   WS --> SCR\[Web Scraping Agent]

# 

# &#x20;   SCR --> ESG\[ESG Mapping Agent]

# &#x20;   ESG --> RAG\[Hybrid RAG Agent]

# &#x20;   RAG --> CAL\[Calculation Agent]

# 

# &#x20;   CAL --> COM\[Compliance Agent]

# &#x20;   COM --> VER\[Verification Agent]

# &#x20;   VER --> REP\[Report Generation Agent]

# 

# &#x20;   REP --> DB

# &#x20;   REP --> UI

# 

# &#x20;   RAG --> EV\[Evidence and Source Metadata]

# &#x20;   VER --> AUD\[Workflow Trace and Audit Information]

# &#x20;   EV --> REP

# &#x20;   AUD --> REP

# 

# &#x20;   API --> EVAL\[Evaluation Metrics]

# &#x20;   EVAL --> UI

# ```

# 

# \## 2. Execution Flow

# 

# 1\. User uploads an ESG document and provides questionnaire inputs.

# 2\. The application stores document metadata and the uploaded file.

# 3\. The orchestrator executes the registered agent workflow.

# 4\. Document extraction identifies text, tables, and ESG metric candidates.

# 5\. Research and optional web agents support information retrieval.

# 6\. ESG mapping identifies relevant sustainability metrics.

# 7\. Hybrid RAG retrieves relevant evidence using keyword and TF-IDF similarity.

# 8\. The calculation agent performs deterministic calculations using configured emission factors.

# 9\. Compliance and verification agents check disclosures and identify potential conflicts.

# 10\. Report generation produces structured results and workflow traces.

# 11\. Evaluation metrics assess extraction and validation performance where ground-truth data is available.

# 

# \## 3. Technology Stack

# 

# \- Frontend: Streamlit

# \- API: FastAPI

# \- Database: SQLite

# \- Backend: Python

# \- Document processing: PyMuPDF, python-docx, pandas

# \- Retrieval: Keyword matching and TF-IDF

# \- Evaluation: Precision, recall, F1, value accuracy, evidence coverage, and validation pass rate

# 

# \## 4. Trust Boundaries and Limitations

# 

# \- Original uploaded documents remain the primary source of evidence.

# \- Extracted metrics are candidates and may require human verification.

# \- Retrieved evidence should retain its source and location metadata.

# \- Calculation results depend on the configured emission factors and units.

# \- Compliance checks indicate disclosure presence, not legal compliance.

# \- Conflicting values are flagged for review rather than automatically resolved.

# \- Web research depends on internet access and third-party availability.

# \- The current workflow is registry-driven and sequential; it does not implement full autonomous agent planning or automatic recovery.

