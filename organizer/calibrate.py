"""Join frozen blind decisions to separately held truth after the run."""
import argparse
import json
from audit import PROFILE, calibration, read
from judge import MODEL, STANDARD
from audit import digest

def join(decisions, labels, stratum):
    predictions = {r["id"]:r for r in decisions}
    if len(predictions)!=len(decisions) or set(predictions)!={r["id"] for r in labels}:
        raise ValueError("Every unique case requires one frozen prediction and one label")
    cases=[]
    for label in labels:
        r=predictions[label["id"]]
        if r["profile"]!=PROFILE or r["stratum"]!=stratum or r["reviewer"]!=MODEL or r["standard_sha256"]!=digest(STANDARD.encode()):
            raise ValueError("Mixed review version or stratum")
        flagged=r["supported"] is True and r["complete"] is True and r["catalogue"]=="clear" and r["bin"]=="high"
        cases.append({**label,"flagged":flagged})
    return {"profile":PROFILE,"stratum":stratum,"model":MODEL,"standard_sha256":digest(STANDARD.encode()),
            "cases":cases,"report":calibration(cases)}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ["decisions","labels","stratum"]: p.add_argument(key)
    args=p.parse_args()
    print(json.dumps(join(read(args.decisions),read(args.labels),args.stratum),indent=2))
