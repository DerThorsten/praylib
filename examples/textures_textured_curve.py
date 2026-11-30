"""raylib [textures] example - textured curve

Ported from raylib/examples/textures/textures_textured_curve.c
(original by Jeffery Myers and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import raymath as rm
from praylib import rlgl

RESOURCES = Path(__file__).parent / "resources" / "textures"

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_VSYNC_HINT | pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - textured curve")

# Load the road texture
tex_road = pr.load_texture(str(RESOURCES / "road.png"))
pr.set_texture_filter(tex_road, pr.TEXTURE_FILTER_BILINEAR)

show_curve = False
curve_width = 50.0
curve_segments = 24

# Setup the curve: start position, start tangent, end position, end tangent
START, START_TANGENT, END, END_TANGENT = range(4)
curve = [pr.Vector2(80, 100), pr.Vector2(100, 300), pr.Vector2(700, 350), pr.Vector2(600, 100)]
curve_selected_point = None  # Index into curve

pr.set_target_fps(60)


def draw_textured_curve():
    """Draw textured curve using Spline Cubic Bezier"""
    step = 1.0 / curve_segments
    start, start_tangent, end, end_tangent = curve

    previous = start
    previous_tangent = None  # We can't compute a tangent for the first point: reuse the first segment's
    previous_v = 0.0

    for i in range(1, curve_segments + 1):
        t = step * i

        a = (1 - t) ** 3
        b = 3 * (1 - t) ** 2 * t
        c = 3 * (1 - t) * t ** 2
        d = t ** 3

        # Compute the endpoint for this segment
        current = start * a + start_tangent * b + end_tangent * c + end * d

        # Vector from previous to current
        delta = current - previous

        # The right hand normal to the delta vector
        normal = rm.vector2_normalize(pr.Vector2(-delta.y, delta.x))

        # The v texture coordinate of the segment (add up the length of all the segments so far)
        v = previous_v + delta.length() / (tex_road.height * 2)

        # Make sure the start point has a normal
        if previous_tangent is None:
            previous_tangent = normal

        # Extend out the normals from the previous and current points to get the quad for this segment
        prev_pos_normal = previous + previous_tangent * curve_width
        prev_neg_normal = previous - previous_tangent * curve_width

        current_pos_normal = current + normal * curve_width
        current_neg_normal = current - normal * curve_width

        # Draw the segment as a quad
        rlgl.set_texture(tex_road.id)
        rlgl.begin(rlgl.RL_QUADS)
        rlgl.color4ub(255, 255, 255, 255)
        rlgl.normal3f(0, 0, 1)

        rlgl.tex_coord2f(0, previous_v)
        rlgl.vertex2f(prev_neg_normal.x, prev_neg_normal.y)

        rlgl.tex_coord2f(1, previous_v)
        rlgl.vertex2f(prev_pos_normal.x, prev_pos_normal.y)

        rlgl.tex_coord2f(1, v)
        rlgl.vertex2f(current_pos_normal.x, current_pos_normal.y)

        rlgl.tex_coord2f(0, v)
        rlgl.vertex2f(current_neg_normal.x, current_neg_normal.y)
        rlgl.end()

        # The current step is the start of the next step
        previous = current
        previous_tangent = normal
        previous_v = v


def frame(dt):
    global show_curve, curve_width, curve_segments, curve_selected_point

    # Curve config options
    if pr.is_key_pressed(pr.KEY_SPACE):
        show_curve = not show_curve
    if pr.is_key_pressed(pr.KEY_EQUAL):
        curve_width += 2
    if pr.is_key_pressed(pr.KEY_MINUS):
        curve_width -= 2
    curve_width = max(curve_width, 2)

    # Update segments
    if pr.is_key_pressed(pr.KEY_LEFT):
        curve_segments -= 2
    if pr.is_key_pressed(pr.KEY_RIGHT):
        curve_segments += 2
    curve_segments = max(curve_segments, 2)

    # Update curve logic
    # If the mouse is not down, we are not editing the curve so clear the selection
    if not pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
        curve_selected_point = None

    # If a point was selected, move it
    if curve_selected_point is not None:
        curve[curve_selected_point] = curve[curve_selected_point] + pr.get_mouse_delta()

    # The mouse is down, and nothing was selected, so see if anything was picked
    mouse = pr.get_mouse_position()
    for i, point in enumerate(curve):
        if pr.check_collision_point_circle(mouse, point, 6):
            curve_selected_point = i
            break

    start, start_tangent, end, end_tangent = curve

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    draw_textured_curve()  # Draw a textured Spline Cubic Bezier

    # Draw spline for reference
    if show_curve:
        pr.draw_spline_segment_bezier_cubic(start, end, start_tangent, end_tangent, 2, pr.BLUE)

    # Draw the various control points and highlight where the mouse is
    pr.draw_line_v(start, start_tangent, pr.SKYBLUE)
    pr.draw_line_v(start_tangent, end_tangent, pr.fade(pr.LIGHTGRAY, 0.4))
    pr.draw_line_v(end, end_tangent, pr.PURPLE)

    for point, color in zip(curve, (pr.RED, pr.MAROON, pr.GREEN, pr.DARKGREEN)):
        if pr.check_collision_point_circle(mouse, point, 6):
            pr.draw_circle_v(point, 7, pr.YELLOW)
        pr.draw_circle_v(point, 5, color)

    # Draw usage info
    pr.draw_text("Drag points to move curve, press SPACE to show/hide base curve", 10, 10, 10, pr.DARKGRAY)
    pr.draw_text(f"Curve width: {curve_width:2.0f} (Use + and - to adjust)", 10, 30, 10, pr.DARKGRAY)
    pr.draw_text(f"Curve segments: {curve_segments} (Use LEFT and RIGHT to adjust)", 10, 50, 10, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
