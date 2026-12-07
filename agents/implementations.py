from datetime import datetime,timezone
from pathlib import Path
import json, re, requests
from bs4 import BeautifulSoup
from document_processing.extractor import extract_document
from document_processing.metric_extractor import extract_metric_candidates
from rag.hybrid import HybridRetriever
from calculations.engine import calculate
from compliance.checks import run_checks
from agents.registry import AGENT_REGISTRY

def now(): return datetime.now(timezone.utc).isoformat()

def planner(ctx):
    return {"plan":["inspect source","extract document","map ESG metrics","index evidence","run calculations if activity inputs exist","check disclosures","verify provenance/conflicts","generate report"]}

def document_extraction(ctx):
    return {"extracted_document":extract_document(ctx["file_path"])}

def research(ctx):
    ex=ctx["extracted_document"]
    texts=[p.get("text","") for p in ex.get("pages",[])]
    if ex.get("file_type")=="word": texts += [p["text"] for p in ex.get("paragraphs",[])]
    joined=" ".join(texts)
    terms=["climate","emissions","energy","water","waste","employee","safety","governance"]
    counts={t:len(re.findall(r"\b"+t+r"\b",joined,re.I)) for t in terms}
    return {"research_summary":{"document_type":ex.get("file_type"),"page_count":len(ex.get("pages",[])),
      "keyword_occurrences":counts,"note":"Keyword counts are navigational signals, not proof of disclosure quality."}}

def web_search(ctx):
    results=[]
    for query in ctx.get("search_queries",[])[:3]:
        try:
            response=requests.get("https://html.duckduckgo.com/html/",params={"q":query},
                headers={"User-Agent":"Mozilla/5.0 ESG-IntelliAI student research"},timeout=10)
            response.raise_for_status()
            soup=BeautifulSoup(response.text,"html.parser")
            for item in soup.select(".result")[:5]:
                a=item.select_one(".result__a")
                snippet=item.select_one(".result__snippet")
                if a and a.get("href"):
                    results.append({"query":query,"title":a.get_text(" ",strip=True),
                      "url":a["href"],"snippet":snippet.get_text(" ",strip=True) if snippet else ""})
        except Exception as e:
            results.append({"query":query,"error":str(e)})
    return {"web_results":results}

def web_scraping(ctx):
    evidence=[]
    for item in ctx.get("web_results",[]):
        url=item.get("url")
        if not url: continue
        try:
            r=requests.get(url,headers={"User-Agent":"Mozilla/5.0"},timeout=12)
            r.raise_for_status()
            soup=BeautifulSoup(r.text,"html.parser")
            for tag in soup(["script","style","nav","footer"]): tag.decompose()
            text=soup.get_text(" ",strip=True)
            evidence.append({"url":url,"title":soup.title.get_text(strip=True) if soup.title else "",
                "text":text[:12000],"status_code":r.status_code})
        except Exception as e: evidence.append({"url":url,"error":str(e)})
    return {"web_evidence":evidence}

def esg_mapping(ctx):
    return {"metric_candidates":extract_metric_candidates(ctx["extracted_document"],ctx.get("source_name","uploaded document"))}



