# ESG-IntelliAI — ESG Sustainability Intelligence Platform

An evidence-first ESG Sustainability Intelligence Platform built using Python and a multi-agent architecture. The system processes sustainability documents, extracts ESG metrics, retrieves supporting evidence, maps questionnaire questions, performs deterministic calculations, checks disclosure signals, identifies conflicting values and generates traceable reports.

## 1. Project Overview

ESG-IntelliAI aims to simplify sustainability reporting by automating the collection, extraction, analysis and verification of ESG information from business documents.

The platform supports a workflow involving:

- Document ingestion and extraction.
- ESG metric identification and normalization.
- Questionnaire auto-filling using extracted evidence.
- Hybrid keyword and TF-IDF evidence retrieval.
- Deterministic emission calculations with unit validation.
- Compliance disclosure checks.
- Conflict identification and verification.
- Report generation and agent execution tracing.

The platform is designed around evidence traceability. Extracted answers retain source information, and unsupported answers are flagged for manual review instead of being fabricated.

## 2. Key Features

### Multi-Agent Architecture
- 12 registered agent roles.
- Registry-driven workflow execution.
- Individual agent execution status and timestamps.
- Error handling and workflow traces.

### Document Processing
- Digital PDF text and table extraction.
- Excel workbook and worksheet extraction.
- Word document paragraph and table extraction.
- Structured ESG metric identification.
- Reporting-year detection and current/prior-year value extraction.
- Source metadata preservation.

### Questionnaire Intelligence
- ESG metric alias-based matching.
- Year-specific questionnaire filtering.
- Evidence-backed answer generation.
- Manual-review handling when structured evidence is unavailable.

### Hybrid RAG
- Keyword-based retrieval.
- TF-IDF similarity retrieval.
- Combined retrieval scoring.
- Metadata filtering support.
- Evidence source metadata preservation.

### Calculation Engine
- Deterministic activity-value calculations.
- Emission-factor lookup.
- Unit compatibility validation.
- Versioned demonstration emission factors.

### Compliance and Verification
- Configurable ESG disclosure checks.
- Missing disclosure distinguished from confirmed non-compliance.
- Duplicate and conflicting metric value detection.
- Human verification flags.

### Reporting and Dashboard
- Streamlit dashboard.
- FastAPI backend.
- Agent execution traces.
- Extracted metric and questionnaire results.
- Generated JSON and Markdown reports.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Dashboard | Streamlit |
| API | FastAPI |
| Data processing | Pandas |
| PDF processing | PyMuPDF |
| Excel processing | OpenPyXL / Pandas |
| Word processing | python-docx |
| Retrieval | Scikit-learn TF-IDF |
| Database | SQLite / SQLAlchemy |
| Web extraction | Requests / BeautifulSoup |
| Testing | Pytest |

## 4. Multi-Agent Architecture

The platform contains 12 registered agent roles:

1. **Orchestrator Agent** — coordinates workflow execution and handles errors.
2. **Planner Agent** — prepares the workflow plan.
3. **Research Agent** — analyzes extracted document information.
4. **Web Search Agent** — searches for relevant web sources when available.
5. **Web Scraping Agent** — retrieves content from supplied or discovered URLs.
6. **Document Extraction Agent** — extracts document text and tables.
7. **ESG Mapping Agent** — maps extracted disclosures to normalized ESG metrics.
8. **RAG Agent** — retrieves relevant evidence using hybrid retrieval.
9. **Calculation Agent** — performs deterministic calculations with unit checks.
10. **Compliance Agent** — checks configured disclosure requirements.
11. **Verification Agent** — identifies uncertain values and conflicts.
12. **Report Generation Agent** — generates the final workflow report.

Agent definitions are maintained in `agents/registry.py`, while execution logic is implemented in `agents/implementations.py`.

The workflow runner uses the registry to determine the agent execution sequence and records execution status, timestamps and errors.

## 5. Project Structure

```text
ESG-IntelliAI/
│
├── agents/
│   ├── registry.py
│   └── implementations.py
│
├── backend/
│   ├── main.py
│   └── storage.py
│
├── calculations/
│   ├── engine.py
│   └── factors.json
│
├── compliance/
│   └── checks.py
│
├── document_processing/
│   ├── extractor.py
│   └── metric_extractor.py
│
├── evaluation/
│   └── metrics.py
│
├── frontend/
│   └── app.py
│
├── rag/
│   └── hybrid.py
│
├── reports/
│
├── tests/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│
├── requirements.txt
├── .env.example
└── README.md
```

