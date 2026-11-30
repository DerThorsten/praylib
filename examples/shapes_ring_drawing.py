"""raylib [shapes] example - ring drawing

Ported from raylib/examples/shapes/shapes_ring_drawing.c (original by Vlad Adrian and Ramon Santamaria, zlib license).
"""
import math

import praylib as pr
from praylib import gui

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - ring drawing")

center = pr.Vector2((pr.get_screen_width() - 300) / 2.0, pr.get_screen_height() / 2.0)

inner_radius = 80.0
outer_radius = 190.0

start_angle = 0.0
end_angle = 360.0
segments = 0.0

draw_ring = True
draw_ring_lines = False
draw_circle_lines = False

pr.set_target_fps(60)


def frame(dt):
    global inner_radius, outer_radius, start_angle, end_angle, segments
    global draw_ring, draw_ring_lines, draw_circle_lines

    # NOTE: All variables update happens inside GUI control functions
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_line(500, 0, 500, pr.get_screen_height(), pr.fade(pr.LIGHTGRAY, 0.6))
    pr.draw_rectangle(500, 0, pr.get_screen_width() - 500, pr.get_screen_height(), pr.fade(pr.LIGHTGRAY, 0.3))

    if draw_ring:
        pr.draw_ring(center, inner_radius, outer_radius, start_angle, end_angle, int(segments), pr.fade(pr.MAROON, 0.3))
    if draw_ring_lines:
        pr.draw_ring_lines(center, inner_radius, outer_radius, start_angle, end_angle, int(segments), pr.fade(pr.BLACK, 0.4))
    if draw_circle_lines:
        pr.draw_circle_sector_lines(center, outer_radius, start_angle, end_angle, int(segments), pr.fade(pr.BLACK, 0.4))

    # Draw GUI controls
    _, start_angle = gui.slider_bar((600, 40, 120, 20), "StartAngle", f"{start_angle:.2f}", start_angle, -450, 450)
    _, end_angle = gui.slider_bar((600, 70, 120, 20), "EndAngle", f"{end_angle:.2f}", end_angle, -450, 450)

    _, inner_radius = gui.slider_bar((600, 140, 120, 20), "InnerRadius", f"{inner_radius:.2f}", inner_radius, 0, 100)
    _, outer_radius = gui.slider_bar((600, 170, 120, 20), "OuterRadius", f"{outer_radius:.2f}", outer_radius, 0, 200)

    _, segments = gui.slider_bar((600, 240, 120, 20), "Segments", f"{segments:.2f}", segments, 0, 100)

    _, draw_ring = gui.check_box((600, 320, 20, 20), "Draw Ring", draw_ring)
    _, draw_ring_lines = gui.check_box((600, 350, 20, 20), "Draw RingLines", draw_ring_lines)
    _, draw_circle_lines = gui.check_box((600, 380, 20, 20), "Draw CircleLines", draw_circle_lines)

    min_segments = math.ceil((end_angle - start_angle) / 90)
    manual = segments >= min_segments
    pr.draw_text(f"MODE: {'MANUAL' if manual else 'AUTO'}", 600, 270, 10, pr.MAROON if manual else pr.DARKGRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
