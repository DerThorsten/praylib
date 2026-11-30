"""raylib [shapes] example - triangle strip

Ported from raylib/examples/shapes/shapes_triangle_strip.c (original by Jopestpe (@jopestpe), zlib license).
"""
import math

import praylib as pr
from praylib import gui

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - triangle strip")

center = pr.Vector2(SCREEN_WIDTH / 2.0 - 125.0, SCREEN_HEIGHT / 2.0)
segments = 6.0
inside_radius = 100.0
outside_radius = 150.0
outline = True

pr.set_target_fps(60)


def frame(dt):
    global segments, outline

    # Update
    point_count = int(segments)
    angle_step = (360.0 / point_count) * pr.DEG2RAD

    points = []
    for i in range(point_count):
        angle1 = i * angle_step
        points.append(pr.Vector2(center.x + math.cos(angle1) * inside_radius, center.y + math.sin(angle1) * inside_radius))
        angle2 = angle1 + angle_step / 2.0
        points.append(pr.Vector2(center.x + math.cos(angle2) * outside_radius, center.y + math.sin(angle2) * outside_radius))
    points += points[:2]

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for i in range(point_count):
        a, b, c, d = points[i * 2:i * 2 + 4]

        angle1 = i * angle_step
        pr.draw_triangle(c, b, a, pr.color_from_hsv(angle1 * pr.RAD2DEG, 1.0, 1.0))
        pr.draw_triangle(d, b, c, pr.color_from_hsv((angle1 + angle_step / 2) * pr.RAD2DEG, 1.0, 1.0))

        if outline:
            pr.draw_triangle_lines(a, b, c, pr.BLACK)
            pr.draw_triangle_lines(c, b, d, pr.BLACK)

    pr.draw_line(580, 0, 580, pr.get_screen_height(), (218, 218, 218, 255))
    pr.draw_rectangle(580, 0, pr.get_screen_width(), pr.get_screen_height(), (232, 232, 232, 255))

    # Draw GUI controls
    _, segments = gui.slider_bar((640, 40, 120, 20), "Segments", f"{segments:.0f}", segments, 6.0, 60.0)
    _, outline = gui.check_box((640, 70, 20, 20), "Outline", outline)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
