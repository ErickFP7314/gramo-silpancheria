from decimal import Decimal

import pytest

from cba.shared.dinero import bs_kg_a_bs_g, q2, q4


def test_trampa_9_545_se_presenta_9_55():
    assert q2(Decimal("9.545")) == Decimal("9.55")
    assert q2(Decimal("10.425")) == Decimal("10.43")


def test_q2_half_up_no_bancario():
    assert q2(Decimal("0.125")) == Decimal("0.13")
    assert q2(Decimal("2.5")) == Decimal("2.50")


def test_q4():
    assert q4(Decimal("0.12345")) == Decimal("0.1235")


def test_bs_kg_a_bs_g():
    assert bs_kg_a_bs_g(Decimal("28")) == Decimal("0.028")
    assert bs_kg_a_bs_g("9.5") * 1000 == Decimal("9.5")


def test_rechaza_float():
    with pytest.raises(TypeError):
        q2(9.545)  # type: ignore[arg-type]
