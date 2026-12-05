"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    summary = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    cov = data["coverage"]
    boot = summary["viol_cluster_bootstrap"]
    if cov["bm"] != summary["viol_coverage_bm"] or cov["binom"] != summary["viol_coverage_binom"]:
        problems.append("coverage counts differ from extension-summary.json")
    if cov["bm_ci"] != boot["bm_ci"] or cov["binom_ci"] != boot["binom_ci"]:
        problems.append("bootstrap intervals differ from extension-summary.json")
    rows = {}
    for line in open(os.path.join(PKG, "results", "extension", "tasks.jsonl")):
        r = json.loads(line)
        rows[f"s{r['seed']}-{'edf' if r['edf'] else 'sp'}-t{r['task']}"] = r
    for c in data["cases"]:
        r = rows.get(c["id"])
        if r is None:
            problems.append(f"case {c['id']} not in tasks.jsonl")
            continue
        for k, v in c.items():
            if k in r and r[k] != v:
                problems.append(f"case {c['id']} field {k} differs")
        err = abs(r["viol"] - r["gt_viol"])
        if c["covered_bm"] != (err <= data["z"] * r["viol_se_bm"]) or c["covered_binom"] != (err <= data["z"] * r["viol_se_binom"]):
            problems.append(f"case {c['id']} coverage flag differs")
    if len(data["cases"]) != sum(1 for r in rows.values() if 0 < r["gt_viol"] < 1):
        problems.append("case count differs from eligible rows")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
