"""Score independently supplied software test observations without claiming independence."""
import argparse
import json
from pathlib import Path
import sys

import palace
import replay_benchmark

def evaluate(record):
    palace.fields(record, "schema_version study_id implementation_commit reviewer_label observations")
    palace.require(type(record["schema_version"]) is int and record["schema_version"] == 1, "unsupported schema")
    palace.identifier(record["study_id"])
    palace.identifier(record["reviewer_label"])
    commit = record["implementation_commit"]
    palace.require(isinstance(commit,str) and len(commit)==40 and all(c in "0123456789abcdef" for c in commit), "invalid implementation commit")
    rows=record["observations"]
    palace.require(isinstance(rows,list) and 0 < len(rows) <= 1000, "invalid observations")
    ids=set()
    normalized=[]
    for row in rows:
        palace.fields(row,"case expected_integrity_valid accepted evidence_sha256")
        key=palace.identifier(row["case"])
        palace.require(key not in ids,"duplicate case")
        ids.add(key)
        palace.require(type(row["expected_integrity_valid"]) is bool,"invalid expected label")
        palace.require(isinstance(row["accepted"],dict) and set(row["accepted"]) == set(replay_benchmark.METHODS),"unmatched methods")
        palace.require(all(type(v) is bool for v in row["accepted"].values()),"invalid outcome")
        digest=row["evidence_sha256"]
        palace.require(isinstance(digest,str) and palace.SHA.fullmatch(digest),"invalid evidence reference")
        normalized.append(row)
    return {"schema_version":1,"study_id":record["study_id"],"implementation_commit":commit,
            "reviewer_label":record["reviewer_label"],
            "input_digest":palace.digest(palace.encode(record)),
            "basis":"caller-declared software observations",
            "independence":"not_authenticated","evidence_content":"not_inspected",
            "scientific_status":"UNASSURED","authorization":"NONE",
            "case_count":len(rows),
            "metrics":{m:replay_benchmark.score(normalized,m) for m in replay_benchmark.METHODS},
            "limitations":["No fixtures are executed or authenticated by this scorer.",
                           "Expected labels and outcomes are supplied by the caller.",
                           "Counts are descriptive and do not establish scientific validity."]}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("record")
    p.add_argument("output")
    args=p.parse_args(argv)
    try:
        result=evaluate(palace.decode(palace.read(Path(args.record))))
        with Path(args.output).open("xb") as stream:
            stream.write(palace.encode(result))
        print(json.dumps(result,indent=2))
        return 0
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print("Blocked: "+str(exc),file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
