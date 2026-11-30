"""Build a static web page (e.g. for GitHub Pages) running a praylib program.

    python -m praylib.deploy my_game --out site     # starts my_game/main.py
    python -m http.server -d site 8000              # open http://localhost:8000

The whole code directory is shipped (assets too) and is the working directory in
the browser. Every top-level .py file is an entry, chosen with ?main=<file>.py.
A folder resources/<prefix>/ is downloaded, right before an entry starts, only by
the entries named <prefix>.py or <prefix>_*.py: models_loading.py gets
resources/models/ (shared) and resources/models_loading/ (its own); a gallery of
many programs stays light.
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
# the architecture of the page (--arch): pyjs' runtime and the channel's subdir
ARCH = "wasm32"
CHANNEL = f"https://repo.prefix.dev/emscripten-forge/6x/emscripten-{ARCH}"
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


# in the pyjs runtime already
PROVIDED = {"python", "python_abi", "pyjs", "emscripten-abi"}


def _newest(packages, name):
    """file name of the newest build of `name` (python packages: for PYTHON_VERSION)"""
    python_build = f"py{PYTHON_VERSION.replace('.', '')}"
    builds = {f: i for f, i in packages.items() if i["name"] == name}
    if any(i["build"].startswith("py") or "py3" in i["build"] for i in builds.values()):
        builds = {f: i for f, i in builds.items() if python_build in i["build"]}
    if not builds:
        return None
    return max(builds, key=lambda f: _version_key(builds[f]))


def praylib_package(path, packages, cache):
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
    filename = _newest(packages, "praylib")
    if filename is None:
        raise SystemExit(f"no praylib for python {PYTHON_VERSION} in {CHANNEL}: "
                         "pass a local build with --praylib")
    return _cached(f"{CHANNEL}/{filename}", cache)


def _depends(package):
    """the run dependencies (names) of a local .tar.bz2 conda package"""
    with tarfile.open(package, "r:bz2") as tar:
        index = json.load(tar.extractfile("info/index.json"))
    return [spec.split()[0] for spec in index.get("depends", [])]


def dependencies(names, packages):
    """the channel urls of `names` and their dependencies (the newest builds; no
    solver: fine for the few, well pinned dependencies of praylib)"""
    urls, todo, seen = [], list(names), set(PROVIDED)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        filename = _newest(packages, name)
        if filename is None:
            raise SystemExit(f"no {name} in {CHANNEL}")
        urls.append(f"{CHANNEL}/{filename}")
        todo.extend(spec.split()[0] for spec in packages[filename].get("depends", []))
    return sorted(urls)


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


def _hashed(out, name, path):
    """out/<name>.tar.gz renamed to its content hash, its config entry"""
    data = (out / f"{name}.tar.gz").read_bytes()
    url = f"{name}-{content_hash(data)}.tar.gz"
    (out / f"{name}.tar.gz").rename(out / url)
    return {"url": url, "path": path, "size": len(data)}


def copy_pyjs(out, cache):
    """pyjs' dist/ and the assets of ARCH into the page, returns the entry module's url"""
    other = "wasm64" if ARCH == "wasm32" else "wasm32"
    target = out / f"pyjs-{PYJS_VERSION}"
    with tarfile.open(_cached(PYJS_TARBALL, cache), "r:gz") as tar:
        for member in tar.getmembers():
            name = member.name.removeprefix("package/")
            if member.isfile() and name.startswith(("dist/", f"assets/{ARCH}/")) and other not in name:
                (target / name).parent.mkdir(parents=True, exist_ok=True)
                (target / name).write_bytes(tar.extractfile(member).read())
    # (index.js: the wasm32 runtime, wasm64.js: the wasm64 one)
    return f"./pyjs-{PYJS_VERSION}/dist/{'index' if ARCH == 'wasm32' else ARCH}.js"


def copy_page(out, title):
    """index.html, main.js, editor.js (the scripts' urls with their content hashes:
    no stale browser cache)"""
    editor = (PAGE / "editor.js").read_text()
    main = (PAGE / "main.js").read_text()
    main = main.replace('"./editor.js"', f'"./editor.js?v={content_hash(editor.encode())}"')
    index = (PAGE / "index.html").read_text()
    index = index.replace("__TITLE__", title).replace('"./main.js"', f'"./main.js?v={content_hash(main.encode())}"')
    (out / "editor.js").write_text(editor)
    (out / "main.js").write_text(main)
    (out / "index.html").write_text(index)


def build(code, out, main=None, praylib=None, packages=(), title="praylib", cache=None, arch="wasm32"):
    """write the page for the code directory `code` into `out` (recreated)"""
    global ARCH, CHANNEL
    ARCH, CHANNEL = arch, f"https://repo.prefix.dev/emscripten-forge/6x/emscripten-{arch}"
    code, out = Path(code).resolve(), Path(out).resolve()
    cache = Path(cache) if cache else Path.home() / ".cache" / "praylib-deploy"
    entries = sorted(p.name for p in code.glob("*.py"))
    if not entries:
        raise SystemExit(f"no .py file in {code}")
    main = main or ("main.py" if "main.py" in entries else entries[0])
    if main not in entries:
        raise SystemExit(f"{main} is not a top-level .py file of {code}")
    if out.exists():
        # (editor.js: a page whose build failed before config.json)
        if any(out.iterdir()) and not (out / "config.json").exists() and not (out / "editor.js").exists():
            raise SystemExit(f"{out} is not empty and not a page written by praylib.deploy")
        shutil.rmtree(out)
    out.mkdir(parents=True)

    copy_page(out, title)
    pyjs_url = copy_pyjs(out, cache)

    channel = json.loads(_download(f"{CHANNEL}/repodata.json"))["packages"]
    archives = []
    extensions = sorted(Path(praylib).glob("_praylib*.so")) if praylib and Path(praylib).is_dir() else []
    if extensions:
        # a cmake build dir (pixi run wasm): the python sources next to this file +
        # the wasm extension, as an archive into site-packages
        def sources(info):
            return None if info.name.startswith("./_praylib") else _normalized(info)

        with _tar_gz(out / "praylib.tar.gz") as tar:
            tar.add(Path(__file__).parent, arcname=".", filter=sources)
            tar.add(extensions[0], arcname=f"./_praylib.cpython-314-{ARCH}-emscripten.so", filter=_normalized)
        archives.append(_hashed(out, "praylib", f"/lib/python{PYTHON_VERSION}/site-packages/praylib"))
        urls = dependencies(["numpy", *packages], channel)
        name = f"{extensions[0]} (local build)"
    else:
        # praylib: in a dir named by its hash (pyjs caches packages by url); its
        # dependencies (numpy, ...) and `packages` pinned to channel urls
        package = praylib_package(praylib, channel, cache)
        data = package.read_bytes()
        url = f"packages/{content_hash(data)}/{package.name}"
        (out / url).parent.mkdir(parents=True)
        (out / url).write_bytes(data)
        urls = [url, *dependencies([*_depends(package), *packages], channel)]
        name = package.name

    # resources/<prefix>/ folders: an archive each, downloaded (before the start) only
    # by the entries whose name starts with <prefix> (at a "_"): models_loading.py gets
    # resources/models/ and resources/models_loading/. A gallery of many programs:
    # each downloads its own assets only.
    prefixes = {"_".join(e[:-3].split("_")[:i]) for e in entries for i in range(1, e.count("_") + 2)}
    resources = code / "resources"
    own = sorted(d for d in resources.iterdir() if d.is_dir() and d.name in prefixes) if resources.is_dir() else []

    def without_own(info):
        if any(info.name == f"./resources/{d.name}" for d in own):
            return None
        return _normalized(info)

    def pack(name, source, arcname, path, filter):
        with _tar_gz(out / f"{name}.tar.gz") as tar:
            tar.add(source, arcname=arcname, filter=filter)
        return _hashed(out, name, path)

    config = {
        "pyjs": pyjs_url,
        "urls": urls,
        "packages": [],  # (all pinned: no solver in the browser)
        "archives": [*archives, pack("app", code, ".", "/app", without_own)],
        "prefix_archives": {
            d.name: pack(f"resources-{d.name}", d, ".", f"/app/resources/{d.name}", _normalized) for d in own
        },
        "main": main,
        "entries": entries,
    }
    (out / "config.json").write_text(json.dumps(config, indent=2))
    print(f"page for {code.name} ({', '.join(entries)}) with {name} written to {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("code", type=Path, help="the code directory (shipped as a whole)")
    parser.add_argument("--out", type=Path, required=True, help="the page directory (recreated)")
    parser.add_argument("--main", help="the entry started by default (default: main.py, else the first .py)")
    parser.add_argument("--praylib", type=Path,
                        help="a local praylib: a package (.tar.bz2 / .conda), a rattler-build output dir, "
                        "or the cmake build dir of pixi run wasm (build/wasm32); "
                        "default: the newest from emscripten-forge")
    parser.add_argument("--packages", nargs="*", default=[],
                        help="more emscripten-forge packages, e.g. scipy (pinned with their dependencies at build time)")
    parser.add_argument("--title", default="praylib", help="the page title")
    parser.add_argument("--cache", type=Path, help="download cache (default: ~/.cache/praylib-deploy)")
    parser.add_argument("--arch", choices=["wasm32", "wasm64"], default="wasm32",
                        help="the WebAssembly architecture (wasm64: memory64, newer browsers)")
    args = parser.parse_args()
    build(args.code, args.out, args.main, args.praylib, args.packages, args.title, args.cache, args.arch)


if __name__ == "__main__":
    main()
