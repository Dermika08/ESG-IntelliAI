
AGENT_REGISTRY = [
    {
        "id": "orchestrator",
        "name": "Orchestrator Agent",
        "inputs": ["file_path", "questionnaire"],
        "outputs": ["workflow_status", "trace"],
        "tools": ["workflow_runner"]
    },
    {
        "id": "planner",
        "name": "Planner Agent",
        "inputs": ["file_path", "questionnaire"],
        "outputs": ["plan"],
        "tools": ["file_inspector"]
    },
    {
        "id": "document_extraction",
        "name": "Document Extraction Agent",
        "inputs": ["file_path"],
        "outputs": ["extracted_document"],
        "tools": ["pymupdf", "pandas", "python-docx", "optional_tesseract"]
    },
    {
        "id": "research",
        "name": "Research Agent",
        "inputs": ["extracted_document"],
        "outputs": ["research_summary"],
        "tools": ["document_context"]
    },
    {
        "id": "web_search",
        "name": "Web Search Agent",
        "inputs": ["search_queries"],
        "outputs": ["web_results"],
        "tools": ["duckduckgo_html_optional"]
    },
    {
        "id": "web_scraping",
        "name": "Web Scraping Agent",
        "inputs": ["urls"],
        "outputs": ["web_evidence"],
        "tools": ["requests", "beautifulsoup4"]
    },
    {
        "id": "esg_mapping",
        "name": "ESG Mapping Agent",
        "inputs": ["extracted_document"],
        "outputs": ["metric_candidates"],
        "tools": ["rule_mapper"]
    },
    {
        "id": "rag",
        "name": "RAG Agent",
        "inputs": ["evidence", "query"],
        "outputs": ["retrieved_evidence"],
        "tools": ["tfidf", "keyword_search", "metadata_filters"]
    },
    {
        "id": "calculation",
        "name": "Calculation Agent",
        "inputs": ["activity_data", "factor_id"],
        "outputs": ["calculation"],
        "tools": ["deterministic_calculator"]
    },
    {
        "id": "compliance",
        "name": "Compliance Agent",
        "inputs": ["metric_candidates"],
        "outputs": ["compliance_checks"],
        "tools": ["configurable_rules"]
    },
    {
        "id": "verification",
        "name": "Verification Agent",
        "inputs": ["metric_candidates"],
        "outputs": ["verification", "conflicts"],
        "tools": ["provenance_validator", "conflict_detector"]
    },
    {
        "id": "report_generation",
        "name": "Report Generation Agent",
        "inputs": ["workflow_context"],
        "outputs": ["report_path"],
        "tools": ["json_report", "markdown_report"]
    }
]
