
import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd

from backend.storage import (
    save_upload,
    save_result,
    list_documents,
    read_result,
    get_document_path
)

from agents.implementations import run_all_agents
from calculations.engine import calculate
from evaluation.metrics import evaluate


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="ESG-IntelliAI",
    page_icon="🌱",
    layout="wide"
)

st.title("🌱 ESG-IntelliAI")
st.caption("Evidence-first ESG sustainability intelligence platform")

st.divider()


# ---------------- NAVIGATION ----------------

tabs = st.tabs([
    "Run",
    "Documents & Audit",
    "Evidence Search",
    "Calculator",
    "Accuracy Evaluation"
])


# ====================================================
# 1. RUN
# ====================================================

with tabs[0]:

    st.header("Analyze Sustainability Report")

    st.write(
        "Upload an ESG report to extract sustainability metrics, "
        "retrieve supporting evidence and identify disclosure gaps."
    )

    uploaded_file = st.file_uploader(
        "Upload ESG report",
        type=["pdf", "xlsx", "xls", "docx"]
    )

    questionnaire = st.text_area(
        "Questionnaire questions",
        placeholder="What are the company's Scope 1 emissions?\nWhat are the company's Scope 2 emissions?"
    )

    with st.expander("Advanced options"):
        web_queries = st.text_input(
            "Optional web search queries",
            placeholder="Separate multiple queries with semicolons"
        )

        rag_query = st.text_input(
            "Evidence retrieval query",
            value="Scope 1 Scope 2 Scope 3 emissions"
        )

    if st.button(
        "Run",
        type="primary",
        use_container_width=True,
        disabled=uploaded_file is None
    ):

        document_id, file_path = save_upload(
            uploaded_file.name,
            uploaded_file.getvalue()
        )

        questions = [
            q.strip()
            for q in questionnaire.splitlines()
            if q.strip()
        ]

        search_queries = [
            q.strip()
            for q in web_queries.split(";")
            if q.strip()
        ]

        with st.spinner("Analyzing your ESG report..."):

            try:
                result = run_all_agents(
                    file_path,
                    uploaded_file.name,
                    document_id,
                    questionnaire=questions,
                    search_queries=search_queries,
                    rag_query=rag_query
                )

                save_result(document_id, result)

                st.session_state["current_doc"] = document_id
                st.session_state["latest_result"] = result

            except Exception as error:
                st.error(f"Processing failed: {error}")
                st.stop()

        if result.get("workflow_status") == "completed":

            st.success("ESG analysis completed successfully!")

            st.caption(f"Document ID: {document_id}")

        else:

            st.error(
                result.get("workflow_error", "Workflow failed.")
            )


        # METRIC RESULTS

        st.divider()
        st.subheader("Extracted ESG Metrics")

        candidates = result.get("metric_candidates", [])

        if candidates:

            metric_labels = {
                "scope_1_emissions": "Scope 1 Emissions",
                "scope_2_emissions": "Scope 2 Emissions",
                "scope_3_emissions": "Scope 3 Emissions",
                "total_waste_generated": "Total Waste Generated",
                "total_water_consumption": "Total Water Consumption",
                "total_water_discharged": "Total Water Discharged",
                "total_energy_consumption": "Total Energy Consumption",
                "renewable_energy": "Renewable Energy"
            }

            # Display metric cards
            columns = st.columns(3)

            for index, candidate in enumerate(candidates):

                label = metric_labels.get(
                    candidate.get("metric"),
                    candidate.get("metric", "Unknown Metric").replace("_", " ").title()
                )

                value = candidate.get("value")
                unit = candidate.get("unit") or ""

                if isinstance(value, (int, float)):
                    formatted_value = f"{value:,.2f} {unit}".strip()
                else:
                    formatted_value = f"{value} {unit}".strip()

                with columns[index % 3]:

                    st.metric(
                        label=label,
                        value=formatted_value
                    )

                    prior_value = candidate.get("prior_year_value")
                    prior_year = candidate.get("prior_reporting_year")

                    if prior_value is not None:
                        st.caption(
                            f"Previous: {prior_value:,.2f} {unit} "
                            f"({prior_year or 'Previous year'})"
                        )

                    st.caption(
                        f"Reporting period: "
                        f"{candidate.get('reporting_year') or 'Needs review'}"
                    )

                    st.caption(
                        f"Source: Page {candidate.get('source_page', 'N/A')} "
                        f"| Table {candidate.get('source_table', 'N/A')} "
                        f"| Row {candidate.get('source_row', 'N/A')}"
                    )

                    st.caption(
                        f"Verification: {candidate.get('verification_status', 'Needs review')}"
                    )

            # Detailed evidence table
            st.divider()
            st.subheader("Detailed Metric Evidence")

            display_columns = [
                "metric",
                "value",
                "unit",
                "reporting_year",
                "prior_year_value",
                "prior_reporting_year",
                "source_page",
                "source_table",
                "source_row",
                "confidence",
                "verification_status"
            ]

            available_columns = [
                col for col in display_columns
                if col in pd.DataFrame(candidates).columns
            ]

            st.dataframe(
                pd.DataFrame(candidates)[available_columns],
                use_container_width=True,
                hide_index=True
            )

            # Expandable source evidence
            with st.expander("View original source evidence"):

                for candidate in candidates:

                    st.write(
                        f"**{metric_labels.get(candidate.get('metric'), candidate.get('metric'))}**"
                    )

                    st.write(candidate.get("source_evidence", []))

                    st.caption(
                        f"Page {candidate.get('source_page')} | "
                        f"Table {candidate.get('source_table')} | "
                        f"Row {candidate.get('source_row')}"
                    )

                    st.divider()

        else:

            st.warning(
                "No supported metric candidates were detected. "
                "This does not prove that disclosures are absent."
            )
        
        # QUESTIONNAIRE AUTO-FILL

        st.divider()
        st.subheader("Questionnaire Auto-Fill")

        answers = result.get("questionnaire_answers", [])

        if answers:

            for item in answers:

                st.markdown(
                    f"**Question:** {item.get('question', '')}"
                )

                if item.get("status") == "evidence_found":
                    st.success(item.get("answer", ""))
                else:
                    st.warning(item.get("answer", ""))

                st.caption(item.get("note", ""))

                with st.expander("View supporting evidence"):
                    st.write(item.get("evidence", []))

        else:
            st.info("No questionnaire answers generated.")

        # COMPLIANCE RESULTS

        st.divider()
        st.subheader("Compliance Signals")

        compliance = result.get("compliance_checks", {})

        if compliance:
            st.json(compliance)
        else:
            st.warning("No compliance results were generated.")
        # CONFLICT RESULTS

        st.divider()
        st.subheader("Conflict Detection")

        conflicts = result.get("conflicts", [])

        if conflicts:

            st.dataframe(
                pd.DataFrame(conflicts),
                use_container_width=True
            )

        else:

            st.success("No conflicts were detected.")

        # REPORT

        st.divider()
        st.subheader("Generated Report")

        report_path = result.get("markdown_report_path")

        if report_path and Path(report_path).exists():

            report_file = Path(report_path)

            st.download_button(
                "Download ESG Report",
                data=report_file.read_text(encoding="utf-8"),
                file_name=f"{document_id}_report.md",
                mime="text/markdown"
            )

        st.download_button(
            "Download Analysis JSON",
            data=json.dumps(result, indent=2, default=str),
            file_name=f"{document_id}_analysis.json",
            mime="application/json"
        )


