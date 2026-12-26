"""Requires/ensures contract evaluation over small finite domains.

Simulation only: this is not Rattle, not a proof assistant, and proves
nothing about real programs. It exhaustively tries every input in a
small domain the caller supplies, which is the honest, checkable idea
behind the lab: a contract is a promise about inputs and outputs.
"""
from dataclasses import dataclass, field
from itertools import product
from typing import Callable, Iterable, Mapping, Sequence

@dataclass(frozen=True)
class Contract:
    """A named promise: requires guards inputs, ensures guards outputs."""
    name: str
    requires: Callable[[tuple], bool]
    ensures: Callable[[tuple, object], bool]
    requires_text: str = ""
    ensures_text: str = ""
    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("contract name must not be empty")
        if not callable(self.requires) or not callable(self.ensures):
            raise ValueError("requires and ensures must be callable")

@dataclass(frozen=True)
class Counterexample:
    """One concrete input that breaks the promise, with the reason."""
    inputs: tuple
    output: object
    kind: str  # "ensures" or "exception"
    detail: str
    def describe(self) -> str:
        return f"counterexample inputs={self.inputs!r} output={self.output!r} kind={self.kind}: {self.detail}"

@dataclass
class CheckResult:
    contract_name: str
    total_inputs: int = 0
    checked: int = 0          # inputs satisfying requires
    skipped: int = 0          # inputs rejected by requires
    counterexamples: list = field(default_factory=list)
    @property
    def passed(self) -> bool:
        return not self.counterexamples and self.checked > 0
    @property
    def coverage(self) -> float:
        return self.checked / self.total_inputs if self.total_inputs else 0.0
    def summary(self) -> str:
        verdict = "PASS" if self.passed else "FAIL"
        return (f"{verdict} {self.contract_name}: checked={self.checked} "
                f"skipped(requires)={self.skipped} total={self.total_inputs} "
                f"counterexamples={len(self.counterexamples)}")

def evaluate_contract(contract: Contract, func: Callable, inputs: tuple):
    """Check one input. Returns (status, output_or_none).

    status is 'skipped' when requires is false (caller broke the deal,
    so the function owes nothing), 'pass', or 'fail'.
    """
    if not contract.requires(inputs):
        return "skipped", None
    try:
        output = func(*inputs)
    except Exception as exc:  # a crash on a legal input breaks ensures
        return "fail", Counterexample(inputs, None, "exception", f"{type(exc).__name__}: {exc}")
    if contract.ensures(inputs, output):
        return "pass", output
    return "fail", Counterexample(inputs, output, "ensures",
                                   contract.ensures_text or "ensures clause is false")

def check_exhaustive(contract: Contract, func: Callable,
                     domains: Sequence[Iterable], max_counterexamples: int = 5) -> CheckResult:
    """Try every combination from the finite domains. Small domains only."""
    if not domains:
        raise ValueError("at least one input domain is required")
    materialised = [list(d) for d in domains]
    if any(len(d) == 0 for d in materialised):
        raise ValueError("input domains must not be empty")
    if max_counterexamples < 1:
        raise ValueError("max_counterexamples must be at least 1")
    result = CheckResult(contract_name=contract.name)
    for inputs in product(*materialised):
        result.total_inputs += 1
        status, payload = evaluate_contract(contract, func, inputs)
        if status == "skipped":
            result.skipped += 1
        elif status == "pass":
            result.checked += 1
        else:
            result.checked += 1
            if len(result.counterexamples) < max_counterexamples:
                result.counterexamples.append(payload)
    return result

def check_contract(contract: Contract, func: Callable, cases: Iterable[tuple]) -> CheckResult:
    """Check an explicit list of input tuples (sampled, not exhaustive)."""
    result = CheckResult(contract_name=contract.name)
    for inputs in cases:
        inputs = tuple(inputs)
        result.total_inputs += 1
        status, payload = evaluate_contract(contract, func, inputs)
        if status == "skipped":
            result.skipped += 1
        elif status == "pass":
            result.checked += 1
        else:
            result.checked += 1
            result.counterexamples.append(payload)
    return result

# --- Worked examples used by demo, gate and tests ---------------------------
def max_contract() -> Contract:
    return Contract(
        name="max2",
        requires=lambda a: True,
        ensures=lambda a, r: r >= a[0] and r >= a[1] and r in a,
        requires_text="any two integers",
        ensures_text="result is at least each input and equals one of them")

def buggy_max(a: int, b: int) -> int:
    return a if a > b else a  # bug: returns a even when b is larger

def correct_max(a: int, b: int) -> int:
    return a if a >= b else b

def vec_at_contract() -> Contract:
    # Mirrors the Vec::at idea: index must be inside the list.
    return Contract(
        name="vec_at",
        requires=lambda a: 0 <= a[1] < len(a[0]),
        ensures=lambda a, r: r == a[0][a[1]],
        requires_text="0 <= index < len(vec)",
        ensures_text="result equals vec[index]")

def vec_at(vec, index):
    return vec[index]
