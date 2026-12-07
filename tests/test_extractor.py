
from document_processing.extractor import extract_document
from document_processing.metric_extractor import extract_metric_candidates
from pathlib import Path

file_path = Path("data/raw/ESG_IntelliAI_Sample_Sustainability_Report.pdf")

if not file_path.exists():
    print("PDF NOT FOUND:", file_path.resolve())
else:
    extracted = extract_document(file_path)

    print("\n========== EXTRACTED TABLES ==========")
    for table in extracted.get("tables", []):
        print(table)

    print("\n========== METRIC CANDIDATES ==========")
    candidates = extract_metric_candidates(extracted)

    for candidate in candidates:
        print(candidate)

    if not candidates:
        print("No metric candidates detected.")
