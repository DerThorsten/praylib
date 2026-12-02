"""praylib.deploy without the network: the options, the choice of packages"""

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


def entry(name, version, build, depends=(), number=0):
    return {"name": name, "version": version, "build": build, "build_number": number, "depends": list(depends)}


def test_newest():
    builds = [entry("numpy", "2.3.0", "py313h1_0"), entry("numpy", "2.2.0", "py314h1_0"),
              entry("numpy", "2.2.0", "py314h1_1", number=1)]
    assert deploy.newest(builds)["build"] == "py314h1_1"  # for this python only
    noarch = [entry("attrs", "25.1.0", "pyh71513ae_0"), entry("attrs", "25.3.0", "pyhd8ed1ab_0")]
    assert deploy.newest(noarch, noarch=True)["version"] == "25.3.0"
    assert deploy.newest([]) is None


def test_dependencies():
    channel = deploy.Channel("wasm32")
    arch, forge_noarch, conda_forge = channel.sources

    def index(source, *entries):
        suffix = ".tar.bz2" if source is arch else ".conda"
        channel.indexes[source] = {
            f"{e['name']}-{e['version']}-{e['build']}{suffix}": {**e, "url": f"{source}/{e['name']}{suffix}"}
            for e in entries}

    index(arch, entry("praylib", "0.8.1", "py314h1_0", ["numpy", "python", "attrs >=25"]),
          entry("numpy", "2.2.0", "py314h1_0", ["python_abi 3.14.*"]))
    index(forge_noarch)
    index(conda_forge, entry("attrs", "25.3.0", "pyhd8ed1ab_0", ["python >=3.9", "__unix"]),
          entry("numpy", "9.9.9", "pyhd8ed1ab_0"))

    found = deploy.dependencies(["praylib"], channel)
    # (numpy: emscripten-forge first; python: in the pyjs runtime)
    assert {i["url"] for i in found} == {f"{arch}/praylib.tar.bz2", f"{arch}/numpy.tar.bz2", f"{conda_forge}/attrs.conda"}
    with pytest.raises(SystemExit):
        deploy.dependencies(["scipy"], channel)
