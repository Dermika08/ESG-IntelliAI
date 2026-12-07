from pathlib import Path
from sqlalchemy import create_engine,Column,Integer,String,Text,DateTime
from sqlalchemy.orm import declarative_base,sessionmaker
from datetime import datetime,timezone
DB_PATH=Path(__file__).resolve().parents[1]/"data"/"esg_intelliai.db"
DB_PATH.parent.mkdir(parents=True,exist_ok=True)
engine=create_engine(f"sqlite:///{DB_PATH}",connect_args={"check_same_thread":False})
SessionLocal=sessionmaker(bind=engine,autoflush=False,autocommit=False)
Base=declarative_base()
class Document(Base):
    __tablename__="documents"
    id=Column(String,primary_key=True)
    filename=Column(String,nullable=False)
    path=Column(String,nullable=False)
    status=Column(String,default="uploaded")
    created_at=Column(String,default=lambda:datetime.now(timezone.utc).isoformat())
    result_json=Column(Text,nullable=True)
Base.metadata.create_all(engine)
