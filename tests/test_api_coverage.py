"""Every function of raylib / raymath / rlgl / raygui is bound (generated or by
hand, src/manual) or skipped with a reason: praylib/_api.py, written by
scripts/generate_bindings.py, which fails on a function with no decision."""

import pytest

import praylib
from praylib._api import API

MODULES = {"raylib": praylib.raylib, "raymath": praylib.raymath, "rlgl": praylib.rlgl, "raygui": praylib.gui,
           "rcamera": praylib.raylib}


@pytest.mark.parametrize("module", MODULES)
def test_all_bound_functions_exist(module):
    missing = [name for name in API[module]["functions"] if not hasattr(MODULES[module], name)]
    assert not missing


def test_skipped_have_a_reason():
    for entry in API.values():
        assert all(entry["skipped"].values())
