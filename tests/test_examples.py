"""The examples compile. (They run in the browser in CI: pixi run -e web-test web-test.)"""

import pathlib

import pytest

EXAMPLES = sorted((pathlib.Path(__file__).parent.parent / "examples").glob("*.py"))


@pytest.mark.parametrize("path", EXAMPLES, ids=[p.stem for p in EXAMPLES])
def test_compiles(path):
    compile(path.read_text(encoding="utf-8"), str(path), "exec")  # (Windows: not cp1252)
