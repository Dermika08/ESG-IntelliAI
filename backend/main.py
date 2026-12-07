from fastapi import FastAPI,UploadFile,File,HTTPException
from pydantic import BaseModel
from pathlib import Path
from agents.registry import AGENT_REGISTRY
from agents.implementations import run_all_agents
from backend.storage import save_upload,save_result,list_documents,read_result,get_document_path
from calculations.engine import calculate
from rag.hybrid import HybridRetriever

app=FastAPI(title="ESG-IntelliAI API",version="1.0.0")
class CalcRequest(BaseModel):
    activity_value:float
    activity_unit:str
    factor_id:str
class RetrieveRequest(BaseModel):
    document_id:str
    query:str
@app.get("/health")
def health(): return {"status":"ok","application":"ESG-IntelliAI"}
@app.get("/agents")
def agents(): return AGENT_REGISTRY
@app.post("/upload")
async def upload(file:UploadFile=File(...)):
    if Path(file.filename).suffix.lower() not in {".pdf",".xlsx",".xls",".docx"}: raise HTTPException(400,"Supported: PDF, XLSX, XLS, DOCX")
    content=await file.read()
    if len(content)>50*1024*1024: raise HTTPException(413,"File exceeds 50 MB")
    did,path=save_upload(file.filename,content)
    return {"document_id":did,"filename":file.filename,"status":"uploaded"}
@app.post("/process/{did}")
def process(did:str):
    path=get_document_path(did)
    if not path or not path.exists(): raise HTTPException(404,"Document not found")
    result=run_all_agents(path,path.name,did)
    save_result(did,result)
    return {"document_id":did,"status":result["workflow_status"],"trace":result["trace"],
      "candidate_count":len(result.get("metric_candidates",[])),"report_path":result.get("report_path")}
@app.get("/documents")
def documents(): return list_documents()
@app.get("/documents/{did}")
def document(did:str):
    result=read_result(did)
    if result is None: raise HTTPException(404,"No processed result")
    return result
@app.get("/documents/{did}/metrics")
def metrics(did:str):
    result=read_result(did)
    if result is None: raise HTTPException(404,"No processed result")
    return result.get("metric_candidates",[])
@app.post("/calculate")
def calc(req:CalcRequest):
    try: return calculate(req.activity_value,req.activity_unit,req.factor_id)
    except ValueError as e: raise HTTPException(400,str(e))
@app.post("/retrieve")
def retrieve(req:RetrieveRequest):
    result=read_result(req.document_id)
    if result is None: raise HTTPException(404,"No processed result")
    # Reconstruct a retriever from persisted evidence in extraction payload.
    from document_processing.extractor import extract_document
    path=get_document_path(req.document_id)
    ex=extract_document(path); r=HybridRetriever()
    for p in ex.get("pages",[]): r.add(p.get("text",""),{"page":p.get("page")})
    for row in ex.get("tables",[]): r.add(" | ".join(row.get("cells",[])),{"page":row.get("page"),"table":row.get("table"),"row":row.get("row")})
    r.build()
    return r.search(req.query,top_k=8)
@app.get("/evaluation/{did}")
def evaluation(did:str):
    from evaluation.metrics import evaluate
    result=read_result(did)
    if result is None: raise HTTPException(404,"No processed result")
    return {"message":"Upload labelled ground truth to evaluate. Metrics are not fabricated.",
      "candidate_count":len(result.get("metric_candidates",[])),"available":False}
