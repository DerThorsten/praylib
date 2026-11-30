# Using the API

praylib follows raylib closely: if you know raylib (or read its
[cheatsheet](https://www.raylib.com/cheatsheet/cheatsheet.html)), you know praylib.

## Names

| raylib | praylib |
| --- | --- |
| `DrawCircleV(...)` | `pr.draw_circle_v(...)` |
| `BeginMode3D(camera)` | `pr.begin_mode_3d(camera)` |
| `KEY_RIGHT`, `RED`, `DEG2RAD` | `pr.KEY_RIGHT`, `pr.RED`, `pr.DEG2RAD` |
| raymath `Vector2Add` | `praylib.raymath.vector2_add` (or `v + w`) |
| rlgl `rlBegin(RL_TRIANGLES)` | `praylib.rlgl.begin(rlgl.RL_TRIANGLES)` |
| raygui `GuiButton` | `praylib.gui.button` |
| rcamera `CameraYaw` | `pr.camera_yaw` |

## Structs

Structs have keyword constructors (fields not given are zero, as in C), `repr`,
unpacking and `==`:

```python
camera = pr.Camera3D(position=(0, 2, 4), target=(0, 0, 0), up=(0, 1, 0),
                     fovy=45, projection=pr.CAMERA_PERSPECTIVE)
x, y = pr.get_mouse_position()
```

Tuples and lists convert to `Vector2/3/4`, `Color` and `Rectangle` wherever one is
expected: `pr.draw_rectangle_rec((10, 10, 50, 20), (255, 0, 0, 255))`.

Vectors and matrices have the raymath functions as methods and operators:
`v.length()`, `v.normalize()`, `v + w`, `v * 2.0`, `m @ n`.

## Arguments and results

| C | praylib |
| --- | --- |
| `T *` of a struct (changed in place) | the object, changed in place: `pr.update_camera(camera, mode)` |
| `const T *` + count | one list or numpy array: `pr.draw_triangle_fan(points, color)` |
| `int *`, `float *`, `bool *` outputs | returned after the result: `pressed, value = gui.slider_bar(...)` |
| `const char *` | `str`, or `None` for NULL: `pr.load_shader(None, "fx.fs")` |
| `TextFormat(...)` and friends | Python's f-strings and `str` methods |

## Pointer fields: numpy views and lists

Fields that point to raylib's memory are views, valid while the data is loaded:

- number arrays are writable numpy arrays: `shader.locs`, `mesh.vertices` (n, 3),
  `model.bone_matrices` (bones, 16);
- struct arrays are lists of references: `model.materials[0].maps[pr.MATERIAL_MAP_ALBEDO].texture = tex`,
  `model.meshes`, `font.glyphs`, `anim.keyframe_poses[frame][bone]`;
- `None` while the pointer is NULL.

Mesh arrays and font glyphs can be set: the data is copied into raylib's memory
(freed by `unload_mesh` / `unload_font`):

```python
mesh = pr.Mesh()
mesh.vertices = [(0, 0, 0), (1, 0, 0), (0, 1, 0)]   # sets vertex_count
mesh.texcoords = [(0, 0), (1, 0), (0, 1)]
pr.upload_mesh(mesh, False)
```

`pr.image_data(image, frames)` is an image's pixel data as numpy (e.g. the frames
of a GIF loaded with `load_image_anim`).

## Callbacks

- Audio: `set_audio_stream_callback(stream, f)`, `attach_audio_stream_processor(stream, f)`,
  `attach_audio_mixed_processor(f)`. `f(buffer)` gets a numpy view
  (frames, channels) to fill or change in place. Natively it runs on the audio
  thread: use numpy, not a Python loop per sample.
- Logging: `set_trace_log_callback(f)`, `f(level, text)`.

## What is not bound

Some C functions have no binding because Python has them (file and string
helpers, compression, hashing), or because a binding returns a Python object
instead (`Unload*` of data that is now a list or array). The full list with the
reason for each is in `praylib/_api.py`.
