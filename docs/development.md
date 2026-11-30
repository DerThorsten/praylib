# Development

Everything runs through [pixi](https://pixi.sh) tasks (`pixi task list`):

| task | |
| --- | --- |
| `pixi run build` | the native extension, in place |
| `pixi run test` | the tests |
| `pixi run example [name]` | run an example natively |
| `pixi run generate` | regenerate the bindings from `api/*.json` |
| `pixi run update-api` | rewrite `api/*.json` with raylib's parser (after a raylib update) |
| `pixi run wasm` | the WebAssembly build in `build/wasm32`, incremental |
| `pixi run pages [praylib]` | the examples page in `build/pages` |
| `pixi run web-dev [port]` | `wasm`, `pages` and a server |
| `pixi run -e web-test web-test` | one example of `build/pages` in headless Chromium (CI); all of them: `pixi run -e web-test python scripts/test_page.py build/pages` |
| `pixi run emscripten wasm32` | the emscripten-forge conda package, with its tests |
| `pixi run docs [out]` | these docs (`build/docs`) |

The docs are part of the examples page (`<page>/docs/`): their links to the
examples point one level up, and the **▶ Run** buttons load pyjs, praylib and
numpy from there (into the docs page itself). `pixi run web-dev` builds both;
open <http://localhost:8000/docs/>.

## How the bindings are made

`scripts/generate_bindings.py` reads raylib's API description (`api/*.json`,
written by raylib's own parser) and writes nanobind code to `src/generated/`.
Its rules cover most functions: plain arguments, structs changed in place,
arrays with counts, out parameters, strings that may be NULL, pointer fields.
Functions that need more are written by hand in `src/manual/`. Every C function
is either bound, written by hand or skipped with a reason; the generator stops
otherwise.

## The browser build

praylib is built as a side module of the pyjs runtime against emscripten-forge's
`raylib-static` (OpenGL ES 3). `pixi run wasm` builds it without a conda recipe
(cmake + ninja, about 2 s after a change); `pixi run emscripten` makes the conda
package with the recipe in `emscripten_forge/recipe`, as CI does.
