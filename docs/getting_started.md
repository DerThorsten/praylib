# Getting started

## A first program

```python
import praylib as pr

pr.init_window(800, 450, "bouncing ball")
pr.set_target_fps(60)

position = pr.Vector2(400, 225)
speed = pr.Vector2(300, 200)  # pixels per second


def frame(dt):
    # update
    position.x += speed.x * dt
    position.y += speed.y * dt
    if not 20 < position.x < pr.get_screen_width() - 20:
        speed.x *= -1
    if not 20 < position.y < pr.get_screen_height() - 20:
        speed.y *= -1

    # draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_circle_v(position, 20, pr.MAROON)
    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
```

## The main loop

A raylib program in C loops with `while (!WindowShouldClose())`. In praylib you
pass the body of that loop to `pr.set_main_loop_callback(frame)` instead:

- natively it loops, calls `frame(dt)` (`dt`: seconds since the last frame) until
  the window should close, and closes the window;
- in the browser it returns at once and the browser calls `frame(dt)` for every
  animation frame. A loop of your own would block the page.

State that lives across frames goes into module globals (`global x` in `frame`),
a small class or a dataclass.

Writing your program this way is all it takes to run it on the web as well.

## Drawing with context managers

`begin_*` / `end_*` pairs have context managers:

```python
with pr.drawing_ctx():
    pr.clear_background(pr.RAYWHITE)
    with pr.mode_2d_ctx(camera):
        pr.draw_rectangle(0, 0, 100, 100, pr.RED)
```

## Native or browser?

`pr.is_web()` tells you where you run, e.g. for things only one side has:

```python
if not pr.is_web():
    pr.set_config_flags(pr.FLAG_WINDOW_RESIZABLE)
GLSL_VERSION = "300es" if pr.is_web() else "330"
```
