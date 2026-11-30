"""raylib [shapes] example - vector angle

Ported from raylib/examples/shapes/shapes_vector_angle.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr
from praylib import raymath as rm

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - vector angle")

v0 = pr.Vector2(SCREEN_WIDTH / 2.0, SCREEN_HEIGHT / 2.0)
v1 = v0 + pr.Vector2(100.0, 80.0)
v2 = pr.Vector2(0, 0)   # Updated with mouse position

angle = 0.0             # Angle in degrees
angle_mode = 0          # 0-Vector2Angle(), 1-Vector2LineAngle()

pr.set_target_fps(60)


def frame(dt):
    global v1, v2, angle, angle_mode

    # Update
    start_angle = 0.0
    if angle_mode == 0:
        start_angle = -rm.vector2_line_angle(v0, v1) * pr.RAD2DEG

    v2 = pr.get_mouse_position()

    if pr.is_key_pressed(pr.KEY_SPACE):
        angle_mode = 1 - angle_mode

    if angle_mode == 0 and pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
        v1 = pr.get_mouse_position()

    if angle_mode == 0:
        # Calculate angle between two vectors, considering a common origin (v0)
        v1_normal = rm.vector2_normalize(v1 - v0)
        v2_normal = rm.vector2_normalize(v2 - v0)
        angle = rm.vector2_angle(v1_normal, v2_normal) * pr.RAD2DEG
    else:
        # Calculate angle defined by a two vectors line, in reference to horizontal line
        angle = rm.vector2_line_angle(v0, v2) * pr.RAD2DEG

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if angle_mode == 0:
        pr.draw_text("MODE 0: Angle between V1 and V2", 10, 10, 20, pr.BLACK)
        pr.draw_text("Right Click to Move V2", 10, 30, 20, pr.DARKGRAY)

        pr.draw_line_ex(v0, v1, 2.0, pr.BLACK)
        pr.draw_line_ex(v0, v2, 2.0, pr.RED)

        pr.draw_circle_sector(v0, 40.0, start_angle, start_angle + angle, 32, pr.fade(pr.GREEN, 0.6))
    else:
        pr.draw_text("MODE 1: Angle formed by line V1 to V2", 10, 10, 20, pr.BLACK)

        pr.draw_line(0, SCREEN_HEIGHT // 2, SCREEN_WIDTH, SCREEN_HEIGHT // 2, pr.LIGHTGRAY)
        pr.draw_line_ex(v0, v2, 2.0, pr.RED)

        pr.draw_circle_sector(v0, 40.0, start_angle, start_angle - angle, 32, pr.fade(pr.GREEN, 0.6))

    pr.draw_text("v0", int(v0.x), int(v0.y), 10, pr.DARKGRAY)

    # If the line from v0 to v1 would overlap the text, move it's position up 10
    if angle_mode == 0 and (v0 - v1).y > 0.0:
        pr.draw_text("v1", int(v1.x), int(v1.y) - 10, 10, pr.DARKGRAY)
    if angle_mode == 0 and (v0 - v1).y < 0.0:
        pr.draw_text("v1", int(v1.x), int(v1.y), 10, pr.DARKGRAY)

    # If angle mode 1, use v1 to emphasize the horizontal line
    if angle_mode == 1:
        pr.draw_text("v1", int(v0.x) + 40, int(v0.y), 10, pr.DARKGRAY)

    # position adjusted by -10 so it isn't hidden by cursor
    pr.draw_text("v2", int(v2.x) - 10, int(v2.y) - 10, 10, pr.DARKGRAY)

    pr.draw_text("Press SPACE to change MODE", 460, 10, 20, pr.DARKGRAY)
    pr.draw_text(f"ANGLE: {angle:2.2f}", 10, 70, 20, pr.LIME)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
