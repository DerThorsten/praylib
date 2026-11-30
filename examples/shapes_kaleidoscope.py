"""raylib [shapes] example - kaleidoscope

Ported from raylib/examples/shapes/shapes_kaleidoscope.c (original by Hugo ARNAL (@hugoarnal), zlib license).
"""
import praylib as pr
from praylib import gui

MAX_DRAW_LINES = 8192

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - kaleidoscope")

# Line drawing properties
symmetry = 6
angle = 360.0 / symmetry
thickness = 3.0
reset_button_rec = pr.Rectangle(SCREEN_WIDTH - 55.0, 5.0, 50, 25)
back_button_rec = pr.Rectangle(SCREEN_WIDTH - 55.0, SCREEN_HEIGHT - 30.0, 25, 25)
next_button_rec = pr.Rectangle(SCREEN_WIDTH - 30.0, SCREEN_HEIGHT - 30.0, 25, 25)
mouse_pos = pr.Vector2(0, 0)
scale_vector = pr.Vector2(1.0, -1.0)
offset = pr.Vector2(pr.get_render_width() / 2.0, pr.get_render_height() / 2.0)

camera = pr.Camera2D(offset=offset, zoom=1.0)

lines = []  # (start, end) pairs: a mouse line followed by its reflection
current_line_counter = 0
reset_button_clicked = False
back_button_clicked = False
next_button_clicked = False

pr.set_target_fps(20)


def frame(dt):
    global mouse_pos, lines, current_line_counter
    global reset_button_clicked, back_button_clicked, next_button_clicked

    # Update
    prev_mouse_pos = mouse_pos
    mouse_pos = pr.get_mouse_position()

    line_start = mouse_pos - offset
    line_end = prev_mouse_pos - offset

    if (pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT)
            and not pr.check_collision_point_rec(mouse_pos, reset_button_rec)
            and not pr.check_collision_point_rec(mouse_pos, back_button_rec)
            and not pr.check_collision_point_rec(mouse_pos, next_button_rec)):
        s = 0
        while s < symmetry and len(lines) < MAX_DRAW_LINES - 1:
            line_start = line_start.rotate(angle * pr.DEG2RAD)
            line_end = line_end.rotate(angle * pr.DEG2RAD)

            # Store mouse line
            lines.append((line_start, line_end))
            # Store reflective line
            lines.append((line_start.multiply(scale_vector), line_end.multiply(scale_vector)))

            current_line_counter = len(lines)
            s += 1

    if reset_button_clicked:
        lines = []
        current_line_counter = 0

    if back_button_clicked and current_line_counter > 0:
        current_line_counter -= 1

    if next_button_clicked and current_line_counter < MAX_DRAW_LINES and current_line_counter + 1 <= len(lines):
        current_line_counter += 1

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.begin_mode_2d(camera)

    # NOTE: the C original draws all lines 'symmetry' times on top of each other, once is enough
    for i in range(0, current_line_counter, 2):
        for start, end in lines[i:i + 2]:
            pr.draw_line_ex(start, end, thickness, pr.BLACK)

    pr.end_mode_2d()

    if current_line_counter - 1 < 0:
        gui.disable()

    back_button_clicked = gui.button(back_button_rec, "<")
    gui.enable()

    if current_line_counter + 1 > len(lines):
        gui.disable()

    next_button_clicked = gui.button(next_button_rec, ">")
    gui.enable()
    reset_button_clicked = gui.button(reset_button_rec, "Reset")

    pr.draw_text(f"LINES: {current_line_counter}/{MAX_DRAW_LINES}", 10, SCREEN_HEIGHT - 30, 20, pr.MAROON)
    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
