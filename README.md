# Rattle Contract Checker Lab

By Aventure Cloud

## Recruiter summary

Executable vocabulary for requires/ensures contracts: contract objects, exhaustive small-domain checking, skipped inputs where the caller broke the deal, and concrete counterexample reporting. Offline, deterministic, standard library only, fictional data. 20 tests.

## Architecture

```mermaid
flowchart LR
  Contract[requires + ensures] --> Checker[Exhaustive small-domain check]
  Checker --> Pass[PASS with counts]
  Checker --> Counter[Counterexample: concrete failing input]
```

## How it works

Core logic lives in `src/` as small dataclasses and pure functions. `demo.py` prints a worked example; `eval_gate.py` checks real behaviour including reject and bypass cases and exits non-zero on failure. Knowledge notes are in `knowledge/`.

## Real run output

`python3 demo.py`:

```text
correct_max: PASS max2: checked=49 skipped(requires)=0 total=49 counterexamples=0
buggy_max: FAIL max2: checked=49 skipped(requires)=0 total=49 counterexamples=5
  counterexample inputs=(-3, -2) output=-3 kind=ensures: result is at least each input and equals one of them
  counterexample inputs=(-3, -1) output=-3 kind=ensures: result is at least each input and equals one of them
vec_at: PASS vec_at: checked=3 skipped(requires)=3 total=6 counterexamples=0
Skipped inputs are where requires was false: the caller, not the function, broke the deal, so nothing is owed there.
```

`python3 eval_gate.py`:

```text
PASS: correct max passes exhaustive check
PASS: buggy max fails with counterexamples
PASS: counterexample really breaks ensures
PASS: out-of-range index skipped by requires (not a failure)
PASS: in-range index passes ensures
PASS: exception on legal input is a counterexample
PASS: empty contract name rejected
PASS: empty domain rejected
PASS: sampled cases can miss the bug (honest limit)
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q   # or: uv run --with pytest -q
```

## Honest limits

This is a simulation of one idea, built for learning. It is not Rattle, it does not compile or check Rattle code, and exhaustive checking over a small finite domain is not a mathematical proof about all inputs. All data is fictional, everything runs offline with the Python standard library only, and nothing here is production software. Rattle itself, as reported at the time of writing, is a research preview: not maintained, not accepting contributions, not security audited, with known holes, and not for production use.

## License

MIT. See `LICENSE`.
