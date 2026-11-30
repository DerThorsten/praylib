# praylib

[![CI](https://github.com/DerThorsten/praylib/actions/workflows/pages.yml/badge.svg)](https://github.com/DerThorsten/praylib/actions/workflows/pages.yml)
[![docs](https://img.shields.io/badge/docs-online-a6e22e)](https://derthorsten.github.io/praylib/docs/)

Python bindings for [raylib](https://www.raylib.com) 6.2 (with raygui, raymath,
rlgl), natively and in the browser.

- **Playground**: <https://derthorsten.github.io/praylib/>: all of raylib's
  examples in Python, running in your browser, editable
- **Docs**: <https://derthorsten.github.io/praylib/docs/>: getting started, the
  API, and how to put your own game on the web

```python
import praylib as pr

pr.init_window(800, 450, "hello praylib")


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_text("Hello praylib!", 190, 200, 20, pr.LIGHTGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
```
