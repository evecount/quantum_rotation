"""Summarise measured counts only; refuses empty/dry-run rows."""
import json, sys
from stats import summarise
def recalibrate(rows):
    measured=[r for r in rows if r.get("count_0") is not None and r.get("count_1") is not None]
    if not measured: raise ValueError("no measured counts; dry-run rows cannot recalibrate a lock rule")
    return [{**r,**summarise(r["count_0"],r["count_1"])} for r in measured]
if __name__=="__main__":
    data=json.load(open(sys.argv[1])); rows=data.get("rows",data) if isinstance(data,dict) else data
    print(json.dumps(recalibrate(rows),indent=2))
