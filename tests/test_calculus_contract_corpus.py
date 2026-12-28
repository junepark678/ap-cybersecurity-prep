"""Frozen calculus contract corpus (#359, PR #428): the union of two independent gate lists.

`app/src/calculator/calculus-contract-corpus.json` holds, per row, the expression, the outcome
class and the expected value literal. This test (1) pins what the corpus may contain, so a gate
cannot be loosened by editing the JSON, and (2) recomputes every expected value from the closed
forms and series in `calculus_contract_oracle.py` at 120 digits and compares it with the stored
literal. No expected number comes from running the app. The TypeScript side
(`calculus-contract.test.ts`) judges the app against the same file.
"""

import json
from decimal import Decimal as D
from pathlib import Path

import calculus_contract_oracle as oracle

CORPUS = Path(__file__).parents[1] / "app/src/calculator/calculus-contract-corpus.json"
NC, UII, IC = ["notConverged"], ["undefinedInInterval"], ["illConditioned"]
BOTH = ["notConverged", "undefinedInInterval"]

# expression -> (outcome, allowed codes, ruling).
# The frozen contract: reconcile-428 K1-K11, and K12 and K13 of #720.
PINNED = {
    "derivative(exp(x),1)": ("value", None, None),
    "derivative(sin(x),pi)": ("value", None, None),
    "derivative(x^2,1.1)": ("value", None, None),
    "derivative(1e10+x,1)": ("value-or-failure", NC, "K3"),
    "derivative(1e9+abs(x),0)": ("failure", NC, None),
    "derivative(1e15+sin(x),1)": ("value-or-failure", NC, "K12"),
    "derivative(abs(x),0)": ("failure", NC, None),
    "derivative(abs(x),1e-12)": ("value-or-failure", NC, "K5"),
    "derivative(sqrt(abs(x)),0)": ("failure", NC, None),
    "derivative(x^(2/3),0)": ("failure", NC, None),
    "derivative(x^(1/3),0)": ("failure", NC, None),
    "derivative(floor(x),1)": ("failure", NC, None),
    "derivative(floor(x),0.5)": ("zero", None, None),
    "derivative(max(x,0),-1)": ("zero", None, None),
    "derivative(exp(600*x),0)": ("value", None, None),
    "derivative(x^1000,1)": ("value", None, None),
    "derivative(x*exp(-abs(x)),0)": ("value", None, None),
    "derivative(x*exp(-10000*x^2),0)": ("value", None, None),
    "derivative(x^3,2)": ("value", None, None),
    "derivative(exp(x^2),1)": ("value", None, None),
    "derivative(ln(x),0.001)": ("value", None, None),
    "derivative(sqrt(x),0.5)": ("value", None, None),
    "derivative(sqrt(x),0)": ("failure", ["invalidDomain"], None),
    "derivative(sin(x),pi/2)": ("zero", None, None),
    "derivative(exp(x),700)": ("value", None, None),
    "derivative(sin(x),30)": ("value", None, None),
    "derivative(1000+50*sin(x),2)": ("value", None, None),
    "derivative((1e12+x)-1e12,1)": ("value-or-failure", NC, "K4"),
    "integral(tan(x),-2,2)": ("failure", BOTH, "K8"),
    "integral(20+tan(x),-2,2)": ("failure", BOTH, "K8"),
    "integral(x/(x^2-1),-2,2)": ("failure", BOTH, "K8"),
    "integral(3+x/(x^2-1),-2,2)": ("failure", BOTH, "K8"),
    "integral(1e-12/x,0,1)": ("failure", NC, None),
    "integral(1/x,0,1)": ("failure", NC, None),
    "integral(1/x,-1,1)": ("failure", UII, None),
    "integral(1/(x-0.1),0,1)": ("failure", UII, None),
    "integral(1/(1-x),0,1)": ("failure", NC, None),
    "integral(exp(-x),0,10000)": ("value", None, None),
    "integral(1+exp(-x),0,10000)": ("value", None, None),
    "integral(x^10000,0,1)": ("value", None, None),
    "integral(1+x^10000,0,1)": ("value", None, None),
    "integral(floor(x),0,1)": ("zero", None, None),
    "integral(ln(x),0,1)": ("value", None, None),
    "integral(1/sqrt(x),0,1)": ("value", None, "K6"),
    "integral(exp(-x^2),0,1)": ("value", None, None),
    "integral(x^2,0,1)": ("value", None, None),
    "integral(x,3,1)": ("value", None, None),
    "integral(x,2,2)": ("zero", None, None),
    "integral(1/x,1e308,1.5e308)": ("value", None, None),
    "integral(5e307,0,4)": ("failure", ["overflow"], None),
    "integral(1e15*(3*x^2-1),0,1)": ("zero", None, None),
    "integral(1e-12*x^2,0,1)": ("value", None, None),
    "integral(1e300,0,1e-320)*1e20": ("value-or-failure", IC, "K7"),
    "integral(1e300,0,1e-320)": ("value-or-failure", IC, "K7"),
    "integral(1e300,0,1e-323)": ("value-or-failure", IC, "K7"),
    "integral(1e300,0,1e-323)*1e20": ("value-or-failure", IC, "K7"),
    "integral(sin(50*x),0,10)": ("value", None, None),
    "integral(sin(100*x),0,10)": ("value", None, None),
    "integral(sin(10000*x),0,10)": ("failure", NC, None),
    "integral(sin(1e9*x),0,1)": ("failure", IC, "K9"),
    "integral(derivative(abs(x),x),-1,1)": ("zero", None, "K13"),
    "integral(x,0,)": ("failure", ["syntax"], None),
    "integral(sin(x)/x,0,pi)": ("value", None, None),
    "integral(sin(x),-pi,pi)": ("zero", None, None),
    "integral(abs(x-1),0,3)": ("value", None, None),
    "integral(floor(x),0,2.5)": ("value", None, None),
    "integral(floor(3*x),0,2.5)": ("value", None, None),
    "integral(floor(x+0.749),0,1)": ("value", None, None),
    "integral(floor(x+0.749)+x,0,1)": ("value", None, None),
    "integral(exp(-x^2),-1000,1000)": ("value", None, None),
    "integral(1/(x-1)^2,0,3)": ("failure", BOTH, "K8"),
    "integral(exp(x),0,1000)": ("failure", UII, None),
    "integral(1/sqrt(1-x^2),0,1)": ("value-or-failure", NC, "K6"),
    "integral(exp(-(x-300)^2),-1000,1000)": ("limitation", None, None),
    "integral(5+1e-12/x,0,1)": ("limitation", None, None),
}
LIMITATIONS = {"integral(exp(-(x-300)^2),-1000,1000)", "integral(5+1e-12/x,0,1)"}

