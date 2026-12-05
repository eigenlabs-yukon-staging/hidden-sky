"""Trusted archive replay, calibration, and per-object credit ledger."""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

HOSTS = {"gea.esac.esa.int", "mast.stsci.edu", "irsa.ipac.caltech.edu",
         "exoplanetarchive.ipac.caltech.edu", "simbad.cds.unistra.fr",
         "ssd.jpl.nasa.gov", "minorplanetcenter.net", "vizier.cds.unistra.fr"}
PROFILE = "hidden-sky-v2"

def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    return json.loads(Path(path).read_text())

class DirectOnly(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def fetch(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in HOSTS or parts.username or parts.password or parts.port not in {None,443}:
        raise ValueError("Use a direct HTTPS URL on an approved archive")
    for attempt in range(3):
        try:
            with build_opener(DirectOnly()).open(url, timeout=30) as response:
                data = response.read(1_048_577)
            break
        except HTTPError as exc:
            if exc.code not in {408,429,500,502,503,504} or attempt == 2:
                raise
        except (TimeoutError,URLError):
            if attempt == 2:
                raise
        time.sleep(2**attempt)
    if not data or len(data) > 1_048_576:
        raise ValueError("Archive subset is empty or exceeds one MiB")
    return data

def replay(witness):
    from llm_verifier.config import DEFAULT_IMAGE, LIMITS
    from llm_verifier.runner import DockerRunner
    pieces = witness["pieces"]
    if not 1 <= len(pieces) <= 12 or len({p["id"] for p in pieces}) != len(pieces):
        raise ValueError("Witness requires 1–12 distinct piece IDs")
    material = {}
    for piece in pieces:
        data = fetch(piece["url"])
        if digest(data) != piece["sha256"]:
            return {"reproduced": False, "reason": "archive digest mismatch", "piece": piece["id"]}
        material[piece["id"]] = base64.b64encode(data).decode()
    run = DockerRunner({"image": DEFAULT_IMAGE}, {key: val[0] for key,val in LIMITS.items()})
    output = run.run({"analysis.py":{"text":witness["analysis"]}}, "analysis.py", material, 30)
    result = output.get("result")
    reproduced = output["status"] == "completed" and bool(result) and encoded(result) == encoded(witness["expected"])
    return {"reproduced": bool(reproduced), "observed": result,
            "data": {p["id"]:p["sha256"] for p in pieces}, "runtime":DEFAULT_IMAGE}

def interval(successes, total):
    if not total:
        return None
    z = 1.959963984540054
    p = successes / total
    denom = 1 + z*z / total
    mid = (p + z*z/(2*total)) / denom
    half = z * math.sqrt(p*(1-p)/total + z*z/(4*total*total)) / denom
    return [max(0,mid-half), min(1,mid+half)]

def calibration(cases):
    seen = set()
    known = []
    injected = []
    for row in cases:
        if row["id"] in seen or row["kind"] not in {"known","injected"}:
            raise ValueError("Duplicate case or invalid case type")
        seen.add(row["id"])
        if type(row["flagged"]) is not bool or type(row["truth"]) is not bool:
            raise ValueError("Case verdicts must be boolean")
        if row["kind"] == "injected" and not row["truth"]:
            raise ValueError("Injections must record inserted objects")
        (known if row["kind"]=="known" else injected).append(row)
    selected = [r for r in known if r["flagged"]]
    hits = sum(r["truth"] for r in selected)
    return {"flagged":len(selected), "correct":hits,
            "precision":hits/len(selected) if selected else None,
            "interval95":interval(hits,len(selected)), "injections":len(injected),
            "injections_recovered":sum(r["flagged"] for r in injected),
            "known_negatives":sum(not r["truth"] for r in known)}

def decide(replayed, assessment, report):
    if not replayed or assessment["catalogue"] == "match" or not assessment["supported"]:
        return "rejected", 0
    interval95 = report["interval95"]
    if (assessment["catalogue"] == "clear" and assessment["complete"]
        and assessment["bin"] == "high" and interval95 and interval95[0] >= .99
        and report["known_negatives"] and report["injections_recovered"]):
        return "accepted", 4
    return "candidate", 1

def record(db, owner, body, witness_id, status, points, evidence):
    with sqlite3.connect(db, isolation_level="IMMEDIATE") as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS reviews (owner TEXT, body TEXT, witness TEXT, status TEXT, points INTEGER, evidence TEXT, PRIMARY KEY(owner,body,witness))")
        conn.execute("CREATE TABLE IF NOT EXISTS credit (body TEXT PRIMARY KEY, owner TEXT, witness TEXT, points INTEGER)")
        conn.execute("INSERT OR REPLACE INTO reviews VALUES (?,?,?,?,?,?)", (owner,body,witness_id,status,points,json.dumps(evidence)))
        if points:
            conn.execute("""INSERT INTO credit VALUES (?,?,?,?) ON CONFLICT(body) DO UPDATE SET
                owner=excluded.owner, witness=excluded.witness, points=excluded.points
                WHERE excluded.points > credit.points""",(body,owner,witness_id,points))
        winner = conn.execute("SELECT owner,witness,points FROM credit WHERE body=?",(body,)).fetchone()
        return bool(winner and winner == (owner,witness_id,points))

def issue(args):
    witness = read(args.witness)
    assessment = read(args.assessment)
    cohort = read(args.cohort)
    from judge import MODEL, STANDARD
    for item in [cohort, assessment]:
        if item.get("standard_sha256") != digest(STANDARD.encode()) or item.get("model",item.get("reviewer")) != MODEL:
            raise ValueError("Calibration and scientific review must use the frozen reviewer")
    wid = digest(encoded(witness))
    if assessment["witness"] != wid or assessment["profile"] != PROFILE or cohort["profile"] != PROFILE or assessment["stratum"] != cohort["stratum"]:
        raise ValueError("Assessment or calibration binding mismatch")
    if assessment["catalogue"] not in {"match","clear","unresolved"} or assessment["bin"] not in {"high","other"}:
        raise ValueError("Unknown assessment label")
    if any(type(assessment[k]) is not bool for k in ["complete","supported"]):
        raise ValueError("Invalid review flag")
    if not assessment["reason"] or not assessment["body"] or not args.owner:
        raise ValueError("Missing adjudicated body, authenticated owner or reason")
    results = replay(witness)
    report = calibration(cohort["cases"])
    state, points = decide(results["reproduced"],assessment,report)
    detail = {"replay":results,"review":assessment,"calibration":report,"cohort_sha256":digest(encoded(cohort))}
    current = record(args.db,args.owner,assessment["body"],wid,state,points,detail)
    if points and not current:
        state,points = "duplicate",0
    receipt = {"version":2,"owner":args.owner,"body":assessment["body"],"witness":wid,"status":state,
               "points":points,"audit":digest(encoded(detail))}
    with tempfile.NamedTemporaryFile() as raw:
        raw.write(encoded(receipt)); raw.flush()
        sig = subprocess.check_output(["openssl","pkeyutl","-sign","-rawin","-inkey",args.key,"-in",raw.name])
    print(json.dumps({"receipt":encoded(receipt).decode(),"signature":base64.b64encode(sig).decode(),
                      "evidence":detail},indent=2))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["witness","assessment","cohort","owner","db","key"]:
        parser.add_argument("--"+name,required=True)
    issue(parser.parse_args())
