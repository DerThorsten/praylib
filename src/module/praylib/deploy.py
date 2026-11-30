"""Build a static web page (e.g. for GitHub Pages) running a praylib program.

    python -m praylib.deploy my_game --out site     # starts my_game/main.py
    python -m http.server -d site 8000              # open http://localhost:8000

The whole code directory is shipped (assets too) and is the working directory in
the browser. Every top-level .py file is an entry, chosen with ?main=<file>.py.
The page needs no server-side setup: pyjs comes from npm (copied into the page),
praylib from emscripten-forge (or a local build with --praylib).

Only the standard library is used: this file also runs without praylib built,
as `python src/module/praylib/deploy.py ...`.
"""

import argparse
import contextlib
import gzip
import hashlib
import json
import re
import shutil
import tarfile
import urllib.request
from pathlib import Path

# pyjs and the python its packages must be built for: update together
PYJS_VERSION = "6.2.0"
PYTHON_VERSION = "3.14"
PYJS_TARBALL = f"https://registry.npmjs.org/@derthorsten/pyjs/-/pyjs-{PYJS_VERSION}.tgz"
CHANNEL = "https://repo.prefix.dev/emscripten-forge/6x/emscripten-wasm32"
PAGE = Path(__file__).resolve().parent / "web"


def _download(url):
    # the channel's storage refuses urllib's default user agent
    request = urllib.request.Request(url, headers={"User-Agent": "praylib-deploy"})
    with urllib.request.urlopen(request) as response:
        return response.read()


def _cached(url, cache):
    path = cache / url.rsplit("/", 1)[-1]
    if not path.exists():
        print(f"downloading {url}")
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(_download(url))
    return path


def content_hash(data):
    return hashlib.sha256(data).hexdigest()[:16]


def _version_key(info):
    version = tuple(int(x) if x.isdigit() else 0 for x in re.split(r"[.\-_]", info["version"]))
    return version, info.get("build_number", 0)


def praylib_package(path, cache):
    """the praylib conda package: `path` (a .tar.bz2 / .conda, or a rattler-build
    output dir: its newest praylib), else the newest one on emscripten-forge"""
    if path is not None:
        path = Path(path)
        if path.is_file():
            return path
        builds = [*path.rglob("praylib-*.tar.bz2"), *path.rglob("praylib-*.conda")]
        if not builds:
            raise SystemExit(f"no praylib package in {path}")
        return max(builds, key=lambda p: p.stat().st_mtime)
    packages = json.loads(_download(f"{CHANNEL}/repodata.json"))["packages"]
    python_build = f"py{PYTHON_VERSION.replace('.', '')}"
    builds = {f: i for f, i in packages.items()
              if i["name"] == "praylib" and python_build in i["build"]}
    if not builds:
        raise SystemExit(f"no praylib for python {PYTHON_VERSION} in {CHANNEL}: "
                         "pass a local build with --praylib")
    return _cached(f"{CHANNEL}/{max(builds, key=lambda f: _version_key(builds[f]))}", cache)


@contextlib.contextmanager
def _tar_gz(path):
    """a .tar.gz whose bytes depend on the content only: an unchanged archive keeps
    its hash, and the browsers their cached copy"""
    with gzip.GzipFile(path, "wb", mtime=0) as gz, tarfile.open(fileobj=gz, mode="w") as tar:
        yield tar


def _normalized(info):
    name = info.name.rsplit("/", 1)[-1]
    if name == "__pycache__" or name.endswith(".pyc") or (name.startswith(".") and name != "."):
        return None
    info.mtime, info.uid, info.gid, info.uname, info.gname = 0, 0, 0, "", ""
    return info


def copy_pyjs(out, cache):
    """pyjs' dist/ and wasm32 assets into the page, returns the entry module's url"""
    target = out / f"pyjs-{PYJS_VERSION}"
    with tarfile.open(_cached(PYJS_TARBALL, cache), "r:gz") as tar:
        for member in tar.getmembers():
            name = member.name.removeprefix("package/")
            if member.isfile() and name.startswith(("dist/", "assets/")) and "wasm64" not in name:
                (target / name).parent.mkdir(parents=True, exist_ok=True)
                (target / name).write_bytes(tar.extractfile(member).read())
    return f"./pyjs-{PYJS_VERSION}/dist/index.js"


def copy_page(out, title):
    """index.html + main.js (its url with its content hash: no stale browser cache)"""
    main = (PAGE / "main.js").read_bytes()
    index = (PAGE / "index.html").read_text()
    index = index.replace("__TITLE__", title).replace('"./main.js"', f'"./main.js?v={content_hash(main)}"')
    (out / "main.js").write_bytes(main)
    (out / "index.html").write_text(index)


def build(code, out, main=None, praylib=None, packages=(), title="praylib", cache=None):
    """write the page for the code directory `code` into `out` (recreated)"""
    code, out = Path(code).resolve(), Path(out).resolve()
    cache = Path(cache) if cache else Path.home() / ".cache" / "praylib-deploy"
    entries = sorted(p.name for p in code.glob("*.py"))
    if not entries:
        raise SystemExit(f"no .py file in {code}")
    main = main or ("main.py" if "main.py" in entries else entries[0])
    if main not in entries:
        raise SystemExit(f"{main} is not a top-level .py file of {code}")
    if out.exists():
        if any(out.iterdir()) and not (out / "config.json").exists():
            raise SystemExit(f"{out} is not empty and not a page written by praylib.deploy")
        shutil.rmtree(out)
    out.mkdir(parents=True)

    copy_page(out, title)
    pyjs_url = copy_pyjs(out, cache)

    # praylib: in a dir named by its hash (pyjs caches packages by url)
    package = praylib_package(praylib, cache)
    data = package.read_bytes()
    url = f"packages/{content_hash(data)}/{package.name}"
    (out / url).parent.mkdir(parents=True)
    (out / url).write_bytes(data)

    with _tar_gz(out / "app.tar.gz") as tar:
        tar.add(code, arcname=".", filter=_normalized)
    data = (out / "app.tar.gz").read_bytes()
    archive = f"app-{content_hash(data)}.tar.gz"
    (out / "app.tar.gz").rename(out / archive)

    config = {
        "pyjs": pyjs_url,
        "urls": [url],
        "packages": list(packages),
        "archives": [{"url": archive, "path": "/app", "size": len(data)}],
        "main": main,
        "entries": entries,
    }
    (out / "config.json").write_text(json.dumps(config, indent=2))
    print(f"page for {code.name} ({', '.join(entries)}) with {package.name} written to {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("code", type=Path, help="the code directory (shipped as a whole)")
    parser.add_argument("--out", type=Path, required=True, help="the page directory (recreated)")
    parser.add_argument("--main", help="the entry started by default (default: main.py, else the first .py)")
    parser.add_argument("--praylib", type=Path,
                        help="a local praylib package (.tar.bz2 / .conda, or a rattler-build output dir); "
                        "default: the newest from emscripten-forge")
    parser.add_argument("--packages", nargs="*", default=[],
                        help="more conda packages, e.g. numpy (solved in the browser at every start)")
    parser.add_argument("--title", default="praylib", help="the page title")
    parser.add_argument("--cache", type=Path, help="download cache (default: ~/.cache/praylib-deploy)")
    args = parser.parse_args()
    build(args.code, args.out, args.main, args.praylib, args.packages, args.title, args.cache)


if __name__ == "__main__":
    main()