# ====================================================
# 2. DOCUMENTS AND AUDIT
# ====================================================

with tabs[1]:

    st.header("Documents & Audit History")

    documents = list_documents()

    if documents:

        st.dataframe(
            pd.DataFrame(documents),
            use_container_width=True,
            hide_index=True
        )

        document_ids = [
            doc["document_id"] for doc in documents
        ]

        selected_document = st.selectbox(
            "Select a processed document",
            document_ids
        )

        result = read_result(selected_document)

        if result:

            st.subheader("Agent Execution Audit")

            trace = result.get("trace", [])

            if trace:

                st.dataframe(
                    pd.DataFrame(trace),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No execution trace is available.")

            st.download_button(
                "Download Full Audit JSON",
                data=json.dumps(result, indent=2, default=str),
                file_name=f"{selected_document}_audit.json",
                mime="application/json"
            )

    else:

        st.info("No documents processed yet. Upload a report in the Run section.")


# ====================================================
# 3. EVIDENCE SEARCH
# ====================================================

with tabs[2]:

    st.header("Evidence Search")

    documents = list_documents()

    if documents:

        selected_document = st.selectbox(
            "Select document",
            [doc["document_id"] for doc in documents],
            key="evidence_document"
        )

        query = st.text_input(
            "Search supporting evidence",
            placeholder="Example: Scope 1 emissions"
        )

        if st.button("Search Evidence"):

            if not query.strip():

                st.warning("Enter a search query.")

            else:

                from document_processing.extractor import extract_document
                from rag.hybrid import HybridRetriever

                with st.spinner("Searching document evidence..."):

                    extracted = extract_document(
                        get_document_path(selected_document)
                    )

                    retriever = HybridRetriever()

                    for page in extracted.get("pages", []):

                        retriever.add(
                            page.get("text", ""),
                            {"page": page.get("page")}
                        )

                    for row in extracted.get("tables", []):

                        retriever.add(
                            " | ".join(
                                str(cell)
                                for cell in row.get("cells", [])
                            ),
                            {
                                "page": row.get("page"),
                                "table": row.get("table"),
                                "row": row.get("row")
                            }
                        )

                    retriever.build()

                    results = retriever.search(
                        query,
                        top_k=8
                    )

                st.subheader("Retrieved Evidence")
                st.json(results)

    else:

        st.info("Process a document before searching for evidence.")


# ====================================================
# 4. EMISSIONS CALCULATOR
# ====================================================

with tabs[3]:

    st.header("Emissions Calculator")

    st.warning(
        "The included emission factors are illustrative test data. "
        "They must not be used for formal ESG reporting."
    )

    activity_value = st.number_input(
        "Activity amount",
        min_value=0.0,
        value=100.0
    )

    activity_unit = st.selectbox(
        "Activity unit",
        ["kWh", "litre"]
    )

    factor_id = st.selectbox(
        "Emission factor",
        [
            "demo_grid_electricity",
            "demo_diesel"
        ]
    )

    if st.button("Calculate Emissions"):

        try:

            calculation_result = calculate(
                activity_value,
                activity_unit,
                factor_id
            )

            st.subheader("Calculation Result")
            st.json(calculation_result)

        except ValueError as error:

            st.error(str(error))


# ====================================================
# 5. ACCURACY EVALUATION
# ====================================================

with tabs[4]:

    st.header("Extraction Accuracy Evaluation")

    st.write(
        "Evaluate extracted ESG metrics against a labelled "
        "ground-truth dataset."
    )

    ground_truth_file = st.file_uploader(
        "Upload Ground-Truth CSV",
        type=["csv"],
        key="ground_truth"
    )

    documents = list_documents()

    if ground_truth_file and documents:

        selected_document = st.selectbox(
            "Select document for evaluation",
            [doc["document_id"] for doc in documents],
            key="evaluation_document"
        )

        if st.button("Evaluate Accuracy"):

            truth = pd.read_csv(
                ground_truth_file
            ).to_dict(orient="records")

            stored_result = read_result(selected_document)

            predictions = stored_result.get(
                "metric_candidates", []
            ) if stored_result else []

            tolerance = (
                float(truth[0].get("tolerance", 0))
                if truth else 0
            )

            evaluation_result = evaluate(
                predictions,
                truth,
                tolerance
            )

            st.subheader("Evaluation Results")
            st.json(evaluation_result)

    else:

        st.info(
            "Upload a ground-truth CSV and process a document "
            "to evaluate extraction accuracy."
        )
