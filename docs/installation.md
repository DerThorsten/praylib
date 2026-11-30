# Installation

praylib is built from source with [pixi](https://pixi.sh), which brings the
compilers, cmake and Python (3.14). raylib and raygui are downloaded and built by
cmake.

```bash
git clone https://github.com/DerThorsten/praylib
cd praylib
pixi run build            # the extension, built in place (src/module/praylib)
pixi run test             # the tests
pixi run example          # a first window (examples/praylib_hello_world.py)
```

Use it from your own code with the package directory on the path:

```bash
PYTHONPATH=/path/to/praylib/src/module pixi run --manifest-path /path/to/praylib/pixi.toml python my_game.py
```

On Linux the X11 and OpenGL development files come from conda-forge (see
`pixi.toml`), nothing needs to be installed system wide.

## For the browser

Nothing to install: praylib for the browser is the `praylib` package of
[emscripten-forge](https://emscripten-forge.org), and pages made with
{doc}`deploy.py <web>` take it from there.

Working on praylib itself, build the WebAssembly package from your checkout and
pass it to the deploy command (`--praylib`):

```bash
pixi run wasm             # build/wasm32: fast, incremental (emscripten + cmake)
pixi run emscripten       # or the conda package (emscripten_forge/output), with its tests
```
