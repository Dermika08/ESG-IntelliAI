
import re

PATTERNS = {
    "scope_1_emissions": r"\bscope\s*1(?:\s+emissions?)?\b",
    "scope_2_emissions": r"\bscope\s*2(?:\s+emissions?)?\b",
    "scope_3_emissions": r"\bscope\s*3(?:\s+emissions?)?\b",

    "total_waste_generated": r"\btotal\s+waste(?:\s+generated)?\b",
    "total_water_consumption": r"\btotal\s+water\s+consumption\b",
    "total_water_discharged": r"\btotal\s+water\s+discharged\b",
    "total_water_withdrawal": r"\bwater\s+withdrawal\b",

    "total_energy_consumption": r"\btotal\s+energy\s+consumption\b",
    "renewable_energy": r"\brenewable\s+energy\b",
    "electricity_consumption": r"\belectricity(?:\s+consumption)?\b",
    "diesel_consumption": r"\bdiesel(?:\s+consumption)?\b"
}

YEAR_PATTERN = re.compile(
    r"(?:FY\s*)?((?:19|20)\d{2})\s*[-/–]\s*((?:19|20)\d{2}|\d{2})",
    re.IGNORECASE
)

def parse_number(value):
    try:
        cleaned = str(value).replace(",", "").replace("*", "").strip()
        return float(cleaned)
    except (ValueError, TypeError):
        return None


def extract_year(value):
    match = YEAR_PATTERN.search(str(value))

    if not match:
        return None

    start, end = match.groups()

    if len(end) == 2:
        end = start[:2] + end

    return f"FY {start}-{end}"


def extract_metric_candidates(extracted, source_name="unknown"):
    candidates = []
        # Detect reporting year from document text (Word paragraphs / PDF pages).
    document_year = None

    text_parts = []

    for page in extracted.get("pages", []):
        text_parts.append(page.get("text", ""))

    for paragraph in extracted.get("paragraphs", []):
        text_parts.append(paragraph.get("text", ""))

    document_text = " ".join(text_parts)

    year_match = re.search(r"(?:reporting\s+period|financial\s+year|reporting\s+year)\s*[:\-]?\s*(FY\s*\d{4}\s*[-/–]\s*\d{2,4})",
        document_text,
        re.IGNORECASE
    )

    if year_match:
        document_year = extract_year(year_match.group(1))

    # Identify year columns from each table's header.
    table_headers = {}

    for row in extracted.get("tables", []):
        cells = row.get("cells", [])
        key = (
    row.get("source_type", "document"),
    row.get("sheet") or row.get("page"),
    row.get("table")
)

        years = {}

        for index, cell in enumerate(cells):
            year = extract_year(cell)
            if year:
                years[index] = year

        if years:
            table_headers[key] = years

    # Extract metric values using the identified headers.
    for row in extracted.get("tables", []):
        cells = row.get("cells", [])

        if not cells:
            continue

        label = " ".join(str(c) for c in cells[:2])

        metric = next(
            (
                key for key, pattern in PATTERNS.items()
                if re.search(pattern, label, re.IGNORECASE)
            ),
            None
        )

        if not metric:
            continue

        numbers = []

        for index, cell in enumerate(cells):
            value = parse_number(cell)

            if value is not None:
                numbers.append((index, value))

        if not numbers:
            continue

        headers = table_headers.get(
    (
        row.get("source_type", "document"),
        row.get("sheet") or row.get("page"),
        row.get("table")
    ),
    {}
)

        current_year = document_year
        prior_year = None
        current_value = None
        prior_value = None

        # Match values to their actual year columns.
        for index, value in numbers:
            year = headers.get(index)

            if year and (current_year is None or not headers):
                current_year = year
                current_value = value
            elif year and prior_year is None:
                prior_year = year
                prior_value = value

        # Fallback when year headers are unavailable.
        if current_value is None:
            current_value = numbers[0][1]

        if prior_value is None and len(numbers) > 1:
            prior_value = numbers[1][1]

        unit = next(
            (
                str(cell).strip()
                for cell in cells
                if re.search(
                    r"\b(kwh|mwh|tco2e|tonnes?|litres?|kl|kilolitres?)\b",
                    str(cell),
                    re.IGNORECASE
                )
            ),
            None
        )

        candidates.append({
            "metric": metric,
            "value": current_value,
            "reporting_year": current_year,
            "prior_year_value": prior_value,
            "prior_reporting_year": prior_year,
            "unit": unit,
            "entity": "Needs review",
            "source_file": source_name,
            "source_page": row.get("page"),
            "source_table": row.get("table"),
            "source_row": row.get("row"),
            "source_evidence": cells,
            "confidence": "medium" if len(numbers) > 1 else "low",
            "verification_status": "Needs review",
            "review_note": (
                "Verify entity, reporting boundary and year-to-value alignment."
            )
        })
                # Create a separate candidate for the prior reporting year.
        if prior_value is not None and prior_year is not None:
            prior_candidate = candidates[-1].copy()

            prior_candidate.update({
                "value": prior_value,
                "reporting_year": prior_year,
                "prior_year_value": None,
                "prior_reporting_year": None,
                "confidence": "medium",
                "review_note": (
                    "Prior-year value extracted from the corresponding "
                    "reporting-year column. Verify before submission."
                )
            })

            candidates.append(prior_candidate)

    return candidates
