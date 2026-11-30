# praylib

Python bindings for [raylib](https://www.raylib.com) 6.2, with raygui, raymath, rlgl
and rcamera, that run **natively and in the browser**. Press **▶ Run** to run it
right here (edit the code first if you like):

```{code-block} python
:class: praylib-run

import praylib as pr

pr.init_window(800, 450, "hello praylib")
pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_text("Congrats! You created your first window!", 190, 200, 20, pr.LIGHTGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
```

The same file runs on your desktop and, unchanged, on a static web page: one
command turns a folder of praylib code into a page you can put on GitHub Pages
(see {doc}`web`).

:::{tip}
**See it running:** all of raylib's examples, ported to Python, run in your
browser on <a href="../">the examples page</a>. Pick one in the gallery,
open the **Code** pane, change it and press **Run**.
:::

## Highlights

- **All of raylib**: the bindings are generated from raylib's own API description,
  in snake case (`DrawCircleV` → `pr.draw_circle_v`). Every one of raylib's 223
  examples has a Python port.
- **Pythonic where it costs nothing**: tuples convert to vectors / colors, structs
  have keyword constructors, `repr` and operators (`v + w`, `m @ n`), out
  parameters are returned, arrays are numpy arrays.
- **In the browser**: praylib runs on [pyjs](https://github.com/emscripten-forge/pyjs)
  with WebGL2 (OpenGL ES 3), audio included.

```{toctree}
:maxdepth: 2
:caption: Guide

installation
getting_started
api
web
examples
```

```{toctree}
:maxdepth: 1
:caption: Reference

reference
development
```
