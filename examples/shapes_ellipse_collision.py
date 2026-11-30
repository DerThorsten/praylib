"""raylib [shapes] example - ellipse collision

Ported from raylib/examples/shapes/shapes_ellipse_collision.c (original by Ziya (@Monjaris), zlib license).
"""
import math

import praylib as pr


def check_collision_point_ellipse(point, center, rx, ry):
    """Check if point is inside ellipse"""
    dx = (point.x - center.x) / rx
    dy = (point.y - center.y) / ry
    return dx * dx + dy * dy <= 1.0


def check_collision_ellipses(c1, rx1, ry1, c2, rx2, ry2):
    """Check if two ellipses collide
    Uses radial boundary distance in the direction between centers - scales correctly with radii"""
    dx = c2.x - c1.x
    dy = c2.y - c1.y
    dist = math.sqrt(dx * dx + dy * dy)

    # Ellipses are on top of each other
    if dist == 0.0:
        return True

    theta = math.atan2(dy, dx)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    # Radial distance from center to ellipse boundary in direction theta
    # r(theta) = (rx * ry) / sqrt((ry*cos)^2 + (rx*sin)^2)
    r1 = (rx1 * ry1) / math.sqrt((ry1 * cos_t) ** 2 + (rx1 * sin_t) ** 2)
    r2 = (rx2 * ry2) / math.sqrt((ry2 * cos_t) ** 2 + (rx2 * sin_t) ** 2)

    return dist <= r1 + r2


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - ellipse collision")
pr.set_target_fps(60)

ellipse_a_center = pr.Vector2(SCREEN_WIDTH / 4, SCREEN_HEIGHT / 2)
ELLIPSE_A_RX, ELLIPSE_A_RY = 120.0, 70.0

ellipse_b_center = pr.Vector2(SCREEN_WIDTH * 3 / 4, SCREEN_HEIGHT / 2)
ELLIPSE_B_RX, ELLIPSE_B_RY = 90.0, 140.0

# 0 = controlling A, 1 = controlling B
controlled = 0


def frame(dt):
    global ellipse_a_center, ellipse_b_center, controlled

    # Update
    if pr.is_key_pressed(pr.KEY_A):
        controlled = 0
    if pr.is_key_pressed(pr.KEY_B):
        controlled = 1

    if controlled == 0:
        ellipse_a_center = pr.get_mouse_position()
    else:
        ellipse_b_center = pr.get_mouse_position()

    ellipses_collide = check_collision_ellipses(ellipse_a_center, ELLIPSE_A_RX, ELLIPSE_A_RY,
                                                ellipse_b_center, ELLIPSE_B_RX, ELLIPSE_B_RY)

    mouse_in_a = check_collision_point_ellipse(pr.get_mouse_position(), ellipse_a_center, ELLIPSE_A_RX, ELLIPSE_A_RY)
    mouse_in_b = check_collision_point_ellipse(pr.get_mouse_position(), ellipse_b_center, ELLIPSE_B_RX, ELLIPSE_B_RY)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    ax, ay = int(ellipse_a_center.x), int(ellipse_a_center.y)
    bx, by = int(ellipse_b_center.x), int(ellipse_b_center.y)
    pr.draw_ellipse(ax, ay, ELLIPSE_A_RX, ELLIPSE_A_RY, pr.RED if ellipses_collide else pr.BLUE)
    pr.draw_ellipse(bx, by, ELLIPSE_B_RX, ELLIPSE_B_RY, pr.RED if ellipses_collide else pr.GREEN)

    pr.draw_ellipse_lines(ax, ay, ELLIPSE_A_RX, ELLIPSE_A_RY, pr.WHITE)
    pr.draw_ellipse_lines(bx, by, ELLIPSE_B_RX, ELLIPSE_B_RY, pr.WHITE)

    pr.draw_circle_v(ellipse_a_center, 4, pr.WHITE)
    pr.draw_circle_v(ellipse_b_center, 4, pr.WHITE)

    if ellipses_collide:
        pr.draw_text("ELLIPSES COLLIDE", SCREEN_WIDTH // 2 - 120, 40, 28, pr.RED)
    else:
        pr.draw_text("NO COLLISION", SCREEN_WIDTH // 2 - 80, 40, 28, pr.DARKGRAY)

    pr.draw_text("Controlling: A" if controlled == 0 else "Controlling: B", 20, SCREEN_HEIGHT - 40, 20, pr.YELLOW)

    if mouse_in_a and controlled != 0:
        pr.draw_text("Mouse inside ellipse A", 20, SCREEN_HEIGHT - 70, 20, pr.BLUE)
    if mouse_in_b and controlled != 1:
        pr.draw_text("Mouse inside ellipse B", 20, SCREEN_HEIGHT - 70, 20, pr.GREEN)

    pr.draw_text("Press [A] or [B] to switch control", 20, 20, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
