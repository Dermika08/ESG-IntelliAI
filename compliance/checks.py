import json
from pathlib import Path
RULES=Path(__file__).with_name("rules.json")
def run_checks(candidates):
    data=json.loads(RULES.read_text(encoding="utf-8"))
    found={c["metric"] for c in candidates}
    results=[]
    for rule in data["rules"]:
        present=rule["metric"] in found
        results.append({"rule_id":rule["id"],"metric":rule["metric"],
          "description":rule["description"],
          "status":"disclosure_found" if present else "not_found_in_uploaded_material",
          "interpretation":"Presence is not proof of compliance." if present else
          "Not found in supplied documents; this is not automatically non-compliance.",
          "severity":rule["severity"]})
    return {"rules_version":data["rules_version"],"results":results}
