# Deploying your game to the web

`praylib.deploy` turns a folder with your praylib code into a static web page: no
server-side code, so any static host works (GitHub Pages, Netlify, an S3 bucket,
`python -m http.server`). Your Python runs in the browser on
[pyjs](https://github.com/emscripten-forge/pyjs), drawing with WebGL2.

The <a href="../">praylib examples</a> are such a page (these docs are part of it).

## 1. Write the game for the browser

The only rule: no loop of your own. Use `pr.set_main_loop_callback(frame)` (see
{doc}`getting_started`); the browser then calls `frame(dt)` once per animation
frame. Everything else works as natively:

- `set_target_fps` and `window_should_close` are handled (the browser paces the
  frames, and a page is never closed by the program);
- audio works as in C, browsers start it after the first click or key press;
- shaders must be GLSL ES 3.00 (`#version 300 es`), see below;
- textures are at most 4096 pixels per side;
- files are read relative to the code folder (it is the working directory).

## 2. Lay out the folder

```
my_game/
├── main.py              # started by default
├── level_editor.py      # another entry: ?main=level_editor.py
├── player.py            # a module, imported by main.py
└── resources/
    ├── sprites.png
    ├── main/            # only downloaded when main.py starts
    │   └── music.mp3
    └── level_editor/    # only downloaded when level_editor.py starts
        └── tiles.png
```

- The whole folder is shipped, so imports and data files work as on disk.
- Every top-level `.py` file is an entry: the page shows a gallery when there is
  more than one, and `?main=<file>.py` in the URL picks one.
- `resources/<prefix>/` is a separate download, made right before an entry whose
  name is `<prefix>.py` or starts with `<prefix>_` starts. A page with many
  programs stays light: each downloads only what it needs.

## 3. Build the page

```bash
python -m praylib.deploy my_game --out site --praylib build/wasm32
python -m http.server -d site 8000      # open http://localhost:8000
```

(`python -m praylib.deploy` with praylib importable.) `deploy.py` uses only the
standard library, so it also runs on its own:
`python /path/to/praylib/src/module/praylib/deploy.py my_game --out site ...`.

| option | |
| --- | --- |
| `--out DIR` | the page directory (recreated) |
| `--main FILE.py` | the entry started by default (default: `main.py`, else the first) |
| `--praylib PATH` | a local praylib build: `build/wasm32` (`pixi run wasm`), a conda package or a rattler-build output directory |
| `--packages NAME ...` | more [emscripten-forge](https://emscripten-forge.org) packages, e.g. `scipy` (pinned with their dependencies when the page is built) |
| `--title TEXT` | the page title |
| `--cache DIR` | where downloads are cached (default `~/.cache/praylib-deploy`) |

:::{note}
praylib is not on emscripten-forge yet, so `--praylib` is needed: build it once
in a praylib checkout with `pixi run wasm` (see {doc}`installation`) and pass
`build/wasm32`.
:::

numpy is always included (praylib needs it). Pure Python packages of your own
go into the folder.

## The page

- **Gallery**: with several entries, a tree of them; ◀ ↻ ▶ in the header (or
  Alt+P / Alt+R / Alt+N) switch and restart without reloading the page.
- **Code**: an editor (Monaco) with the running entry. **Run** (Ctrl/Cmd+Enter)
  restarts it with your changes. Edits are kept in the browser until **Revert**.
- **Errors**: a Python error stops the frame loop and is shown below the code.
- Phones: the canvas fits the screen, the gallery opens with **Examples**.

## Shaders

The browser has WebGL2 (OpenGL ES 3.0): shaders need `#version 300 es` and
`precision` statements, and GLSL ES does not convert ints to floats. Keep a
`glsl330` version for the desktop and a `glsl300es` one for the browser:

```python
GLSL_VERSION = "300es" if pr.is_web() else "330"
shader = pr.load_shader(None, f"resources/shaders/glsl{GLSL_VERSION}/fx.fs")
```

`scripts/glsl_to_300es.py` in the praylib repository converts most `glsl330`
shaders.

## Publishing on GitHub Pages

The page is a plain directory: upload it as the Pages artifact. In your game's
repository, `.github/workflows/pages.yml`:

```yaml
name: pages
on:
  push:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      # praylib: deploy.py and the WebAssembly build
      - uses: actions/checkout@v4
        with:
          repository: DerThorsten/praylib
          path: praylib
      - uses: prefix-dev/setup-pixi@v0.8.8
        with:
          manifest-path: praylib/pixi.toml
          environments: wasm
          cache: false
      - run: pixi run --manifest-path praylib/pixi.toml wasm
      - run: python3 praylib/src/module/praylib/deploy.py my_game --out site --praylib praylib/build/wasm32 --title "My game"
      - uses: actions/upload-pages-artifact@v3
        with:
          path: site

  deploy:
    needs: build
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4
```

Then, in the repository's settings, set **Pages → Source** to **GitHub Actions**.
Once praylib is on emscripten-forge, the praylib checkout and build go away and
`deploy.py` takes praylib from there.

## How it works

- The page loads pyjs (a CPython for WebAssembly) from the page itself, then
  praylib, numpy and your packages as conda packages, then your code as an
  archive mounted at `/app`.
- Downloads are cached by the browser; archives have content hashes in their
  names, so a new version of the page is fetched, an unchanged one is not.
- praylib is a side module of the pyjs runtime: raylib's web backend (GLFW,
  WebGL2, Web Audio) is part of it.
