import json
from pathlib import Path
FACTOR_PATH=Path(__file__).with_name("factors.json")
def load_factors(): return json.loads(FACTOR_PATH.read_text(encoding="utf-8"))
def calculate(activity_value,activity_unit,factor_id):
    data=load_factors()
    if factor_id not in data["factors"]: raise ValueError("Unknown factor ID")
    f=data["factors"][factor_id]
    if activity_unit != f["activity_unit"]:
        raise ValueError(f"Unit mismatch: expected {f['activity_unit']}, got {activity_unit}")
    result=float(activity_value)*float(f["factor"])
    return {"activity_value":float(activity_value),"activity_unit":activity_unit,
      "factor_id":factor_id,"factor":f["factor"],"factor_unit":f["factor_unit"],
      "factor_set_version":data["factor_set_version"],"factor_source":f["source"],
      "result":result,"result_unit":f["factor_unit"].split("/")[0].strip(),
      "warning":"DEMO FACTOR: not suitable for formal ESG reporting."}
