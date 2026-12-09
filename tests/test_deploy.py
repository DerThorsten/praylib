"""praylib.deploy without the network: the options, the solve of the packages"""

import importlib.util
import json
from pathlib import Path

import pytest

# (by path: deploy.py needs no built praylib)
spec = importlib.util.spec_from_file_location(
    "deploy", Path(__file__).parent.parent / "src" / "module" / "praylib" / "deploy.py")
deploy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deploy)


def test_options_defaults_file_flags(tmp_path):
    assert deploy.load_options(tmp_path, {}) == deploy.OPTIONS
    (tmp_path / "deploy.json").write_text(json.dumps({"title": "game", "canvas": "resize", "css": "style.css"}))
    options = deploy.load_options(tmp_path, {"canvas": "fixed", "editor": True, "gallery": None})
    assert options["title"] == "game"  # the file
    assert options["canvas"] == "fixed" and options["editor"] is True  # the flags win
    assert options["gallery"] is False  # (a flag not given)
    assert options["css"] == tmp_path / "style.css"


def test_options_errors(tmp_path):
    with pytest.raises(SystemExit):
        deploy.load_options(tmp_path, {"canvas": "huge"})
    (tmp_path / "deploy.json").write_text('{"tittle": "x"}')
    with pytest.raises(SystemExit):
        deploy.load_options(tmp_path, {})


def channel(path, subdir, *entries):
    """a channel dir (its index only) with these packages (name, version, depends) in `subdir`"""
    packages = {
        f"{name}-{version}-0.tar.bz2": {"name": name, "version": version, "build": "0", "build_number": 0,
                                        "subdir": subdir, "depends": depends}
        for name, version, depends in entries}
    for name in ("emscripten-wasm32", "noarch"):
        (path / name).mkdir(parents=True)
        index = {"info": {"subdir": name}, "packages": packages if name == subdir else {}}
        (path / name / "repodata.json").write_text(json.dumps(index))
    return path.as_uri()


def test_solve(tmp_path):
    forge = channel(tmp_path / "forge", "emscripten-wasm32",
                    ("praylib", "0.8.1", ["numpy >=2,<3", "python", "attrs >=25"]),
                    ("numpy", "2.2.0", ["python_abi 3.14.*"]), ("numpy", "3.0.0", []),
                    ("python", "3.14.0", []), ("python_abi", "3.14", []))
    conda_forge = channel(tmp_path / "conda-forge", "noarch",
                          ("attrs", "25.3.0", ["python >=3.9", "__unix"]), ("numpy", "2.9.9", []))

    found = deploy.solve(["praylib"], [forge, conda_forge], "wasm32")
    # (numpy: the constraint, emscripten-forge first; python: in the pyjs runtime)
    assert [r.url.rsplit("/", 1)[-1] for r in found] == [
        "attrs-25.3.0-0.tar.bz2", "numpy-2.2.0-0.tar.bz2", "praylib-0.8.1-0.tar.bz2"]
    assert str(deploy.solve(["numpy"], [forge, conda_forge], "wasm32")[0].version) == "3.0.0"
    for missing in ("scipy", "numpy <2"):
        with pytest.raises(SystemExit):
            deploy.solve([missing], [forge, conda_forge], "wasm32")
