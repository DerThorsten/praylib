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
| `pixi run -e web-test web-test` | every example of `build/pages` in headless Chromium |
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

## Known issue: wasm64 (emscripten, EM_JS in side modules)

praylib builds for wasm64, but `init_window` aborts there (`Aborted()`, then
`RuntimeError: unreachable`). The emscripten-forge package is wasm32 only until
this is fixed (`extra.ci.platforms` in its recipe).

The cause is in emscripten (6.0.8), not in praylib or raylib:

- `EM_JS` functions (C functions written in JavaScript) of the **main module** get
  their pointer arguments converted from BigInt to Number on wasm64 (`MEMORY64`):
  the build gives them a signature (`.sig`), and pointer arguments (`p`) are
  converted by it.
- The `EM_JS` functions of a **side module** are created by the dynamic linker
  when the module loads (`addEmJs` in `src/lib/libdylink.js`), only from their C
  signature string, without that conversion. On wasm64 their pointer arguments
  (`i64`) arrive as BigInt.
- raylib's web backend has `EM_JS` functions with pointers. The first one,
  `SetCanvasIdJs(char *out, int outSize)` at the start of `InitPlatform`, calls
  `stringToUTF8(canvasId, out, outSize)`, which computes `out + outSize`: BigInt +
  Number throws a `TypeError`.
- With WebAssembly exception handling a C++ landing pad also catches JavaScript
  exceptions: the `TypeError` unwinds into a C++ frame that must not throw,
  `std::terminate` runs, and the page shows only `Aborted()`.

Tests without a window pass on wasm64 (nothing calls raylib's `EM_JS` there).
praylib's own `EM_JS` (`src/web_audio_glue.c`) works by chance: `wasmTable.get`
of a 64-bit table takes BigInt indices.

The fix belongs into emscripten: `addEmJs` should convert pointer arguments (and
pointer results) by the C signature on `MEMORY64`, as for the main module.

To reproduce: `pixi run wasm64`, then a page with
`python src/module/praylib/deploy.py <dir with main.py> --out site --praylib build/wasm64 --arch wasm64`,
served and opened in a browser. The abort's stack trace points into the side
module at a function that calls `__gxx_wasm_personality_v0` and
`__cxa_begin_catch` (the landing pad).