def answer_questionnaire(ctx, retriever):
    candidates = ctx.get("metric_candidates", [])

    metric_aliases = {
        "scope_1_emissions": ["scope 1", "scope one", "direct emissions"],
        "scope_2_emissions": ["scope 2", "scope two", "indirect emissions"],
        "scope_3_emissions": ["scope 3", "scope three", "value chain emissions"],
        "total_waste_generated": ["waste", "waste generated", "total waste"],
        "total_water_consumption": ["water consumption", "water consumed"],
        "total_water_discharged": ["water discharged", "wastewater"],
        "total_energy_consumption": ["energy consumption", "energy consumed"],
        "renewable_energy": ["renewable energy"]
    }

    def normalize_year(value):
        value = str(value or "").lower().strip()
        value = value.replace("fy", "").strip()
        value = re.sub(r"\s+", "", value)

        match = re.search(r"(19|20)\d{2}[-/–](\d{4}|\d{2})", value)

        if not match:
            return None

        start = int(match.group(0)[:4])
        end_part = match.group(2)

        if len(end_part) == 2:
            end = (start // 100) * 100 + int(end_part)

            if end < start:
                end += 100
        else:
            end = int(end_part)

        return f"{start}-{end}"

    answers = []

    for question in ctx.get("questionnaire", []):

        normalized_question = question.lower()
        matched_metrics = []

        for metric, aliases in metric_aliases.items():
            if any(alias in normalized_question for alias in aliases):
                matched_metrics.append(metric)

        matching_candidates = [
            candidate for candidate in candidates
            if candidate.get("metric") in matched_metrics
        ]

        requested_year = normalize_year(question)

        if requested_year and matching_candidates:
            year_matches = [
                candidate for candidate in matching_candidates
                if normalize_year(candidate.get("reporting_year"))
                == requested_year
            ]

            matching_candidates = year_matches

        if matching_candidates:

            evidence_items = []

            for candidate in matching_candidates:

                evidence_items.append({
                    "metric": candidate.get("metric"),
                    "value": candidate.get("value"),
                    "unit": candidate.get("unit", ""),
                    "reporting_year": candidate.get("reporting_year", "Unknown"),
                    "source_page": candidate.get(
                        "source_page", candidate.get("page", "Unknown")
                    ),
                    "source_table": candidate.get(
                        "source_table", candidate.get("table", "Unknown")
                    ),
                    "source_row": candidate.get(
                        "source_row", candidate.get("row", "Unknown")
                    ),
                    "source_evidence": candidate.get("source_evidence", ""),
                    "verification_status": candidate.get(
                        "verification_status", "Needs review"
                    )
                })

            answer_parts = [
                f"{item['metric']}: {item['value']} "
                f"{item['unit']} for {item['reporting_year']}"
                for item in evidence_items
            ]

            answers.append({
                "question": question,
                "status": "evidence_found",
                "answer": "; ".join(answer_parts),
                "evidence": evidence_items,
                "note": (
                    "Answer generated from extracted document values. "
                    "Human verification is required before submission."
                )
            })

        else:

            try:
                retrieved = retriever.search(question, top_k=5)
            except Exception:
                retrieved = []

            answers.append({
                "question": question,
                "status": "manual_review_required",
                "answer": (
                    "No matching structured ESG metric was detected "
                    "for the requested reporting period. "
                    "Review the retrieved evidence before answering."
                ),
                "evidence": retrieved,
                "note": (
                    "The system will not invent an answer when "
                    "supporting information is unavailable."
                )
            })

    return answers



def rag_agent(ctx):

    retriever = HybridRetriever()
    ex = ctx["extracted_document"]

    for page in ex.get("pages", []):

        retriever.add(
            page.get("text", ""),
            {
                "page": page.get("page"),
                "source": ctx.get("source_name")
            }
        )

    for row in ex.get("tables", []):

        retriever.add(
            " | ".join(
                str(cell) for cell in row.get("cells", [])
            ),
            {
    "page": row.get("page"),
    "table": row.get("table"),
    "sheet": row.get("sheet"),
    "row": row.get("row"),
    "source_type": row.get("source_type", ex.get("file_type")),
    "source": ctx.get("source_name")
}
        )

    if ex.get("file_type") == "word":

        for paragraph in ex.get("paragraphs", []):

            retriever.add(
                paragraph["text"],
                {"paragraph": paragraph["paragraph"]}
            )

    retriever.build()

    query = ctx.get(
        "rag_query",
        "scope 1 scope 2 scope 3 emissions"
    )

    retrieved_evidence = retriever.search(
        query,
        top_k=8
    )

    questionnaire_answers = answer_questionnaire(
        ctx,
        retriever
    )

    return {
        "retriever": retriever,
        "retrieved_evidence": retrieved_evidence,
        "questionnaire_answers": questionnaire_answers
    }


def calculation_agent(ctx):
    outputs=[]
    for item in ctx.get("activity_inputs",[]):
        try: outputs.append(calculate(item["activity_value"],item["activity_unit"],item["factor_id"]))
        except Exception as e: outputs.append({"error":str(e),"input":item})
    return {"calculations":outputs}

def compliance_agent(ctx):
    return {"compliance_checks":run_checks(ctx.get("metric_candidates",[]))}

def verification_agent(ctx):
    candidates=ctx.get("metric_candidates",[])
    seen={}; conflicts=[]
    for c in candidates:
        key=(c.get("metric"),c.get("source_page"),c.get("source_table"))
        if c.get("source_page") is None and c.get("source_table") is None:
            c["verification_status"]="Needs review"
        if c.get("confidence")=="low": c["verification_status"]="Needs review"
        if key in seen and seen[key].get("value")!=c.get("value"):
            conflicts.append({"type":"duplicate_location_value_conflict","key":str(key),
                "values":[seen[key].get("value"),c.get("value")]})
        else: seen[key]=c
    # Cross-source/period/unit conflicts are surfaced conservatively; no automatic winner.
    grouped={}
    for c in candidates:
        grouped.setdefault(c.get("metric"),[]).append(c)
    for metric, rows in grouped.items():
        vals={r.get("value") for r in rows}
        if len(vals)>1:
            conflicts.append({"type":"multiple_values_for_same_metric","metric":metric,
              "values":list(vals),"note":"May represent different entities, periods or boundaries; manual comparison required."})
    return {"verification":{"candidate_count":len(candidates),
      "needs_review":sum(1 for c in candidates if c.get("verification_status")!="Verified"),
      "verified_count":sum(1 for c in candidates if c.get("verification_status")=="Verified")},
      "conflicts":conflicts}

def report_generation(ctx):
    outdir=Path(ctx.get("output_dir","data/processed")); outdir.mkdir(parents=True,exist_ok=True)
    did=ctx.get("document_id","run")
    report={k:v for k,v in ctx.items() if k not in ("retriever","file_path")}
    report["generated_at"]=now()
    path=outdir/f"{did}_report.json"
    path.write_text(json.dumps(report,indent=2,default=str),encoding="utf-8")
    md=outdir/f"{did}_report.md"
    lines=["# ESG-IntelliAI Processing Report","",f"**Source:** {ctx.get('source_name','Unknown')}","",
      "## Metric candidates",""]
    for c in ctx.get("metric_candidates",[]):
        lines.append(f"- **{c.get('metric')}**: {c.get('value')} | page {c.get('source_page')} | {c.get('verification_status')} ")
    lines += ["","## Compliance checks",""]
    for r in ctx.get("compliance_checks",{}).get("results",[]):
        lines.append(f"- {r['rule_id']}: {r['status']} — {r['interpretation']}")
    lines += ["","## Conflicts",""]
    lines += [f"- {x}" for x in ctx.get("conflicts",[])] or ["- No conflicts detected by current rules."]
    md.write_text("\n".join(lines),encoding="utf-8")
    return {"report_path":str(path),"markdown_report_path":str(md)}


def run_all_agents(
    file_path,
    source_name,
    document_id,
    questionnaire=None,
    search_queries=None,
    rag_query=None,
    activity_inputs=None,
    output_dir="data/processed"
):
    ctx = {
        "file_path": str(file_path),
        "source_name": source_name,
        "document_id": document_id,
        "questionnaire": questionnaire or [],
        "search_queries": search_queries or [],
        "rag_query": rag_query,
        "activity_inputs": activity_inputs or [],
        "output_dir": output_dir
    }

    agent_functions = {
        "planner": planner,
        "document_extraction": document_extraction,
        "research": research,
        "web_search": web_search,
        "web_scraping": web_scraping,
        "esg_mapping": esg_mapping,
        "rag": rag_agent,
        "calculation": calculation_agent,
        "compliance": compliance_agent,
        "verification": verification_agent,
        "report_generation": report_generation
    }

    trace = [{
        "agent": "Orchestrator Agent",
        "status": "running",
        "started_at": now()
    }]

    try:
        for agent_config in AGENT_REGISTRY:
            agent_id = agent_config["id"]

            # Orchestrator manages the workflow itself.
            if agent_id == "orchestrator":
                continue

            agent_function = agent_functions.get(agent_id)

            if agent_function is None:
                raise ValueError(
                    f"No implementation registered for agent: {agent_id}"
                )

            entry = {
                "agent": agent_config["name"],
                "status": "running",
                "started_at": now()
            }
            trace.append(entry)

            try:
                result = agent_function(ctx)
                if result:
                    ctx.update(result)

                entry.update({
                    "status": "completed",
                    "finished_at": now()
                })

            except Exception as exc:
                entry.update({
                    "status": "failed",
                    "error": str(exc),
                    "finished_at": now()
                })
                raise

        trace[0].update({
            "status": "completed",
            "finished_at": now()
        })
        ctx["workflow_status"] = "completed"

    except Exception as exc:
        trace[0].update({
            "status": "failed",
            "error": str(exc),
            "finished_at": now()
        })
        ctx["workflow_status"] = "failed"
        ctx["workflow_error"] = str(exc)

    ctx["trace"] = trace
    return ctx

