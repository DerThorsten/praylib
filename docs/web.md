# Deploying your game to the web

> **Deprecated:** `praylib.deploy` is no longer developed. Use
> [pyjs-pack](https://github.com/DerThorsten/pyjs-pack) instead, with
> `dependencies = ["praylib"]` and `pre-main = "praylib"` in
> `[tool.pyjs-pack]` of your `pyproject.toml`.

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
- Every top-level `.py` file is an entry: `?main=<file>.py` in the URL picks one
  (and the `gallery` option lists them in the page).
- `resources/<prefix>/` is a separate download, made right before an entry whose
  name is `<prefix>.py` or starts with `<prefix>_` starts. A page with many
  programs stays light: each downloads only what it needs.

## 3. Build the page

You need Python 3, [py-rattler](https://pypi.org/project/py-rattler/) and
`deploy.py` from praylib's repository, nothing else: praylib itself (built for
WebAssembly) comes from [emscripten-forge](https://emscripten-forge.org), pyjs
from npm, both are downloaded and copied into the page.

```bash
pip install py-rattler
git clone --depth 1 --branch 0.10.1 https://github.com/DerThorsten/praylib
python praylib/src/module/praylib/deploy.py my_game --out site
python -m http.server -d site 8000      # open http://localhost:8000
```

With praylib installed natively (`pip install praylib`, which brings py-rattler),
`python -m praylib.deploy my_game --out site` or `praylib-deploy my_game --out site`
does the same.

| flag | |
| --- | --- |
| `--out DIR` | the page directory (recreated) |
| `--cache DIR` | where downloads are cached (default `~/.cache/praylib-deploy`) |
| `--praylib PATH` | a praylib of your own instead of emscripten-forge's: `build/wasm32` of a praylib checkout (`pixi run wasm`) or a rattler-build output directory (`pixi run emscripten`: `emscripten_forge/output`) |
| `--arch wasm32\|wasm64` | the WebAssembly architecture |

The page pins what it loads when it is built: the newest praylib on
emscripten-forge and the packages you ask for, with their dependencies, solved
(as conda does) together with the Python and the pyjs of the page. A request that
cannot be met stops the build with the solver's message. Packages are taken from
emscripten-forge first; pure Python ones (`noarch`) also from conda-forge, and
those are copied into the page.

## The page and its options

By default the page is your game and nothing else: the canvas scaled to the
window, a loading bar while everything downloads, a fullscreen button in the
corner. Everything else is an option: a flag, or a key of a `deploy.json` in the
code folder (a flag wins over the file).

| option | default | |
| --- | --- | --- |
| `title` | `praylib` | the page title (also on the loading screen) |
| `main` | `main.py`, else the first | the entry started by default |
| `packages` | none | more packages, e.g. `scipy`, `pyb2d3`; with a version if needed (`"numpy <3"`) |
| `canvas` | `fit` | how the canvas is sized, see below |
| `fullscreen` | on | the fullscreen button (`--no-fullscreen`) |
| `loading` | on | the loading bar (`--no-loading`: for one of your own) |
| `splash` | none | an image above the loading bar |
| `css` | none | a CSS file, loaded after the page's own |
| `js` | none | a JavaScript module, loaded before the game starts |
| `editor` | off | a **Code** button: an editor for the files of the code folder |
| `gallery` | off | a tree of the entries and ◀ ↻ ▶ (Alt+P / Alt+R / Alt+N) to switch between them without reloading |

```bash
python -m praylib.deploy my_game --out site --title "My game" --canvas resize --packages pyb2d3
```

or `my_game/deploy.json` (file paths are relative to the folder):

```json
{
  "title": "My game",
  "packages": ["pyb2d3"],
  "canvas": "resize",
  "splash": "resources/splash.png",
  "css": "page.css"
}
```

The <a href="../">praylib examples</a> are built with
`--gallery --editor --canvas fixed`.

### The canvas

- `fit`: the canvas keeps the resolution of `init_window` and is scaled to the
  largest size that fits the page, with its aspect ratio. The mouse and touches
  stay right. Nothing to do in the game.
- `resize`: the window gets the size of the page (and follows it): draw with
  `pr.get_screen_width()` / `pr.get_screen_height()`, as with a resizable window
  natively.
- `fixed`: the canvas has the size of `init_window`, only shrunk when the page is
  narrower.

### Fullscreen

The button puts the game, sized by the canvas option, on the whole screen. In
Python, `pr.toggle_fullscreen()` and `pr.is_window_fullscreen()` do the same in
the browser and natively, e.g. for a button of your own:

```python
if pr.is_key_pressed(pr.KEY_F):
    pr.toggle_fullscreen()
```

Browsers allow it only right after a click or a key press (and not at all on
iPhones: the button is hidden there).

### The loading screen and your own style

The loading screen shows the title, the splash image, a bar (the share of the
bytes downloaded) and the current step. A CSS file of your own changes its
look, and the rest of the page's:

```css
:root { --bg: #101820; --green: #ffb000; --stage-padding: 24px; }
#loading .title { font-size: 40px; }
#fullscreen { top: auto; bottom: 8px; }
```

`--bg` is the background, `--green` the accent color, `--stage-padding` the
space around the canvas. The elements: `#stage` (around the canvas), `#canvas`,
`#loading` with `#splash`, `.title`, `.bar`, `#loading-bar` and `#loading-step`,
`#fullscreen`, `#status` (errors).

For more than a style, the page tells what happens with events on `window`. A
module given as `js` is loaded before the game:

```js
window.addEventListener("praylib:progress", (e) => {
  // e.detail: {fraction (0..1), text, item, phase, done, total}
  document.title = `${Math.round(100 * e.detail.fraction)} %`;
});
window.addEventListener("praylib:ready", () => { /* the game runs */ });
window.addEventListener("praylib:error", (e) => console.log(e.detail.text));
```

With `--no-loading` nothing is shown while loading: build the screen of your
own from these events.

### The editor

With `editor`, **Code** opens an editor (Monaco) with a tree of the folder's
text files: the entry, the modules it imports, shaders. **Run** (Ctrl/Cmd+Enter)
restarts the game with all changes. Edits are saved in the browser as you type
and are there again on the next visit; **Revert** brings back the original of
the file shown.

### Errors

A Python error stops the frame loop and is shown over the canvas (with the
editor: below the code).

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
      # deploy.py (praylib itself comes from emscripten-forge)
      - run: git clone --depth 1 --branch 0.10.1 https://github.com/DerThorsten/praylib
      - run: pip install py-rattler
      - run: python3 praylib/src/module/praylib/deploy.py my_game --out site --title "My game"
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
No build step: the job only downloads (praylib, numpy and pyjs are cached by
`deploy.py` in `~/.cache/praylib-deploy`).

## How it works

- The page loads pyjs (a CPython for WebAssembly) from the page itself, then
  praylib, numpy and your packages as conda packages, then your code as an
  archive mounted at `/app`. `config.json` in the page says what, and holds the
  options.
- Downloads are cached by the browser; archives have content hashes in their
  names, so a new version of the page is fetched, an unchanged one is not.
- praylib is a side module of the pyjs runtime: raylib's web backend (GLFW,
  WebGL2, Web Audio) is part of it.
