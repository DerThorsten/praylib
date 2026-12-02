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

The page is the canvas, a loading bar and a fullscreen button. What else it has
and how the canvas is sized are options (OPTIONS): flags, or the keys of a
deploy.json in the code directory (flags win).

Only the standard library is used: this file also runs without praylib built,
as `python src/module/praylib/deploy.py ...`.
"""

import argparse
import contextlib
import gzip
import hashlib
import io
import json
import re
import shutil
import tarfile
import urllib.request
import zipfile
from pathlib import Path

# pyjs and the python its packages must be built for: update together
PYJS_VERSION = "6.2.0"
PYTHON_VERSION = "3.14"
PYJS_TARBALL = f"https://registry.npmjs.org/@derthorsten/pyjs/-/pyjs-{PYJS_VERSION}.tgz"
# the architecture of the page (--arch): pyjs' runtime and the channel's subdir
ARCH = "wasm32"
FORGE = "https://repo.prefix.dev/emscripten-forge/6x"
CONDA_FORGE = "https://conda.anaconda.org/conda-forge"
PAGE = Path(__file__).resolve().parent / "web"

# the page options and their defaults: a flag each (--canvas fit, --editor,
# --no-fullscreen) and a key of <code>/deploy.json
OPTIONS = {
    "title": "praylib",  # the page title
    "main": None,  # the entry started by default (main.py, else the first .py)
    "packages": [],  # more packages, e.g. scipy (pinned with their dependencies)
    "gallery": False,  # a tree of the entries, previous / restart / next buttons
    "editor": False,  # a code editor (the files of the code directory), run the edits
    "canvas": "fit",  # fit: scaled to the page, its aspect kept; fixed: its own size
    #                   (shrunk if needed); resize: its resolution follows the page
    "fullscreen": True,  # a fullscreen button
    "loading": True,  # the loading bar (off: one of your own, see js)
    "css": None,  # a css file, loaded after the page's own
    "js": None,  # a js module, loaded before the program starts
    "splash": None,  # an image above the loading bar
}
CANVAS = ("fit", "fixed", "resize")


def load_options(code, given):
    """OPTIONS, overwritten by <code>/deploy.json, overwritten by `given` (the flags;
    None: not given). Files named in deploy.json are relative to the code directory."""
    options = dict(OPTIONS)
    path = Path(code) / "deploy.json"
    if path.exists():
        file = json.loads(path.read_text())
        if set(file) - set(OPTIONS):
            raise SystemExit(f"{path}: unknown options {sorted(set(file) - set(OPTIONS))}")
        for key in ("css", "js", "splash"):
            if file.get(key):
                file[key] = Path(code) / file[key]
        options.update(file)
    if set(given) - set(OPTIONS):
        raise SystemExit(f"unknown options {sorted(set(given) - set(OPTIONS))}")
    options.update({key: value for key, value in given.items() if value is not None})
    if options["canvas"] not in CANVAS:
        raise SystemExit(f"canvas must be one of {', '.join(CANVAS)}, not {options['canvas']!r}")
    return options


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


def newest(builds, noarch=False):
    """the newest of the builds (index entries) of a package, None without one;
    compiled python packages: only those for PYTHON_VERSION"""
    python_build = f"py{PYTHON_VERSION.replace('.', '')}"
    if not noarch and any(i["build"].startswith("py") or "py3" in i["build"] for i in builds):
        builds = [i for i in builds if python_build in i["build"]]
    return max(builds, key=_version_key, default=None)


class Channel:
    """Where packages come from: emscripten-forge (built for `arch`, then its noarch
    ones), then conda-forge's noarch ones (pure python). .conda and .tar.bz2 alike.
    An index is downloaded when a package is first looked up in it."""

    def __init__(self, arch):
        self.sources = [
            f"{FORGE}/emscripten-{arch}/repodata.json",
            f"{FORGE}/noarch/repodata.json",
            f"{CONDA_FORGE}/noarch/current_repodata.json",
        ]
        self.indexes = {}  # source: {file name: its entry, with its url}

    def index(self, source):
        if source not in self.indexes:
            data, base = json.loads(_download(source)), source.rsplit("/", 1)[0]
            self.indexes[source] = {
                name: {**info, "url": f"{base}/{name}"}
                for part in ("packages", "packages.conda")
                for name, info in data.get(part, {}).items()
            }
        return self.indexes[source]

    def find(self, name):
        """the newest build of `name` in the first source that has one, else None"""
        for source in self.sources:
            builds = [i for i in self.index(source).values() if i["name"] == name]
            found = newest(builds, noarch="/noarch/" in source)
            if found is not None:
                return found
        return None


def _depends(package):
    """the run dependencies (names) of a local conda package"""
    try:
        if package.name.endswith(".conda"):  # a zip of .tar.zst files
            with zipfile.ZipFile(package) as archive:
                info = next(n for n in archive.namelist() if n.startswith("info-"))
                tar = tarfile.open(fileobj=io.BytesIO(archive.read(info)), mode="r:zst")
        else:
            tar = tarfile.open(package, "r:bz2")
    except tarfile.CompressionError:
        raise SystemExit(f"{package}: reading a .conda file needs python >= 3.14 (zstd); "
                         "use that, or a .tar.bz2 package") from None
    with tar:
        index = json.load(tar.extractfile("info/index.json"))
    return [spec.split()[0] for spec in index.get("depends", [])]


def dependencies(names, channel):
    """the index entries of `names` and their dependencies (the newest builds; no
    solver: fine for the few, well pinned dependencies of praylib)"""
    found, todo, seen = [], list(names), set(PROVIDED)
    while todo:
        name = todo.pop()
        if name in seen or name.startswith("__"):  # (__unix, ...: virtual packages)
            continue
        seen.add(name)
        info = channel.find(name)
        if info is None:
            raise SystemExit(f"no package {name} for the browser (emscripten-forge, conda-forge noarch)")
        found.append(info)
        todo.extend(spec.split()[0] for spec in info.get("depends", []))
    return sorted(found, key=lambda info: info["url"])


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


def _copied(out, path, name=None):
    """a file copied into the page, under a name with its content hash: its url"""
    data = Path(path).read_bytes()
    name = name or Path(path).name
    stem, dot, suffix = name.partition(".")
    url = f"{stem}-{content_hash(data)}{dot}{suffix}"
    (out / url).write_bytes(data)
    return url


def _package(out, path):
    """a package file copied into the page, in a dir named by its hash (pyjs caches
    packages by url, and needs the file name): its url"""
    data = Path(path).read_bytes()
    url = f"packages/{content_hash(data)}/{Path(path).name}"
    (out / url).parent.mkdir(parents=True, exist_ok=True)
    (out / url).write_bytes(data)
    return url


def copy_pyjs(out, cache):
    """pyjs' dist/ and the assets of ARCH into the page, returns the entry module's
    url and the bytes copied"""
    other = "wasm64" if ARCH == "wasm32" else "wasm32"
    target = out / f"pyjs-{PYJS_VERSION}"
    size = 0
    with tarfile.open(_cached(PYJS_TARBALL, cache), "r:gz") as tar:
        for member in tar.getmembers():
            name = member.name.removeprefix("package/")
            if member.isfile() and name.startswith(("dist/", f"assets/{ARCH}/")) and other not in name:
                (target / name).parent.mkdir(parents=True, exist_ok=True)
                (target / name).write_bytes(tar.extractfile(member).read())
                size += member.size
    # (index.js: the wasm32 runtime, wasm64.js: the wasm64 one)
    return f"./pyjs-{PYJS_VERSION}/dist/{'index' if ARCH == 'wasm32' else ARCH}.js", size


def copy_page(out, options):
    """index.html, main.js, editor.js (with the editor), the css / js / splash of the
    options (all urls with content hashes: no stale browser cache): the splash's url"""
    main = (PAGE / "main.js").read_text()
    if options["editor"]:
        editor = (PAGE / "editor.js").read_text()
        main = main.replace('"./editor.js"', f'"./editor.js?v={content_hash(editor.encode())}"')
        (out / "editor.js").write_text(editor)
    index = (PAGE / "index.html").read_text()
    css = f'<link rel="stylesheet" href="./{_copied(out, options["css"], "custom.css")}">' if options["css"] else ""
    js = f'<script type="module" src="./{_copied(out, options["js"], "custom.js")}"></script>' if options["js"] else ""
    index = index.replace("<!-- custom css -->", css).replace("<!-- custom js -->", js)
    index = index.replace("__TITLE__", options["title"])
    index = index.replace('"./main.js"', f'"./main.js?v={content_hash(main.encode())}"')
    (out / "main.js").write_text(main)
    (out / "index.html").write_text(index)
    return _copied(out, options["splash"]) if options["splash"] else None


