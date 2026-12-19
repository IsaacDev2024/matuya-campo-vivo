#!/usr/bin/env python3
"""Mechanical gate checks for the six-phase ABSS methodology.
Usage: python tools/check_gate.py <phase 1-6> [--matrix traceability_matrix.yaml]
       [--tests sim/src/test] [--test-cmd "mvn -q test"]"""
import argparse, pathlib, re, subprocess, sys
import yaml  # pip install pyyaml

VERDICTS = {"met", "partially met", "not met"}
EMPTY = {"", "tbd", "-", "--", "---", "none"}

def empty(v):
    if v is None: return True
    if isinstance(v, (list, dict)): return not v
    return str(v).strip().lower() in EMPTY

def as_list(v):
    if v is None: return []
    if isinstance(v, list): return [str(x).strip() for x in v]
    return [s.strip() for s in re.split(r"[,;]", str(v)) if s.strip()]

def not_implemented(r):
    return "not implemented" in str(r.get("status", "")).lower()

def check(phase, m, tests_dir, test_cmd):
    out = []
    def req(ok, msg): out.append((bool(ok), msg))
    objs = m.get("objectives") or []
    reqs = m.get("requirements") or []
    rows = m.get("matrix") or []
    behs = m.get("behaviours") or []
    obj_ids = {o.get("id") for o in objs}
    if phase >= 1:
        req(objs, "G1 at least one objective")
        for o in objs:
            for f in ("indicator", "acceptance_criterion", "method"):
                req(not empty(o.get(f)), f"G1 {o.get('id')}: {f}")
    if phase >= 2:
        req(reqs, "G2 at least one requirement")
        for r in reqs:
            for f in ("statement", "scope", "completion_criterion", "source"):
                req(not empty(r.get(f)), f"G2 {r.get('id')}: {f}")
            links = [o for o in as_list(r.get("rationale")) if not empty(o)]
            req(links, f"G2 {r.get('id')}: traced to an objective (flag for the modeller if deliberately none)")
            for o in links:
                req(o in obj_ids, f"G2 {r.get('id')}: rationale {o} is a known objective")
        req(m.get("data_sources"), "G2 data sources assessed")
        for d in m.get("data_sources") or []:
            for f in ("relevance", "completeness", "reliability", "sufficiency"):
                req(not empty(d.get(f)), f"G2 data {d.get('id')}: {f}")
    if phase >= 3:
        covered = {x for r in rows for x in as_list(r.get("requirement"))}
        for r in reqs:
            req(r.get("id") in covered, f"G3 requirement {r.get('id')} has a matrix row")
        for r in rows:
            for f in ("row", "requirement", "behaviour_or_protocol"):
                req(not empty(r.get(f)), f"G3 row {r.get('row')}: {f}")
            req(not empty(r.get("parameters")) or not empty(r.get("data_source")),
                f"G3 row {r.get('row')}: parameters or data_source")
        req(behs, "G3 behaviour records present in 'behaviours'")
        for b in behs:
            for f in ("trigger", "conditions", "effect", "source", "oracle"):
                req(not empty(b.get(f)), f"G3 behaviour {b.get('id')}: {f}")
        fc = m.get("factor_catalogue") or {}
        for k in ("policy_levers", "model_design", "uncertain_parameters", "uncontrolled", "responses"):
            req(k in fc, f"G3 factor catalogue class '{k}' present")
    if phase >= 4:
        test_text = ""
        if tests_dir and pathlib.Path(tests_dir).exists():
            test_text = "\n".join(p.read_text(errors="ignore") for pat in ("*Test*.java", "test_*.py")
                                  for p in pathlib.Path(tests_dir).rglob(pat) if ".venv" not in p.parts)
        req(test_text, f"G4 test sources found in {tests_dir}")
        for r in rows:
            if not_implemented(r): continue
            rid = str(r.get("row"))
            req(not empty(r.get("implementation_units")), f"G4 row {rid}: implementation_units")
            req(not empty(r.get("test")), f"G4 row {rid}: test")
            if test_text:
                req(re.search(rf"\b{re.escape(rid)}\b", test_text), f"G4 row {rid}: cited by a test")
            p = r.get("provenance") or {}
            ai = p.get("ai_assisted", p.get("ai_assisted_commits", p.get("ai_assisted_units")))
            if ai not in (None, False) and str(ai).lower() not in {"no", "false", "[]"}:
                for f, alt in (("tool", None), ("model", None), ("date", "commit_dates"), ("reviewer", None)):
                    req(not empty(p.get(f, p.get(alt) if alt else None)), f"G4 row {rid}: provenance.{f}")
        if test_cmd:
            rc = subprocess.run(test_cmd, shell=True).returncode
            req(rc == 0, f"G4 test suite passes ({test_cmd})")
        else:
            req(False, "G4 test suite run (pass --test-cmd; the gate needs passing tests)")
    if phase >= 5:
        for o in objs:
            req(str(o.get("verdict", "")).lower() in VERDICTS, f"G5 {o.get('id')}: confirmed verdict in {sorted(VERDICTS)}")
            req(not empty(o.get("evidence")), f"G5 {o.get('id')}: evidence")
        for r in rows:
            if not_implemented(r): continue
            req(not empty(r.get("validation_evidence")), f"G5 row {r.get('row')}: validation_evidence (or 'not varied')")
    if phase >= 6:
        req(pathlib.Path("docs/06_release.md").exists(), "G6 docs/06_release.md exists")
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", type=int, choices=range(1, 7))
    ap.add_argument("--matrix", default="traceability_matrix.yaml")
    ap.add_argument("--tests", default="sim/src/test")
    ap.add_argument("--test-cmd", default=None)
    a = ap.parse_args()
    m = yaml.safe_load(open(a.matrix, encoding="utf-8")) or {}
    res = check(a.phase, m, a.tests, a.test_cmd)
    fails = [msg for ok, msg in res if not ok]
    for ok, msg in res: print(("PASS " if ok else "FAIL ") + msg)
    print(f"\nGate {a.phase}: {len(res) - len(fails)}/{len(res)} mechanical checks passed")
    sys.exit(1 if fails else 0)
