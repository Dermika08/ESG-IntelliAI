
from pathlib import Path

import pandas as pd
import pymupdf
from docx import Document


def _ocr_page(page):
    """Optional OCR using the local Tesseract executable."""
    try:
        import pytesseract
        from PIL import Image

        pix = page.get_pixmap(
            matrix=pymupdf.Matrix(2, 2),
            alpha=False
        )

        image = Image.frombytes(
            "RGB",
            [pix.width, pix.height],
            pix.samples
        )

        return pytesseract.image_to_string(image).strip()

    except Exception:
        return ""


def extract_pdf(path):

    pdf = pymupdf.open(path)

    pages = []
    tables = []

    for page_no, page in enumerate(pdf, 1):

        text = (page.get_text("text") or "").strip()

        ocr_used = False

        if not text:
            text = _ocr_page(page)
            ocr_used = bool(text)

        pages.append({
            "page": page_no,
            "text": text,
            "ocr_used": ocr_used
        })

        try:

            for table_no, table in enumerate(
                page.find_tables().tables, 1
            ):

                for row_no, row in enumerate(
                    table.extract(), 1
                ):

                    cells = [
                        str(c).strip() if c is not None else ""
                        for c in (row or [])
                    ]

                    if any(cells):

                        tables.append({
                            "page": page_no,
                            "table": table_no,
                            "row": row_no,
                            "cells": cells
                        })

        except Exception as exc:

            tables.append({
                "page": page_no,
                "error": str(exc),
                "cells": []
            })

    pdf.close()

    return {
        "file_type": "pdf",
        "pages": pages,
        "tables": tables
    }


def extract_excel(path):

    book = pd.ExcelFile(path)

    sheets = {}
    tables = []

    for sheet_name in book.sheet_names:

        # Read without automatically treating the first row
        # as column headers. This preserves year/header rows.
        df = pd.read_excel(
            book,
            sheet_name=sheet_name,
            header=None
        ).fillna("")

        rows = []

        for row_index, row in df.iterrows():

            cells = []

            for value in row.tolist():

                if hasattr(value, "item"):
                    value = value.item()

                cells.append(
                    str(value).strip() if value != "" else ""
                )

            if not any(cells):
                continue

            excel_row = int(row_index) + 1

            # Preserve sheet data in the original structure.
            rows.append({
                "row": excel_row,
                "cells": cells
            })

            # Also expose rows in the common table structure
            # used by the ESG metric extractor and RAG.
            tables.append({
                "page": None,
                "table": sheet_name,
                "sheet": sheet_name,
                "row": excel_row,
                "cells": cells,
                "source_type": "excel"
            })

        sheets[sheet_name] = {
            "columns": (
                [str(c) for c in df.iloc[0].tolist()]
                if not df.empty else []
            ),
            "rows": rows
        }

    return {
        "file_type": "excel",
        "sheets": sheets,
        "tables": tables
    }


def extract_word(path):

    doc = Document(path)

    paragraphs = [
        {
            "paragraph": i + 1,
            "text": p.text.strip()
        }
        for i, p in enumerate(doc.paragraphs)
        if p.text.strip()
    ]

    tables = []

    for table_no, table in enumerate(doc.tables, 1):

        for row_no, row in enumerate(table.rows, 1):

            cells = [
                cell.text.strip()
                for cell in row.cells
            ]

            tables.append({
                "page": None,
                "table": table_no,
                "row": row_no,
                "cells": cells
            })

    return {
        "file_type": "word",
        "paragraphs": paragraphs,
        "tables": tables
    }


def extract_document(file_path):

    path = Path(file_path)

    ext = path.suffix.lower()

    if ext == ".pdf":
        return extract_pdf(path)

    if ext in (".xlsx", ".xls"):
        return extract_excel(path)

    if ext == ".docx":
        return extract_word(path)

    raise ValueError(
        f"Unsupported file format: {ext}"
    )
