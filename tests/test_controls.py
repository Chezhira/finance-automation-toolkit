import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "01-bank-reconciliation"))
from recon_engine import exact_match, near_match, amount_only_match


def side(**change):
    row = dict(entity="A", currency="USD", amount=100, matched=False,
               date=pd.Timestamp("2026-11-01"), reference="ABC")
    return pd.DataFrame([{**row, **change}])


@pytest.mark.parametrize("match", [exact_match, near_match, amount_only_match])
def test_scope(match):
    for other in (side(currency="TZS"), side(entity="B"), side(currency=" "),
                  side(entity=None), side().drop(columns="currency")):
        assert not match(side(), other)[0].matched.any()
    assert match(side(), side(currency=" usd "))[0].matched.all()


@pytest.mark.parametrize("match", [exact_match, near_match, amount_only_match])
def test_ambiguity(match):
    two = pd.concat([side(), side()], ignore_index=True)
    assert not match(side(), two)[0].matched.any()
    assert not match(two, side())[0].matched.any()
