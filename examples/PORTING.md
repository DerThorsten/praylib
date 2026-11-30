# Porting raylib's examples to praylib

One example = one file `examples/<raylib example name>.py`, ported from
`raylib/examples/<category>/<name>.c` (cmake fetches raylib to
`.pixi/build/_deps/raylib-src/`). Every example runs natively and in the
browser, where nothing may block.

## Structure

```python
"""raylib [core] example - <title>

Ported from raylib/examples/core/<name>.c (original by <author>, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "core"  # only with resources
GLSL_VERSION = "300es" if pr.is_web() else "330"           # only with shaders
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - <title>")
# ... setup: the C code before the loop ...
pr.set_target_fps(60)


def frame(dt):
    # the body of the C loop: update, then begin_drawing() ... end_drawing()
    ...


pr.set_main_loop_callback(frame)
```

- No `while not window_should_close()` loop: `set_main_loop_callback`. State
  across frames: module globals (`global`) or a small class / dataclass.
- Leave out the de-initialization after the loop (Unload*, CloseWindow).
- Close to the C original (logic, helpful comments), pythonic where it costs
  nothing: f-strings instead of TextFormat, lists, dataclasses for C structs.
  No per-pixel Python loops (slow in the browser): numpy instead.

## The API (`import praylib as pr`)

- raylib's functions in snake_case: `DrawCircleV` -> `pr.draw_circle_v`,
  `BeginMode3D` -> `pr.begin_mode_3d`. Enum values, colors, defines:
  `pr.KEY_RIGHT`, `pr.RED`, `pr.DEG2RAD`. rcamera (`camera_yaw`, ...) is in `pr`.
- `praylib.raymath` (`vector2_add`, ...), `praylib.rlgl` (rlgl.h without `rl`:
  `rlgl.begin(rlgl.RL_TRIANGLES)`), `praylib.gui` (raygui without `Gui`:
  `gui.button(rect, "ok")`).
- Structs: keyword constructors, zero by default (`pr.Camera3D(position=(0, 2, 4),
  target=(0, 0, 0), up=(0, 1, 0), fovy=45, projection=pr.CAMERA_PERSPECTIVE)`).
  Tuples / lists convert to Vector2/3/4, Color, Rectangle wherever one is expected.
  `repr`, unpacking, `==`; vectors / matrices have raymath methods and operators
  (`v.length()`, `v + w`, `v * 2.0`, `m @ n`).
- `T *` of a struct: the object, changed in place (`pr.update_camera(camera, mode)`).
- `const T *` + count: one argument, a list or a numpy array.
- `int *` / `float *` / `bool *`: values returned after the result:
  `result, value = gui.slider_bar(rect, "a", "b", value, 0, 10)`.
- `const char *` may be `None` (NULL): `pr.load_shader(None, fs)`.
- Pointer fields: number arrays are writable numpy views (`shader.locs[pr.SHADER_LOC_VECTOR_VIEW]
  = loc`, `mesh.vertices` (n, 3)), struct arrays are lists of references
  (`model.materials[0].maps[pr.MATERIAL_MAP_ALBEDO].texture = tex`, `model.meshes`,
  `font.glyphs`); `None` while NULL.
- Model animations: `anims = pr.load_model_animations(path)` (a list),
  `pr.unload_model_animations(anims)`; `anim.keyframe_poses[frame][bone]`,
  `model.skeleton.bind_pose[bone]`, `model.current_pose[bone]` (Transforms),
  `model.bone_matrices` (numpy (bones, 16), rows in Matrix field order:
  `model.bone_matrices[i] = list(matrix)`).
- New meshes: `mesh = pr.Mesh(); mesh.vertices = array (n, 3); mesh.texcoords = ...;
  mesh.indices = (t, 3)` (copies in raylib's memory; vertices / indices set the
  counts), then `pr.upload_mesh(mesh, False)`.
- Fonts by hand: `pr.load_font_data(...)` (GlyphInfo list), `pr.gen_image_font_atlas(...)`
  -> (image, recs); `font = pr.Font(); font.glyphs = ...; font.recs = ...`.
- `pr.image_data(image, frames=1)`: `image.data` as a uint8 numpy view (frames,
  height, width, bytes per pixel), e.g. the frames of `load_image_anim`.
  `pr.set_trace_log_callback(f)`: `f(level, text)` gets raylib's log messages.
- Audio callbacks (`set_audio_stream_callback`, `attach_audio_stream_processor`,
  `attach_audio_mixed_processor`): a python function `f(buffer)`, `buffer` a numpy
  view (frames, channels) to fill / change in place, valid during the call only.
  Natively it runs on the audio thread: numpy, no per-sample loops.
- Exact names: `src/generated/*.cpp`, `src/manual/*.cpp`; what is not bound and
  why: `src/module/praylib/_api.py`.

## Resources

- `examples/resources/<category>/` mirrors raylib's
  `examples/<category>/resources/`: copy the files an example needs with the same
  relative path; `RESOURCES / "<path as in C>"`.
- Large files (> 300 KB) used by one example only: `examples/resources/<example
  name>/` instead (`RESOURCES_OWN = Path(__file__).parent / "resources" / "<name>"`).
- The page downloads, right before an example starts, only
  `resources/<prefix>/` for each prefix of its name (`models_loading.py`:
  `resources/models/`, `resources/models_loading/`).
- Skip an example whose assets are over 10 MB.

## Shaders

The browser has WebGL2 (raylib built for OpenGL ES 3): shaders are GLSL ES 3.00.
Copy raylib's `glsl330` files, then make the `glsl300es` ones:

    python scripts/glsl_to_300es.py examples/resources/shaders/shaders/glsl330/fog.fs

Fix what GLSL ES rejects beyond that (no implicit int -> float like `2*PI`, ...):
the test below fails on raylib's "Failed to compile" log lines.

## Browser specifics

- `set_target_fps` / `window_should_close` are handled (the browser paces frames).
- `disable_cursor()`: fine, the pointer lock applies after a click.
- `FLAG_WINDOW_RESIZABLE`: only natively (`if not pr.is_web()`), in the browser
  the canvas would take over the page.
- Audio works in the browser as in C (`init_audio_device`, sounds, music
  streams); browsers start it after the first click / key press.
- Helper headers of the examples (`rlights.h`, `reasings.h`, ...): write the
  needed parts in Python inside the example (each example is one file).
- A browser texture is at most 4096 px per side (split bigger images).

## Test in the browser

    pixi run wasm                # the wasm praylib (build/wasm32, incremental)
    python src/module/praylib/deploy.py examples --out build/pages_x --praylib build/wasm32 --cache build/cache
    pixi run -e web-test python scripts/test_page.py build/pages_x --screenshots build/screenshots_x --only <names>

The test fails on Python errors and on raylib failures (missing file, shader);
look at the screenshots too.
