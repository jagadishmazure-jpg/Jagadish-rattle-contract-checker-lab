import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
import pytest
from rattle_contract_checker.core import *

def test_correct_max_exhaustive_passes():
    r = check_exhaustive(max_contract(), correct_max, [range(-4,5)]*2)
    assert r.passed and r.checked == 81 and r.skipped == 0

def test_buggy_max_fails():
    r = check_exhaustive(max_contract(), buggy_max, [range(-4,5)]*2)
    assert not r.passed and r.counterexamples

def test_counterexample_is_genuine():
    r = check_exhaustive(max_contract(), buggy_max, [range(0,4)]*2)
    c = r.counterexamples[0]
    assert c.inputs[1] > c.inputs[0] and c.output == c.inputs[0]

def test_requires_skips_illegal_index():
    assert evaluate_contract(vec_at_contract(), vec_at, ((9,8), 7))[0] == "skipped"
    assert evaluate_contract(vec_at_contract(), vec_at, ((9,8), -1))[0] == "skipped"

def test_vec_at_passes_where_legal():
    r = check_exhaustive(vec_at_contract(), vec_at, [[(5,6,7)], range(-2,6)])
    assert r.passed and r.checked == 3 and r.skipped == 5

def test_exception_counts_as_failure():
    def boom(a,b): raise ValueError("x")
    r = check_exhaustive(max_contract(), boom, [[1],[1]])
    assert not r.passed and r.counterexamples[0].kind == "exception"

def test_empty_name_rejected():
    with pytest.raises(ValueError):
        Contract(name="", requires=lambda a: True, ensures=lambda a,r: True)

def test_non_callable_rejected():
    with pytest.raises(ValueError):
        Contract(name="x", requires=True, ensures=lambda a,r: True)

def test_empty_domain_rejected():
    with pytest.raises(ValueError):
        check_exhaustive(max_contract(), correct_max, [range(3), []])

def test_no_domains_rejected():
    with pytest.raises(ValueError):
        check_exhaustive(max_contract(), correct_max, [])

def test_coverage_fraction():
    r = check_exhaustive(vec_at_contract(), vec_at, [[(1,2)], range(0,4)])
    assert r.coverage == 0.5

def test_max_counterexamples_capped():
    r = check_exhaustive(max_contract(), buggy_max, [range(10)]*2, max_counterexamples=3)
    assert len(r.counterexamples) == 3

def test_sampled_check_can_miss_bug():
    assert check_contract(max_contract(), buggy_max, [(5,1),(5,5)]).passed

def test_sampled_check_catches_when_sampled():
    r = check_contract(max_contract(), buggy_max, [(1,5)])
    assert not r.passed and r.counterexamples[0].inputs == (1,5)

def test_all_skipped_is_not_a_pass():
    # Vacuous truth guard: checking nothing must not look like success.
    r = check_exhaustive(vec_at_contract(), vec_at, [[(1,)], [9,10]])
    assert r.checked == 0 and not r.passed

def test_summary_mentions_counts():
    s = check_exhaustive(max_contract(), correct_max, [[1,2],[1,2]]).summary()
    assert "PASS" in s and "checked=4" in s

def test_describe_counterexample():
    r = check_exhaustive(max_contract(), buggy_max, [[1],[2]])
    assert "counterexample" in r.counterexamples[0].describe()

def test_custom_contract_discount():
    c = Contract(name="discount", requires=lambda a: 0 <= a[1] <= 100,
                 ensures=lambda a,r: 0 <= r <= a[0])
    r = check_exhaustive(c, lambda price,pct: price*(100-pct)//100,
                         [[100,200],[0,50,100,150]])
    assert r.passed and r.skipped == 2

def test_wrong_discount_caught():
    c = Contract(name="discount", requires=lambda a: 0 <= a[1] <= 100,
                 ensures=lambda a,r: r <= a[0])
    r = check_exhaustive(c, lambda price,pct: price+pct, [[100],[10]])
    assert not r.passed

def test_result_defaults():
    r = CheckResult(contract_name="x")
    assert r.total_inputs == 0 and r.coverage == 0.0 and not r.passed
