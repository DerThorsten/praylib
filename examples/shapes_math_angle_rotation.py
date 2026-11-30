"""raylib [shapes] example - math angle rotation

Ported from raylib/examples/shapes/shapes_math_angle_rotation.c (original by Kris (@krispy-snacc), zlib license).
"""
import math

import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 720, 400
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - math angle rotation")
pr.set_target_fps(60)

center = pr.Vector2(SCREEN_WIDTH / 2.0, SCREEN_HEIGHT / 2.0)
LINE_LENGTH = 150.0

# Predefined angles for fixed lines, with their colors
angles = [(0, pr.GREEN), (30, pr.ORANGE), (60, pr.BLUE), (90, pr.MAGENTA)]

total_angle = 0.0  # Animated rotation angle


def frame(dt):
    global total_angle

    # Update
    total_angle += 1.0  # degrees per frame
    if total_angle >= 360.0:
        total_angle -= 360.0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.WHITE)

    pr.draw_text("Fixed angles + rotating line", 10, 10, 20, pr.LIGHTGRAY)

    # Draw fixed-angle lines with colorful gradient
    for angle, col in angles:
        rad = angle * pr.DEG2RAD
        end = (center.x + math.cos(rad) * LINE_LENGTH, center.y + math.sin(rad) * LINE_LENGTH)
        pr.draw_line_ex(center, end, 5.0, col)

        # Draw angle label slightly offset along the line
        text_x = center.x + math.cos(rad) * (LINE_LENGTH + 20)
        text_y = center.y + math.sin(rad) * (LINE_LENGTH + 20)
        pr.draw_text(f"{angle}°", int(text_x), int(text_y), 20, col)

    # Draw animated rotating line with changing color
    anim_rad = total_angle * pr.DEG2RAD
    anim_end = (center.x + math.cos(anim_rad) * LINE_LENGTH, center.y + math.sin(anim_rad) * LINE_LENGTH)

    # Cycle through HSV colors for animated line
    anim_col = pr.color_from_hsv(math.fmod(total_angle, 360.0), 0.8, 0.9)
    pr.draw_line_ex(center, anim_end, 5.0, anim_col)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
