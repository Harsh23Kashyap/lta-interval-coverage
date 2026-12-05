"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
Z = 1.96
CASE_FIELDS = ("seed", "u", "edf", "task", "period", "gt_viol", "viol", "viol_se_bm", "viol_se_binom", "viol_lag1", "n_hyper")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def cases():
    """Every task row eligible for the violation endpoint (exact rate strictly between 0 and 1, as in scripts/analyze.py), with both coverage flags."""
    out = []
    for line in open(os.path.join(PKG, "results", "extension", "tasks.jsonl")):
        r = json.loads(line)
        if not 0 < r["gt_viol"] < 1:
            continue
        err = abs(r["viol"] - r["gt_viol"])
        c = {k: r[k] for k in CASE_FIELDS}
        c["id"] = f"s{r['seed']}-{'edf' if r['edf'] else 'sp'}-t{r['task']}"
        c["covered_bm"] = err <= Z * r["viol_se_bm"]
        c["covered_binom"] = err <= Z * r["viol_se_binom"]
        out.append(c)
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    summary = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    rows = cases()
    assert sum(c["covered_bm"] for c in rows) == summary["viol_coverage_bm"]["covered"]
    assert sum(c["covered_binom"] for c in rows) == summary["viol_coverage_binom"]["covered"]
    assert len(rows) == summary["viol_coverage_bm"]["of"]
    data = {"schema": 1, "package_version": "1.0.0", "z": Z,
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "coverage": {"bm": summary["viol_coverage_bm"], "binom": summary["viol_coverage_binom"],
                         "bm_ci": summary["viol_cluster_bootstrap"]["bm_ci"], "binom_ci": summary["viol_cluster_bootstrap"]["binom_ci"],
                         "target": [0.92, 0.98]},
            "cases": rows}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(rows), "cases")


if __name__ == "__main__":
    main()
