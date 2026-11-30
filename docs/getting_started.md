# Getting started

The snippets with a **▶ Run** button run in your browser, right below them. The
code boxes are editable: change something and run it again (Ctrl/Cmd+Enter).

## A first program

```{code-block} python
:class: praylib-run

import praylib as pr

pr.init_window(800, 450, "bouncing ball")
pr.set_target_fps(60)

position = pr.Vector2(400, 225)
speed = pr.Vector2(300, 200)  # pixels per second


def frame(dt):
    # update
    position.x += speed.x * dt
    position.y += speed.y * dt
    # bounce off the walls
    if position.x < 20 or position.x > pr.get_screen_width() - 20:
        speed.x = abs(speed.x) if position.x < 20 else -abs(speed.x)
    if position.y < 20 or position.y > pr.get_screen_height() - 20:
        speed.y = abs(speed.y) if position.y < 20 else -abs(speed.y)

    # draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_circle_v(position, 20, pr.MAROON)
    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
```

Natively, save it as `ball.py` and run `python ball.py` (see {doc}`installation`).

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

## Input, a camera and context managers

`begin_*` / `end_*` pairs have context managers (`drawing_ctx`, `mode_2d_ctx`,
`shader_ctx`). Move the square with the arrow keys (click the canvas first),
zoom with the mouse wheel:

```{code-block} python
:class: praylib-run

import praylib as pr

pr.init_window(800, 450, "camera")
pr.set_target_fps(60)

player = pr.Rectangle(380, 205, 40, 40)
camera = pr.Camera2D(offset=(400, 225), target=(400, 225), rotation=0, zoom=1)


def frame(dt):
    speed = 200 * dt
    if pr.is_key_down(pr.KEY_RIGHT):
        player.x += speed
    if pr.is_key_down(pr.KEY_LEFT):
        player.x -= speed
    if pr.is_key_down(pr.KEY_DOWN):
        player.y += speed
    if pr.is_key_down(pr.KEY_UP):
        player.y -= speed
    camera.target = (player.x + 20, player.y + 20)
    camera.zoom = min(max(camera.zoom + pr.get_mouse_wheel_move() * 0.1, 0.2), 4)

    with pr.drawing_ctx():
        pr.clear_background(pr.RAYWHITE)
        with pr.mode_2d_ctx(camera):
            for x in range(-1000, 1800, 100):
                pr.draw_line(x, -1000, x, 1450, pr.LIGHTGRAY)
            for y in range(-1000, 1450, 100):
                pr.draw_line(-1000, y, 1800, y, pr.LIGHTGRAY)
            pr.draw_rectangle_rec(player, pr.RED)
        pr.draw_text("arrow keys: move, wheel: zoom", 10, 10, 20, pr.DARKGRAY)


pr.set_main_loop_callback(frame)
```

## Native or browser?

`pr.is_web()` tells you where you run, e.g. for things only one side has:

```python
if not pr.is_web():
    pr.set_config_flags(pr.FLAG_WINDOW_RESIZABLE)
GLSL_VERSION = "300es" if pr.is_web() else "330"
```
