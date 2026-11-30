"""raylib [shapes] example - splines drawing

Ported from raylib/examples/shapes/shapes_splines_drawing.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr
from praylib import gui

MAX_SPLINE_POINTS = 32

# Spline types
SPLINE_LINEAR, SPLINE_BASIS, SPLINE_CATMULLROM, SPLINE_BEZIER = range(4)

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - splines drawing")

points = [pr.Vector2(50, 400), pr.Vector2(160, 220), pr.Vector2(340, 380), pr.Vector2(520, 60), pr.Vector2(710, 260)]


def control_point(i):
    """Cubic Bezier control points [start, end] of the segment points[i] -> points[i + 1]."""
    return [pr.Vector2(points[i].x + 50, points[i].y), pr.Vector2(points[i + 1].x - 50, points[i + 1].y)]


control = [control_point(i) for i in range(len(points) - 1)]

selected_point = -1
focused_point = -1
selected_control_point = None  # (segment index, 0: start / 1: end)
focused_control_point = None

# Spline config variables
spline_thickness = 8.0
spline_type_active = SPLINE_LINEAR
spline_type_edit_mode = False
spline_helpers_active = True

pr.set_target_fps(60)


def frame(dt):
    global selected_point, focused_point, selected_control_point, focused_control_point
    global spline_thickness, spline_type_active, spline_type_edit_mode, spline_helpers_active

    mouse = pr.get_mouse_position()

    # Spline points creation logic (at the end of spline)
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT) and len(points) < MAX_SPLINE_POINTS:
        points.append(mouse)
        control.append(control_point(len(points) - 2))

    # Spline point focus and selection logic
    if selected_point == -1 and (spline_type_active != SPLINE_BEZIER or selected_control_point is None):
        focused_point = -1
        for i, p in enumerate(points):
            if pr.check_collision_point_circle(mouse, p, 8.0):
                focused_point = i
                break
        if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
            selected_point = focused_point

    # Spline point movement logic
    if selected_point >= 0:
        points[selected_point] = mouse
        if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
            selected_point = -1

    # Cubic Bezier spline control points logic
    if spline_type_active == SPLINE_BEZIER and focused_point == -1:
        # Spline control point focus and selection logic
        if selected_control_point is None:
            focused_control_point = None
            for i, (start, end) in enumerate(control):
                if pr.check_collision_point_circle(mouse, start, 6.0):
                    focused_control_point = (i, 0)
                    break
                elif pr.check_collision_point_circle(mouse, end, 6.0):
                    focused_control_point = (i, 1)
                    break
            if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
                selected_control_point = focused_control_point

        # Spline control point movement logic
        if selected_control_point is not None:
            i, k = selected_control_point
            control[i][k] = mouse
            if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
                selected_control_point = None

    # Spline selection logic
    for key, spline_type in zip((pr.KEY_ONE, pr.KEY_TWO, pr.KEY_THREE, pr.KEY_FOUR), range(4)):
        if pr.is_key_pressed(key):
            spline_type_active = spline_type
            break

    # Clear selection when changing to a spline without control points
    if pr.is_key_pressed(pr.KEY_ONE) or pr.is_key_pressed(pr.KEY_TWO) or pr.is_key_pressed(pr.KEY_THREE):
        selected_control_point = None

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if spline_type_active == SPLINE_LINEAR:
        pr.draw_spline_linear(points, spline_thickness, pr.RED)
    elif spline_type_active == SPLINE_BASIS:
        pr.draw_spline_basis(points, spline_thickness, pr.RED)
    elif spline_type_active == SPLINE_CATMULLROM:
        pr.draw_spline_catmull_rom(points, spline_thickness, pr.RED)
    elif spline_type_active == SPLINE_BEZIER:
        # Cubic-bezier spline: the 2 control points of every segment interleaved with its start and end
        points_interleaved = []
        for p, (start, end) in zip(points, control):
            points_interleaved += [p, start, end]
        points_interleaved.append(points[-1])

        pr.draw_spline_bezier_cubic(points_interleaved, spline_thickness, pr.RED)

        # Draw spline control points
        for i, (start, end) in enumerate(control):
            pr.draw_circle_v(start, 6, pr.GOLD)
            pr.draw_circle_v(end, 6, pr.GOLD)
            if focused_control_point == (i, 0):
                pr.draw_circle_v(start, 8, pr.GREEN)
            elif focused_control_point == (i, 1):
                pr.draw_circle_v(end, 8, pr.GREEN)
            pr.draw_line_ex(points[i], start, 1.0, pr.LIGHTGRAY)
            pr.draw_line_ex(points[i + 1], end, 1.0, pr.LIGHTGRAY)

            # Draw spline control lines
            pr.draw_line_v(points[i], start, pr.GRAY)
            pr.draw_line_v(end, points[i + 1], pr.GRAY)

    if spline_helpers_active:
        # Draw spline point helpers
        for i, p in enumerate(points):
            focused = focused_point == i
            pr.draw_circle_lines_v(p, 12.0 if focused else 8.0, pr.BLUE if focused else pr.DARKBLUE)
            if spline_type_active not in (SPLINE_LINEAR, SPLINE_BEZIER) and i < len(points) - 1:
                pr.draw_line_v(p, points[i + 1], pr.GRAY)

            pr.draw_text(f"[{p.x:.0f}, {p.y:.0f}]", int(p.x), int(p.y) + 10, 10, pr.BLACK)

    # Check all possible UI states that require controls lock
    if spline_type_edit_mode or selected_point != -1 or selected_control_point is not None:
        gui.lock()

    # Draw spline config
    gui.label((12, 62, 140, 24), f"Spline thickness: {int(spline_thickness)}")
    _, spline_thickness = gui.slider_bar((12, 60 + 24, 140, 16), None, None, spline_thickness, 1.0, 40.0)

    _, spline_helpers_active = gui.check_box((12, 110, 20, 20), "Show point helpers", spline_helpers_active)

    if spline_type_edit_mode:
        gui.unlock()

    gui.label((12, 10, 140, 24), "Spline type:")
    result, spline_type_active = gui.dropdown_box((12, 8 + 24, 140, 28), "LINEAR;BSPLINE;CATMULLROM;BEZIER",
                                                  spline_type_active, spline_type_edit_mode)
    if result:
        spline_type_edit_mode = not spline_type_edit_mode

    gui.unlock()

    pr.end_drawing()


pr.set_main_loop_callback(frame)