def build(code, out, praylib=None, cache=None, arch="wasm32", **given):
    """write the page for the code directory `code` into `out` (recreated);
    `given`: the options (OPTIONS) that differ from deploy.json / the defaults"""
    global ARCH
    ARCH = arch
    code, out = Path(code).resolve(), Path(out).resolve()
    options = load_options(code, given)
    cache = Path(cache) if cache else Path.home() / ".cache" / "praylib-deploy"
    entries = sorted(p.name for p in code.glob("*.py"))
    if not entries:
        raise SystemExit(f"no .py file in {code}")
    main = options["main"] or ("main.py" if "main.py" in entries else entries[0])
    if main not in entries:
        raise SystemExit(f"{main} is not a top-level .py file of {code}")
    if out.exists():
        # (main.js: a page whose build failed before config.json)
        if any(out.iterdir()) and not (out / "config.json").exists() and not (out / "main.js").exists():
            raise SystemExit(f"{out} is not empty and not a page written by praylib.deploy")
        shutil.rmtree(out)
    out.mkdir(parents=True)

    splash = copy_page(out, options)
    pyjs_url, size = copy_pyjs(out, cache)

    channel = Channel(arch)
    archives, urls, needed = [], [], list(options["packages"])
    extensions = sorted(Path(praylib).glob("_praylib*.so")) if praylib and Path(praylib).is_dir() else []
    if extensions:
        # a cmake build dir (pixi run wasm): the python sources next to this file +
        # the wasm extension, as an archive into site-packages (not this tool)
        def sources(info):
            return None if info.name.startswith(("./_praylib", "./deploy.py", "./web")) else _normalized(info)

        with _tar_gz(out / "praylib.tar.gz") as tar:
            tar.add(Path(__file__).parent, arcname=".", filter=sources)
            tar.add(extensions[0], arcname=f"./_praylib.cpython-314-{ARCH}-emscripten.so", filter=_normalized)
        archives.append(_hashed(out, "praylib", f"/lib/python{PYTHON_VERSION}/site-packages/praylib"))
        needed.append("numpy")
        name = f"{extensions[0]} (local build)"
    elif praylib is not None:
        # a package file, or the newest one of a rattler-build output dir
        package = Path(praylib)
        if not package.is_file():
            builds = [*package.rglob("praylib-*.tar.bz2"), *package.rglob("praylib-*.conda")]
            if not builds:
                raise SystemExit(f"no praylib package in {package}")
            package = max(builds, key=lambda p: p.stat().st_mtime)
        urls.append(_package(out, package))
        size += package.stat().st_size
        needed += _depends(package)
        name = package.name
    else:
        needed.append("praylib")  # the newest one of emscripten-forge
        name = None

    # the packages, pinned (no solver in the browser). emscripten-forge's are loaded
    # from there, praylib and conda-forge's are copied into the page
    for info in dependencies(needed, channel):
        name = name or (info["name"] == "praylib" and info["url"].rsplit("/", 1)[-1])
        if info["url"].startswith(FORGE) and info["name"] != "praylib":
            urls.append(info["url"])
        else:
            urls.append(_package(out, _cached(info["url"], cache)))
        size += info.get("size", 0)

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

    archives.append(pack("app", code, ".", "/app", without_own))
    config = {
        "pyjs": pyjs_url,
        "urls": urls,
        "packages": [],  # (all pinned: no solver in the browser)
        "archives": archives,
        "prefix_archives": {
            d.name: pack(f"resources-{d.name}", d, ".", f"/app/resources/{d.name}", _normalized) for d in own
        },
        "main": main,
        "entries": entries,
        # what the page looks like (main.js)
        "page": {
            **{key: options[key] for key in ("title", "gallery", "editor", "canvas", "fullscreen", "loading")},
            "splash": splash,
            # about what a first visit downloads (bytes): for the loading bar
            "size": size + sum(a["size"] for a in archives),
        },
    }
    (out / "config.json").write_text(json.dumps(config, indent=2))
    print(f"page for {code.name} ({', '.join(entries)}) with {name} written to {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("code", type=Path, help="the code directory (shipped as a whole)")
    parser.add_argument("--out", type=Path, required=True, help="the page directory (recreated)")
    parser.add_argument("--praylib", type=Path,
                        help="a local praylib: a package (.tar.bz2 / .conda), a rattler-build output dir, "
                        "or the cmake build dir of pixi run wasm (build/wasm32); "
                        "default: the newest from emscripten-forge")
    parser.add_argument("--cache", type=Path, help="download cache (default: ~/.cache/praylib-deploy)")
    parser.add_argument("--arch", choices=["wasm32", "wasm64"], default="wasm32",
                        help="the WebAssembly architecture (wasm64: memory64, newer browsers)")
    # the page options: also keys of <code>/deploy.json (the flags win)
    page = parser.add_argument_group("page options (also the keys of a deploy.json in the code directory)")
    page.add_argument("--title", help="the page title")
    page.add_argument("--main", help="the entry started by default (default: main.py, else the first .py)")
    page.add_argument("--packages", nargs="*",
                      help="more packages, e.g. scipy: from emscripten-forge, pure python ones also from "
                      "conda-forge (pinned with their dependencies at build time)")
    flag = argparse.BooleanOptionalAction
    page.add_argument("--gallery", action=flag, help="a tree of the entries, previous / restart / next buttons")
    page.add_argument("--editor", action=flag, help="a code editor for the files of the code directory")
    page.add_argument("--canvas", choices=CANVAS,
                      help="fit (default): scaled to the page, its aspect kept; fixed: its own size, "
                      "shrunk if needed; resize: its resolution follows the page")
    page.add_argument("--fullscreen", action=flag, help="a fullscreen button (default: on)")
    page.add_argument("--loading", action=flag, help="the loading bar (default: on)")
    page.add_argument("--css", type=Path, help="a css file, loaded after the page's own")
    page.add_argument("--js", type=Path, help="a js module, loaded before the program starts")
    page.add_argument("--splash", type=Path, help="an image above the loading bar")
    args = vars(parser.parse_args())
    build(args.pop("code"), args.pop("out"), args.pop("praylib"), args.pop("cache"), args.pop("arch"), **args)


if __name__ == "__main__":
    main()
