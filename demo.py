"""Demo: contracts, exhaustive checking, counterexamples. Offline."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))
from rattle_contract_checker.core import (buggy_max, check_exhaustive,
    correct_max, max_contract, vec_at, vec_at_contract)

def main():
    domain = [range(-3, 4), range(-3, 4)]
    for label, fn in [("correct_max", correct_max), ("buggy_max", buggy_max)]:
        r = check_exhaustive(max_contract(), fn, domain)
        print(f"{label}: {r.summary()}")
        for c in r.counterexamples[:2]:
            print("  " + c.describe())
    vecs = [(10, 20, 30)]
    r = check_exhaustive(vec_at_contract(), vec_at, [vecs, range(-1, 5)])
    print(f"vec_at: {r.summary()}")
    print("Skipped inputs are where requires was false: the caller, not "
          "the function, broke the deal, so nothing is owed there.")

if __name__ == "__main__":
    main()
