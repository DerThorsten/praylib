"""raylib [shapes] example - rectangle advanced

Ported from raylib/examples/shapes/shapes_rectangle_advanced.c (original by Everton Jr. (@evertonse), zlib license).
"""
import math

import praylib as pr
from praylib import rlgl



def draw_rectangle_rounded_gradient_h(rec, roundness_left, roundness_right, segments, left, right):
    """Draw rectangle with rounded edges and horizontal gradient, with options to choose side of roundness
    NOTE: Adapted from both 'DrawRectangleRounded()' and 'DrawRectangleGradientH()' raylib [rshapes] implementations"""
    x, y, w, h = rec

    # Neither side is rounded
    if (roundness_left <= 0.0 and roundness_right <= 0.0) or w < 1 or h < 1:
        pr.draw_rectangle_gradient_ex(rec, left, left, right, right)
        return

    roundness_left = min(roundness_left, 1.0)
    roundness_right = min(roundness_right, 1.0)

    # Calculate corner radius both from right and left
    rec_size = min(w, h)
    radius_left = max(rec_size * roundness_left / 2, 0.0)
    radius_right = max(rec_size * roundness_right / 2, 0.0)

    if radius_right <= 0.0 and radius_left <= 0.0:
        return

    step_length = 90.0 / segments

    #       P0____________________P1
    #       /|                    |\
    #      /1|          2         |3\
    #  P7 /__|____________________|__\ P2
    #    |   |P8                P9|   |
    #    | 8 |          9         | 4 |
    #    | __|____________________|__ |
    #  P6 \  |P11              P10|  / P3
    #      \7|          6         |5/
    #       \|____________________|/
    #       P5                    P4
    point = [
        (x + radius_left, y), (x + w - radius_right, y), (x + w, y + radius_right),            # P0, P1, P2
        (x + w, y + h - radius_right), (x + w - radius_right, y + h),                          # P3, P4
        (x + radius_left, y + h), (x, y + h - radius_left), (x, y + radius_left),              # P5, P6, P7
        (x + radius_left, y + radius_left), (x + w - radius_right, y + radius_right),          # P8, P9
        (x + w - radius_right, y + h - radius_right), (x + radius_left, y + h - radius_left),  # P10, P11
    ]

    centers = [point[8], point[9], point[10], point[11]]
    angles = [180.0, 270.0, 0.0, 90.0]

    def color(c):
        rlgl.color4ub(c.r, c.g, c.b, c.a)

    def vertex(i):
        rlgl.vertex2f(*point[i])

    # Here we use the 'Diagram' to guide ourselves to which point receives what color
    # By choosing the color correctly associated with a point the gradient effect
    # will naturally come from OpenGL interpolation (thinking in triangles)
    rlgl.begin(rlgl.RL_TRIANGLES)

    # Draw all of the 4 corners: [1] Upper Left, [3] Upper Right, [5] Lower Right, [7] Lower Left
    corner_style = [(left, radius_left), (right, radius_right), (right, radius_right), (left, radius_left)]
    for k in range(4):
        col, radius = corner_style[k]
        angle = angles[k]
        cx, cy = centers[k]
        for _ in range(segments):
            color(col)
            rlgl.vertex2f(cx, cy)
            a1 = pr.DEG2RAD * (angle + step_length)
            a0 = pr.DEG2RAD * angle
            rlgl.vertex2f(cx + math.cos(a1) * radius, cy + math.sin(a1) * radius)
            rlgl.vertex2f(cx + math.cos(a0) * radius, cy + math.sin(a0) * radius)
            angle += step_length

    # [2] Upper Rectangle
    color(left); vertex(0); vertex(8)
    color(right); vertex(9); vertex(1)
    color(left); vertex(0)
    color(right); vertex(9)

    # [4] Right Rectangle
    color(right); vertex(9); vertex(10); vertex(3); vertex(2); vertex(9); vertex(3)

    # [6] Bottom Rectangle
    color(left); vertex(11); vertex(5)
    color(right); vertex(4); vertex(10)
    color(left); vertex(11)
    color(right); vertex(4)

    # [8] Left Rectangle
    color(left); vertex(7); vertex(6); vertex(11); vertex(8); vertex(7); vertex(11)

    # [9] Middle Rectangle
    color(left); vertex(8); vertex(11)
    color(right); vertex(10); vertex(9)
    color(left); vertex(8)
    color(right); vertex(10)

    rlgl.end()


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - rectangle advanced")
pr.set_target_fps(60)


def frame(dt):
    # Update rectangle bounds
    width, height = pr.get_screen_width() / 2.0, pr.get_screen_height() / 6.0
    rec = pr.Rectangle(pr.get_screen_width() / 2.0 - width / 2,
                       pr.get_screen_height() / 2.0 - 5 * (height / 2),
                       width, height)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw all rectangles with different roundness for each side and different gradients
    styles = [
        (0.8, 0.8, pr.BLUE, pr.RED),
        (0.5, 1.0, pr.RED, pr.PINK),
        (1.0, 0.5, pr.RED, pr.BLUE),
        (0.0, 1.0, pr.BLUE, pr.BLACK),
        (1.0, 0.0, pr.BLUE, pr.PINK),
    ]
    for roundness_left, roundness_right, left, right in styles:
        draw_rectangle_rounded_gradient_h(rec, roundness_left, roundness_right, 36, left, right)
        rec.y += rec.height + 1

    pr.end_drawing()


pr.set_main_loop_callback(frame)
