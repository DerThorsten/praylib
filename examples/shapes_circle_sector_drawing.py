"""raylib [shapes] example - circle sector drawing

Ported from raylib/examples/shapes/shapes_circle_sector_drawing.c (original by Vlad Adrian (@demizdor) and Ramon Santamaria (@raysan5), zlib license).
"""
import math

import praylib as pr
from praylib import gui

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - circle sector drawing")

center = pr.Vector2((pr.get_screen_width() - 300) / 2.0, pr.get_screen_height() / 2.0)

outer_radius = 180.0
start_angle = 0.0
end_angle = 180.0
segments = 10.0

pr.set_target_fps(60)


def frame(dt):
    global outer_radius, start_angle, end_angle, segments

    # NOTE: All variables update happens inside GUI control functions
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_line(500, 0, 500, pr.get_screen_height(), pr.fade(pr.LIGHTGRAY, 0.6))
    pr.draw_rectangle(500, 0, pr.get_screen_width() - 500, pr.get_screen_height(), pr.fade(pr.LIGHTGRAY, 0.3))

    pr.draw_circle_sector(center, outer_radius, start_angle, end_angle, int(segments), pr.fade(pr.MAROON, 0.3))
    pr.draw_circle_sector_lines(center, outer_radius, start_angle, end_angle, int(segments), pr.fade(pr.MAROON, 0.6))

    # Draw GUI controls
    _, start_angle = gui.slider_bar((600, 40, 120, 20), "StartAngle", f"{start_angle:.2f}", start_angle, 0, 720)
    _, end_angle = gui.slider_bar((600, 70, 120, 20), "EndAngle", f"{end_angle:.2f}", end_angle, 0, 720)

    _, outer_radius = gui.slider_bar((600, 140, 120, 20), "Radius", f"{outer_radius:.2f}", outer_radius, 0, 200)
    _, segments = gui.slider_bar((600, 170, 120, 20), "Segments", f"{segments:.2f}", segments, 0, 100)

    min_segments = math.ceil((end_angle - start_angle) / 90)
    manual = segments >= min_segments
    pr.draw_text(f"MODE: {'MANUAL' if manual else 'AUTO'}", 600, 200, 10, pr.MAROON if manual else pr.DARKGRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
