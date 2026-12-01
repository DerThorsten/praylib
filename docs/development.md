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
| `pixi run wasm64` | the same for wasm64 in `build/wasm64` (does not run yet, see below) |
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

## Known issue: wasm64 (EM_JS pointers are BigInt)

On wasm64 `init_window` aborted (`Aborted()`, then `RuntimeError: unreachable`).
The emscripten-forge package of praylib is wasm32 only until raylib-static has
the fix (emscripten-forge/recipes#8767; then `extra.ci.platforms` in praylib's
recipe can allow wasm64).

The cause:

- On wasm64 (`MEMORY64`) a pointer is an `i64`, and `EM_JS` functions (C
  functions written in JavaScript) get their pointer arguments as BigInt (and
  must return pointers as BigInt). emscripten does not convert them: an `EM_JS`
  signature comes from the wasm types, where a pointer and an `int64_t` are the
  same `i64` (`j`).
- raylib's web backend has `EM_JS` functions written for wasm32. The first one,
  `SetCanvasIdJs(char *out, int outSize)` at the start of `InitPlatform`, calls
  `stringToUTF8(canvasId, out, outSize)`, which computes `out + outSize`: BigInt +
  Number throws a `TypeError`.
- With WebAssembly exception handling a C++ landing pad also catches JavaScript
  exceptions: the `TypeError` unwinds into a C++ frame that must not throw,
  `std::terminate` runs, and the page shows only `Aborted()`.

The fix (emscripten-forge/recipes#8767, a patch of raylib-static):
`stringToUTF8(canvasId, Number(out), outSize)`; `Number()` keeps a wasm32
pointer as it is. With it praylib runs on wasm64 (tested with the local build).
Not fixed: raylib's clipboard `EM_JS` functions (`GetLastPastedText`,
`GetLastPastedImage`) return pointers, which must be BigInt on wasm64.

Tests without a window passed on wasm64 (nothing calls raylib's `EM_JS` there).
praylib's own `EM_JS` (`src/web_audio_glue.c`) takes the BigInts as they are:
`wasmTable.get` of a 64-bit table takes BigInt indices.

To reproduce: `pixi run wasm64`, then a page with
`python src/module/praylib/deploy.py <dir with main.py> --out site --praylib build/wasm64 --arch wasm64`,
served and opened in a browser. The abort's stack trace points into the side
module at a function that calls `__gxx_wasm_personality_v0` and
`__cxa_begin_catch` (the landing pad).
