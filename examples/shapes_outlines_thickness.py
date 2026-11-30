"""raylib [shapes] example - outlines thickness

Ported from raylib/examples/shapes/shapes_outlines_thickness.c (original by Matthew Roush (@MatthewRoush), zlib license).
"""
import praylib as pr
from praylib import gui

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - outlines thickness")

thick = 5.0

pr.set_target_fps(60)


def frame(dt):
    global thick

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    _, thick = gui.slider_bar((290, 50, 220, 24), "Thickness", f"{thick:.2f}", thick, -30.0, 30.0)

    pr.draw_rectangle(35, 180, 220, 220, pr.LIGHTGRAY)
    pr.draw_rectangle_lines_ex((35, 180, 220, 220), thick, pr.BLUE)
    pr.draw_text("DrawRectangleLinesEx()", 35, 160, 10, pr.BLACK)

    pr.draw_rectangle_rounded((290, 180, 220, 220), 0.2, 9, pr.LIGHTGRAY)
    pr.draw_rectangle_rounded_lines_ex((290, 180, 220, 220), 0.2, 9, thick, pr.BLUE)
    pr.draw_text("DrawRectangleRoundedLinesEx()", 290, 160, 10, pr.BLACK)

    pr.draw_circle(655, 290, 110, pr.LIGHTGRAY)
    pr.draw_circle_lines_ex((655, 290), 110, thick, pr.BLUE)
    pr.draw_text("DrawCircleLinesEx()", 545, 160, 10, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
