"""Validate the organizer-issued credit receipt inside the offline checker."""
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

def score(inputs):
    raw = inputs["receipt"]
    receipt = json.loads(raw)
    if inputs["witness"] != receipt["witness"] or not re.fullmatch("[0-9a-f]{64}",inputs["witness"]):
        return False, 0
    if inputs["owner"] != receipt["owner"] or receipt["version"] != 2:
        return False, 0
    for key, expected in [("witness_chunks", receipt["witness"]), ("audit_chunks", receipt["audit"])]:
        if inputs.get(key) == ["control"]:
            if receipt["status"] == "control" and inputs["owner"] == "organizer-control":
                continue
            return False, 0
        payload = "".join(inputs[key]).encode()
        if hashlib.sha256(payload).hexdigest() != expected:
            return False, 0
        json.loads(payload)
    with tempfile.TemporaryDirectory() as folder:
        message = Path(folder, "message")
        message.write_bytes(raw.encode())
        signature = Path(folder,"signature")
        signature.write_bytes(base64.b64decode(inputs["signature"],validate=True))
        key = Path("/snapshot/files/checkers/issuer.pem")
        if not key.is_file():
            key = Path(__file__).with_name("issuer.pem")
        result = subprocess.run(["openssl","pkeyutl","-verify","-pubin","-inkey",str(key),
            "-rawin","-in",str(message),"-sigfile",str(signature)],capture_output=True)
    expected = {"control":0,"accepted":4,"candidate":1}.get(receipt["status"])
    if result.returncode or expected is None or receipt["points"] != expected:
        return False, 0
    return True, expected

try:
    passed, points = score(json.load(sys.stdin))
except (ValueError,KeyError,TypeError,OSError):
    passed, points = False, 0
print(json.dumps({"passed":passed,"credit":points}))
