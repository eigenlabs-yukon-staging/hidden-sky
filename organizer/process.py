"""Process a new or supplemented witness on the trusted organizer worker."""
import argparse
import json
import tempfile
from pathlib import Path
from audit import issue, read
from judge import assess

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ["witness","plan","cohort","owner","db","key"]:
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        args.assessment=str(Path(folder,"assessment.json"))
        Path(args.assessment).write_text(json.dumps(assess(read(args.witness),read(args.plan))))
        issue(args)
