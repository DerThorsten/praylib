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

The packages of the page (praylib, the option `packages`, their dependencies) are
solved with py-rattler, the only dependency (pip install py-rattler): this file
also runs without praylib built, as `python src/module/praylib/deploy.py ...`.
"""

import argparse
import asyncio
import contextlib
import gzip
import hashlib
import json
import shutil
import tarfile
import urllib.parse
import urllib.request
from pathlib import Path

try:
    import rattler
    import rattler.exceptions
except ImportError:
    raise SystemExit("praylib.deploy needs py-rattler: pip install py-rattler") from None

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
    "packages": [],  # more packages (conda specs), e.g. scipy, "numpy <3"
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


# in the pyjs runtime already
PROVIDED = {"python", "python_abi", "pyjs", "emscripten-abi"}


def solve(specs, channels, arch):
    """the packages (rattler records) for the conda specs (e.g. "numpy <3") and
    their dependencies, built for `arch` or noarch; `channels` in order of priority
    (strict: a package is taken from the first channel that has it)"""
    # (__unix: pure python packages ask for it)
    unix = rattler.GenericVirtualPackage(
        rattler.PackageName("__unix"), rattler.Version("0"), rattler.BuildString("0"))
    try:
        records = asyncio.run(rattler.solve(
            channels, specs, platforms=[f"emscripten-{arch}", "noarch"], virtual_packages=[unix]))
    except rattler.exceptions.SolverError as error:
        raise SystemExit(f"no packages for the browser: {error}") from None
    return sorted((r for r in records if r.name.normalized not in PROVIDED), key=lambda r: r.url)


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

    # the python and the pyjs of the runtime are part of the solve
    specs = [f"python {PYTHON_VERSION}.*", f"pyjs =={PYJS_VERSION}", *options["packages"]]
    channels, archives, urls = [FORGE, CONDA_FORGE], [], []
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
        specs.append("numpy")
        name = f"{extensions[0]} (local build)"
    else:
        specs.append("praylib")  # the newest one of emscripten-forge
        name = None
        if praylib is not None:
            # a rattler-build output dir: a channel, before the others (its praylib wins)
            if not (Path(praylib) / "noarch" / "repodata.json").is_file():
                raise SystemExit(f"{praylib}: not a rattler-build output dir, nor a cmake build dir")
            channels.insert(0, Path(praylib).resolve().as_uri())

    # the packages, pinned (solved here, not in the browser). emscripten-forge's are
    # loaded from there, praylib, local and conda-forge's are copied into the page
    for record in solve(specs, channels, arch):
        if record.name.normalized == "praylib":
            if praylib is not None and not record.url.startswith("file:"):
                raise SystemExit(f"no praylib package for {arch} in {praylib}")
            name = name or record.url.rsplit("/", 1)[-1]
        if record.url.startswith("file:"):
            urls.append(_package(out, urllib.request.url2pathname(urllib.parse.urlparse(record.url).path)))
        elif record.url.startswith(FORGE) and record.name.normalized != "praylib":
            urls.append(record.url)
        else:
            urls.append(_package(out, _cached(record.url, cache)))
        size += record.size or 0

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
                        help="a local praylib: a rattler-build output dir, "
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
                      help="more packages (conda specs), e.g. scipy 'numpy <3': from emscripten-forge, pure "
                      "python ones also from conda-forge (solved with their dependencies at build time)")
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