# Integral tolerances: (kind, value). Derivative values are always 1e-8 relative; zeros are exact.
INTEGRAL_TOLERANCE = {
    "integral(exp(-x),0,10000)": ("relative", "1e-9"),
    "integral(1+exp(-x),0,10000)": ("absolute", "1e-9"),
    "integral(x^10000,0,1)": ("relative", "1e-9"),
    "integral(1+x^10000,0,1)": ("absolute", "1e-9"),
    "integral(ln(x),0,1)": ("relative", "1e-9"),
    "integral(1/sqrt(x),0,1)": ("absolute", "1e-9"),
    "integral(exp(-x^2),0,1)": ("absolute", "1e-9"),
    "integral(x^2,0,1)": ("absolute", "1e-9"),
    "integral(x,3,1)": ("absolute", "1e-9"),
    "integral(1/x,1e308,1.5e308)": ("relative", "1e-9"),
    "integral(1e-12*x^2,0,1)": ("relative", "1e-9"),
    "integral(1e300,0,1e-320)*1e20": ("relative", "1e-9"),
    "integral(1e300,0,1e-320)": ("relative", "1e-9"),
    "integral(1e300,0,1e-323)": ("relative", "1e-9"),
    "integral(1e300,0,1e-323)*1e20": ("relative", "1e-9"),
    "integral(sin(50*x),0,10)": ("relative", "1e-9"),
    "integral(sin(100*x),0,10)": ("relative", "1e-9"),
    "integral(sin(x)/x,0,pi)": ("absolute", "1.9e-9"),
    "integral(abs(x-1),0,3)": ("absolute", "2.5e-8"),
    "integral(floor(x),0,2.5)": ("absolute", "2e-8"),
    "integral(floor(3*x),0,2.5)": ("relative", "1e-8"),
    "integral(floor(x+0.749),0,1)": ("relative", "1e-8"),
    "integral(floor(x+0.749)+x,0,1)": ("relative", "1e-8"),
    "integral(exp(-x^2),-1000,1000)": ("absolute", "1.8e-9"),
    "integral(1/sqrt(1-x^2),0,1)": ("absolute", "1.6e-8"),
}


