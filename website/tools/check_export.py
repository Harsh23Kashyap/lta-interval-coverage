"""Check an exported case against the site's data.json: provenance, the case values, and both coverage verdicts recomputed.

Usage: python3 website/tools/check_export.py <export.json> (run from the package folder or anywhere; data.json is found beside this file)."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATHS = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
CLAIMS = os.path.join(HERE, "..", "..", "claims.json")


def main(path):
    exp = json.load(open(path))
    data_path = next(p for p in DATA_PATHS if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in json.load(open(CLAIMS))["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in claims.json")
    case = exp.get("case", {})
    ref = next((c for c in data["cases"] if c["id"] == case.get("id")), None)
    if ref is None:
        problems.append(f"case {case.get('id')} is not in data.json")
    else:
        if case != ref:
            problems.append("case values differ from data.json")
        z = data["z"]
        err = abs(ref["viol"] - ref["gt_viol"])
        for name, se, flag in (("batch_means", ref["viol_se_bm"], "covered_bm"), ("binomial", ref["viol_se_binom"], "covered_binom")):
            lo, hi = max(0.0, ref["viol"] - z * se), ref["viol"] + z * se
            got = exp.get("intervals", {}).get(name, [None, None])
            if got[0] is None or abs(got[0] - lo) > 1e-12 or abs(got[1] - hi) > 1e-12:
                problems.append(f"{name} interval differs from estimate plus or minus z standard errors")
            if (err <= z * se) != ref[flag] or case.get(flag) != ref[flag]:
                problems.append(f"{flag} verdict does not recompute")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", case.get("id"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
