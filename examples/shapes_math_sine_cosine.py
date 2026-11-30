"""raylib [shapes] example - math sine cosine

Ported from raylib/examples/shapes/shapes_math_sine_cosine.c (original by Jopestpe (@jopestpe), zlib license).
"""
import math

import praylib as pr
from praylib import gui
from praylib import raymath as rm

# Wave points for sine/cosine visualization
WAVE_POINTS = 36

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - math sine cosine")

center = pr.Vector2(SCREEN_WIDTH / 2.0 - 30.0, SCREEN_HEIGHT / 2.0)
start = pr.Rectangle(20.0, SCREEN_HEIGHT - 120.0, 200.0, 100.0)
radius = 130.0
angle = 0.0
pause = False

sine_points = []
cos_points = []
for i in range(WAVE_POINTS):
    t = i / (WAVE_POINTS - 1)
    current_angle = t * 360.0 * pr.DEG2RAD
    sine_points.append((start.x + t * start.width, start.y + start.height / 2.0 - math.sin(current_angle) * (start.height / 2.0)))
    cos_points.append((start.x + t * start.width, start.y + start.height / 2.0 - math.cos(current_angle) * (start.height / 2.0)))

pr.set_target_fps(60)


def frame(dt):
    global angle, pause

    # Update
    angle_rad = angle * pr.DEG2RAD
    cos_rad = math.cos(angle_rad)
    sin_rad = math.sin(angle_rad)

    point = pr.Vector2(center.x + cos_rad * radius, center.y - sin_rad * radius)
    limit_min = pr.Vector2(center.x - radius, center.y - radius)
    limit_max = pr.Vector2(center.x + radius, center.y + radius)

    complementary = 90.0 - angle
    supplementary = 180.0 - angle
    explementary = 360.0 - angle

    tangent = rm.clamp(math.tan(angle_rad), -10.0, 10.0)
    cotangent = rm.clamp(1.0 / tangent, -radius, radius) if abs(tangent) > 0.001 else 0.0
    tangent_point = pr.Vector2(center.x + radius, center.y - tangent * radius)
    cotangent_point = pr.Vector2(center.x + cotangent * radius, center.y - radius)

    angle = rm.wrap(angle + (0.0 if pause else 1.0), 0.0, 360.0)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Cotangent (orange)
    pr.draw_line_ex((center.x, limit_min.y), (cotangent_point.x, limit_min.y), 2.0, pr.ORANGE)
    pr.draw_line_dashed(center, cotangent_point, 10, 4, pr.ORANGE)

    # Side background
    pr.draw_line(580, 0, 580, pr.get_screen_height(), pr.Color(218, 218, 218, 255))
    pr.draw_rectangle(580, 0, pr.get_screen_width(), pr.get_screen_height(), pr.Color(232, 232, 232, 255))

    # Base circle and axes
    pr.draw_circle_lines_v(center, radius, pr.GRAY)
    pr.draw_line_ex((center.x, limit_min.y), (center.x, limit_max.y), 1.0, pr.GRAY)
    pr.draw_line_ex((limit_min.x, center.y), (limit_max.x, center.y), 1.0, pr.GRAY)

    # Wave graph axes
    sx, sy, sw, sh = start
    pr.draw_line_ex((sx, sy), (sx, sy + sh), 2.0, pr.GRAY)
    pr.draw_line_ex((sx + sw, sy), (sx + sw, sy + sh), 2.0, pr.GRAY)
    pr.draw_line_ex((sx, sy + sh / 2), (sx + sw, sy + sh / 2), 2.0, pr.GRAY)

    # Wave graph axis labels
    pr.draw_text("1", int(sx) - 8, int(sy), 6, pr.GRAY)
    pr.draw_text("0", int(sx) - 8, int(sy) + int(sh) // 2 - 6, 6, pr.GRAY)
    pr.draw_text("-1", int(sx) - 12, int(sy) + int(sh) - 8, 6, pr.GRAY)
    pr.draw_text("0", int(sx) - 2, int(sy) + int(sh) + 4, 6, pr.GRAY)
    pr.draw_text("360", int(sx) + int(sw) - 8, int(sy) + int(sh) + 4, 6, pr.GRAY)

    # Sine (red - vertical)
    pr.draw_line_ex(center, (center.x, point.y), 2.0, pr.RED)
    pr.draw_line_dashed((point.x, center.y), point, 10, 4, pr.RED)
    pr.draw_text(f"Sine {sin_rad:.2f}", 640, 190, 6, pr.RED)
    pr.draw_circle_v((sx + (angle / 360.0) * sw, sy + ((-sin_rad + 1) * sh / 2.0)), 4.0, pr.RED)
    pr.draw_spline_linear(sine_points, 1.0, pr.RED)

    # Cosine (blue - horizontal)
    pr.draw_line_ex(center, (point.x, center.y), 2.0, pr.BLUE)
    pr.draw_line_dashed((center.x, point.y), point, 10, 4, pr.BLUE)
    pr.draw_text(f"Cosine {cos_rad:.2f}", 640, 210, 6, pr.BLUE)
    pr.draw_circle_v((sx + (angle / 360.0) * sw, sy + ((-cos_rad + 1) * sh / 2.0)), 4.0, pr.BLUE)
    pr.draw_spline_linear(cos_points, 1.0, pr.BLUE)

    # Tangent (purple)
    pr.draw_line_ex((limit_max.x, center.y), (limit_max.x, tangent_point.y), 2.0, pr.PURPLE)
    pr.draw_line_dashed(center, tangent_point, 10, 4, pr.PURPLE)
    pr.draw_text(f"Tangent {tangent:.2f}", 640, 230, 6, pr.PURPLE)

    # Cotangent (orange)
    pr.draw_text(f"Cotangent {cotangent:.2f}", 640, 250, 6, pr.ORANGE)

    # Complementary angle (beige)
    pr.draw_circle_sector_lines(center, radius * 0.6, -angle, -90.0, 36, pr.BEIGE)
    pr.draw_text(f"Complementary  {complementary:.0f}°", 640, 150, 6, pr.BEIGE)

    # Supplementary angle (darkblue)
    pr.draw_circle_sector_lines(center, radius * 0.5, -angle, -180.0, 36, pr.DARKBLUE)
    pr.draw_text(f"Supplementary  {supplementary:.0f}°", 640, 130, 6, pr.DARKBLUE)

    # Explementary angle (pink)
    pr.draw_circle_sector_lines(center, radius * 0.4, -angle, -360.0, 36, pr.PINK)
    pr.draw_text(f"Explementary  {explementary:.0f}°", 640, 170, 6, pr.PINK)

    # Current angle - arc (lime), radius (black), endpoint (black)
    pr.draw_circle_sector_lines(center, radius * 0.7, -angle, 0.0, 36, pr.LIME)
    pr.draw_line_ex(center, point, 2.0, pr.BLACK)
    pr.draw_circle_v(point, 4.0, pr.BLACK)

    # Draw GUI controls
    gui.set_style(gui.LABEL, gui.TEXT_COLOR_NORMAL, pr.color_to_int(pr.GRAY))
    _, pause = gui.toggle((640, 70, 120, 20), "Pause", pause)
    gui.set_style(gui.LABEL, gui.TEXT_COLOR_NORMAL, pr.color_to_int(pr.LIME))
    _, angle = gui.slider_bar((640, 40, 120, 20), "Angle", f"{angle:.0f}°", angle, 0.0, 360.0)

    # Angle values panel
    gui.group_box((620, 110, 140, 170), "Angle Values")

    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
