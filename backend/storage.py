from pathlib import Path
import uuid,json
from backend.db import SessionLocal,Document
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data"/"raw"; OUT=ROOT/"data"/"processed"
RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
def save_upload(filename,content):
    did=uuid.uuid4().hex[:12]; p=RAW/(did+"_"+Path(filename).name); p.write_bytes(content)
    db=SessionLocal()
    try: db.add(Document(id=did,filename=Path(filename).name,path=str(p),status="uploaded")); db.commit()
    finally: db.close()
    return did,p
def save_result(did,data):
    clean={k:v for k,v in data.items() if k!="retriever"}
    p=OUT/f"{did}_report.json"; p.write_text(json.dumps(clean,indent=2,default=str),encoding="utf-8")
    db=SessionLocal()
    try:
        row=db.get(Document,did)
        if row: row.status=data.get("workflow_status","processed"); row.result_json=json.dumps(clean,default=str); db.commit()
    finally: db.close()
    return p
def list_documents():
    db=SessionLocal()
    try: return [{"document_id":d.id,"filename":d.filename,"status":d.status,"created_at":d.created_at} for d in db.query(Document).order_by(Document.created_at.desc()).all()]
    finally: db.close()
def read_result(did):
    db=SessionLocal()
    try:
        row=db.get(Document,did)
        return json.loads(row.result_json) if row and row.result_json else None
    finally: db.close()
def get_document_path(did):
    db=SessionLocal()
    try:
        row=db.get(Document,did); return Path(row.path) if row else None
    finally: db.close()