## 6. Installation and Setup

### Prerequisites
- Python 3.10 or later.
- pip.
- Git.

### Windows Installation

Clone the repository:

```powershell
git clone https://github.com/Dermika08/ESG-IntelliAI.git
cd ESG-IntelliAI
```

Create and activate a virtual environment:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Configure environment variables:

```powershell
Copy-Item .env.example .env
```

### Run the Streamlit Dashboard

```powershell
streamlit run frontend/app.py
```

### Run the FastAPI Backend

In another terminal:

```powershell
uvicorn backend.main:app --reload
```

## 7. Using the Platform

1. Start the Streamlit dashboard.
2. Upload a supported ESG document.
3. Enter questionnaire questions if required.
4. Execute the multi-agent workflow.
5. Inspect extracted ESG metric candidates.
6. Review questionnaire answers and supporting evidence.
7. Inspect compliance signals and conflicting values.
8. Run calculations using compatible activity units and configured factors.
9. Review the generated report and agent execution trace.

Human verification is required before treating extracted values as approved ESG disclosures.

## 8. Calculation Methodology

The calculation engine uses deterministic multiplication:

**Emissions = Activity Data × Emission Factor**

The engine checks:
- Whether the selected emission factor exists.
- Whether the activity unit matches the factor's expected unit.
- The factor value and its version.
- The resulting emissions value and unit.

The currently configured demonstration factors are illustrative placeholders and must not be presented as authoritative reporting factors.

## 9. Testing and Evaluation

Run the automated tests:

```powershell
python -m pytest -q
```

The project includes tests for core components such as:
- Agent registry.
- ESG metric mapping.
- Calculation logic.
- Unit mismatch handling.
- Conflict detection.

### Verified Functional Tests

The following functional tests were performed during development:

| Test | Result |
|---|---|
| Registry-driven execution of 12 agents | Passed |
| Excel ESG metric extraction | Passed |
| Word ESG metric extraction | Passed |
| PDF extraction | Tested |
| Current and prior reporting-year extraction | Passed |
| Year-specific questionnaire autofill | Passed |
| Hybrid retrieval and metadata filtering | Passed |
| Deterministic calculation and unit validation | Passed |
| Conflict identification in generated report JSON | Passed |
| Compliance disclosure checks | Tested |

### Ground-Truth Evaluation

The evaluation module reports:

- Extraction precision.
- Extraction recall.
- Extraction F1 score.
- Value accuracy within tolerance.
- Evidence coverage.
- Validation pass rate.

A controlled three-record test produced:

| Metric | Result |
|---|---:|
| Extraction precision | 1.00 |
| Extraction recall | 1.00 |
| Extraction F1 | 1.00 |
| Value accuracy | 1.00 |
| Evidence coverage | 1.00 |
| Validation pass rate | 0.667 |

These results are from a controlled sample test, not a representative real-world ESG benchmark. Real-world accuracy must be established using manually labelled public ESG documents and ground-truth values.

## 10. Current Limitations

- OCR requires the Tesseract application to be installed and configured.
- Extraction quality depends on document layout and source quality.
- Hybrid retrieval currently uses keyword matching and TF-IDF rather than embedding-based semantic retrieval.
- Questionnaire matching uses predefined ESG metric aliases and reporting-year filters; large-scale semantic mapping is not yet fully implemented.
- Web search and scraping depend on network availability and target-site accessibility.
- Compliance rules are configurable prototype checks, not complete regulatory assessments.
- Demonstration emission factors are illustrative and must be replaced with authoritative, referenced factors before practical reporting use.
- Workflow execution logs errors, but complete automatic recovery and resume functionality are not implemented.
- Ground-truth accuracy results require a larger representative labelled dataset.

## 11. Future Enhancements

- Embedding-based semantic questionnaire mapping.
- Advanced OCR and scanned-document processing.
- More comprehensive web research and source tracking.
- Expanded ESG framework coverage.
- Advanced workflow monitoring and recovery.
- Approval history and complete audit lineage.
- Larger ground-truth evaluation datasets.
- Cloud deployment and scalable processing.

## 12. Conclusion

ESG-IntelliAI demonstrates an evidence-first approach to automating ESG sustainability information processing through a registry-driven multi-agent workflow.

By combining document extraction, metric normalization, hybrid retrieval, deterministic calculations, compliance checks and verification, the platform provides a foundation for more efficient and traceable sustainability reporting.

**Note:** This is an academic prototype developed for the ESG Sustainability Intelligence Platform assignment. Outputs require human review before use in formal sustainability reporting.  