def load():
    return json.loads(CORPUS.read_text(encoding="utf-8"))


def test_union_covers_both_authors_gate_lists():
    rows = load()
    sources = {source for row in rows for source in row["sources"]}
    assert {f"astra-428#{n:02d}" for n in range(1, 61)} <= sources
    fable = (
        [f"D{n:02d}" for n in (*range(1, 8), *range(9, 25))]
        + [f"I{n:02d}" for n in (1, 2, 3, *range(5, 35), 36, 37)]
        + ["N1", "N2"]
    )
    assert len(fable) == 60
    assert {f"fable-428#{name}" for name in fable} <= sources
    assert len(rows) == 77  # 75 gates and 2 documented limitations


def test_every_row_is_pinned_and_nothing_is_loosened():
    rows = load()
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids))
    expressions = [row["expression"] for row in rows if "expression" in row]
    assert sorted(expressions) == sorted(PINNED)
    structural = [row for row in rows if "expression" not in row]
    assert [row["outcome"] for row in structural] == ["structural-failure", "structural-value"]
    assert structural[0]["codes"] == ["limitExceeded"] and structural[0]["scheduled"] is True
    assert len(structural[0]["rows"]) == 32 and structural[0]["rows"][-1]["text"] == "f31(1)"
    scope_rows = [row["text"] for row in structural[1]["rows"]]
    assert scope_rows == ["t=10", "f(t)=integral(t*x,0,1)", "f(4)"]
    assert structural[1]["tolerance"] == {"kind": "absolute", "value": "1e-9"}
    assert structural[1]["expected"] == "2"
    for row in rows:
        if "expression" not in row:
            continue
        outcome, codes, ruling = PINNED[row["expression"]]
        assert row["outcome"] == outcome, row["id"]
        assert row.get("codes") == codes, row["id"]
        assert row.get("ruling") == ruling, row["id"]
        assert row["gate"] is (row["expression"] not in LIMITATIONS), row["id"]
        assert row.get("limitation", False) is (row["expression"] in LIMITATIONS), row["id"]
        assert row["sources"] and row["derivation"] and row["class"], row["id"]
        if outcome in ("value", "value-or-failure", "zero"):
            tolerance = row["tolerance"]
            if outcome == "zero":
                assert tolerance == {"kind": "exact", "value": "0"}, row["id"]
                assert row["expected"] == "0", row["id"]
            elif row["expression"].startswith("derivative("):
                assert tolerance == {"kind": "relative", "value": "1e-8"}, row["id"]
            else:
                pinned = INTEGRAL_TOLERANCE[row["expression"]]
                assert (tolerance["kind"], tolerance["value"]) == pinned, row["id"]
        else:
            assert "expected" not in row and "tolerance" not in row, row["id"]


def test_alternatives_are_enumerated_and_exclude_every_other_number():
    for row in load():
        if row["outcome"] == "value-or-failure":
            # K3-K7, K12: the value, or the one named failure; any other number is a defect.
            assert len(row["codes"]) == 1 and row["expected"] != "0", row["id"]


def test_expected_values_match_the_independent_oracle():
    checked = 0
    for row in load():
        if "oracle" not in row:
            continue
        derived = oracle.evaluate(row["oracle"])
        stored = D(row["expected"])
        scale = max(abs(derived), D("1e-300"))
        assert abs(derived - stored) <= scale * D("1e-27"), (row["id"], str(derived))
        checked += 1
    assert checked == 52


def test_oracle_closed_forms_against_known_constants():
    # Anchors for the series themselves: well-known leading digits of the constants.
    assert str(oracle.evaluate("e"))[:27] == "2.7182818284590452353602874"
    assert str(oracle.evaluate("half-pi"))[:20] == "1.570796326794896619"
    assert str(oracle.evaluate("gaussian-unit"))[:18] == "0.7468241328124270"
    assert str(oracle.evaluate("sine-integral-pi"))[:18] == "1.8519370519824661"
