"""Eval gate: checks real behaviour, including reject/bypass cases."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))
from rattle_contract_checker.core import (Contract, buggy_max,
    check_contract, check_exhaustive, correct_max, evaluate_contract,
    max_contract, vec_at, vec_at_contract)

def main():
    checks = []
    def record(name, ok):
        checks.append(ok); print(f"{'PASS' if ok else 'FAIL'}: {name}")
    r = check_exhaustive(max_contract(), correct_max, [range(-5,6)]*2)
    record("correct max passes exhaustive check", r.passed and r.checked == 121)
    r = check_exhaustive(max_contract(), buggy_max, [range(-5,6)]*2)
    record("buggy max fails with counterexamples", not r.passed and bool(r.counterexamples))
    record("counterexample really breaks ensures",
           all(not (c.output >= c.inputs[0] and c.output >= c.inputs[1])
               for c in r.counterexamples))
    status, _ = evaluate_contract(vec_at_contract(), vec_at, ((1,2,3), 5))
    record("out-of-range index skipped by requires (not a failure)", status == "skipped")
    status, out = evaluate_contract(vec_at_contract(), vec_at, ((1,2,3), 1))
    record("in-range index passes ensures", status == "pass" and out == 2)
    def boom(a, b): raise RuntimeError("boom")
    r = check_exhaustive(max_contract(), boom, [[1],[2]])
    record("exception on legal input is a counterexample",
           not r.passed and r.counterexamples[0].kind == "exception")
    try:
        Contract(name=" ", requires=lambda a: True, ensures=lambda a, r: True); ok=False
    except ValueError: ok=True
    record("empty contract name rejected", ok)
    try:
        check_exhaustive(max_contract(), correct_max, [[]]); ok=False
    except ValueError: ok=True
    record("empty domain rejected", ok)
    r = check_contract(max_contract(), buggy_max, [(1,1),(3,1),(2,2)])
    record("sampled cases can miss the bug (honest limit)", r.passed)
    print("GATE: PASS" if all(checks) else "GATE: FAIL")
    return 0 if all(checks) else 1

if __name__ == "__main__":
    raise SystemExit(main())
