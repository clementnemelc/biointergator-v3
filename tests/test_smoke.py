"""Smoke test: bi3 and every subpackage import, and each one is documented."""
import importlib

import pytest

SUBPACKAGES = [
    "data", "tasks", "construct", "baselines", "model", "cost", "stats", "eda", "report",
]


def test_import_bi3():
    bi3 = importlib.import_module("bi3")
    assert bi3.__name__ == "bi3"


@pytest.mark.parametrize("name", SUBPACKAGES)
def test_import_subpackage(name):
    module = importlib.import_module(f"bi3.{name}")
    assert module.__doc__, f"bi3.{name} 缺少 docstring"


def test_expected_subpackages_exist():
    import bi3
    found = set(bi3.__all__)
    assert found == set(SUBPACKAGES)
