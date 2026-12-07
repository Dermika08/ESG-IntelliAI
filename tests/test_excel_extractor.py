
from pathlib import Path

from document_processing.extractor import extract_document


files = [Path("data/raw/sample_esg_years.xlsx")]

if not files:
    print("No Excel test file found in data/raw")
else:

    result = extract_document(files[0])

    print("File type:", result["file_type"])

    print("Sheets:", list(result["sheets"].keys()))

    print("Total extracted rows:", len(result["tables"]))

    for row in result["tables"][:10]:
        print(row)

from document_processing.metric_extractor import extract_metric_candidates

candidates = extract_metric_candidates(result, "sample_esg_years.xlsx")

print("\nExtracted ESG Metrics:")
for item in candidates:
    print(item)