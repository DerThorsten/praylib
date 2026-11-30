"""raylib [shapes] example - rounded rectangle drawing

Ported from raylib/examples/shapes/shapes_rounded_rectangle_drawing.c (original by Vlad Adrian (@demizdor) and Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr
from praylib import gui

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - rounded rectangle drawing")

roundness = 0.2
width = 200.0
height = 100.0
segments = 0.0
line_thick = 1.0

draw_rect = False
draw_rounded_rect = True
draw_rounded_lines = False

pr.set_target_fps(60)


def frame(dt):
    global roundness, width, height, segments, line_thick
    global draw_rect, draw_rounded_rect, draw_rounded_lines

    # Update
    rec = pr.Rectangle((pr.get_screen_width() - width - 250) / 2, (pr.get_screen_height() - height) / 2.0, width, height)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_line(560, 0, 560, pr.get_screen_height(), pr.fade(pr.LIGHTGRAY, 0.6))
    pr.draw_rectangle(560, 0, pr.get_screen_width() - 500, pr.get_screen_height(), pr.fade(pr.LIGHTGRAY, 0.3))

    if draw_rect:
        pr.draw_rectangle_rec(rec, pr.fade(pr.GOLD, 0.6))
    if draw_rounded_rect:
        pr.draw_rectangle_rounded(rec, roundness, int(segments), pr.fade(pr.MAROON, 0.2))
    if draw_rounded_lines:
        pr.draw_rectangle_rounded_lines_ex(rec, roundness, int(segments), line_thick, pr.fade(pr.MAROON, 0.4))

    # Draw GUI controls
    _, width = gui.slider_bar((640, 40, 105, 20), "Width", f"{width:.2f}", width, 0, pr.get_screen_width() - 300)
    _, height = gui.slider_bar((640, 70, 105, 20), "Height", f"{height:.2f}", height, 0, pr.get_screen_height() - 50)
    _, roundness = gui.slider_bar((640, 140, 105, 20), "Roundness", f"{roundness:.2f}", roundness, 0.0, 1.0)
    _, line_thick = gui.slider_bar((640, 170, 105, 20), "Thickness", f"{line_thick:.2f}", line_thick, 0, 20)
    _, segments = gui.slider_bar((640, 240, 105, 20), "Segments", f"{segments:.2f}", segments, 0, 60)

    _, draw_rounded_rect = gui.check_box((640, 320, 20, 20), "DrawRoundedRect", draw_rounded_rect)
    _, draw_rounded_lines = gui.check_box((640, 350, 20, 20), "DrawRoundedLines", draw_rounded_lines)
    _, draw_rect = gui.check_box((640, 380, 20, 20), "DrawRect", draw_rect)

    manual = segments >= 4
    pr.draw_text(f"MODE: {'MANUAL' if manual else 'AUTO'}", 640, 280, 10, pr.MAROON if manual else pr.DARKGRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
