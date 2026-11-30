"""raylib [shapes] example - lines bezier

Ported from raylib/examples/shapes/shapes_lines_bezier.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - lines bezier")

start_point = pr.Vector2(30, 30)
end_point = pr.Vector2(SCREEN_WIDTH - 30, SCREEN_HEIGHT - 30)
move_start_point = False
move_end_point = False

pr.set_target_fps(60)


def frame(dt):
    global start_point, end_point, move_start_point, move_end_point

    # Update
    mouse = pr.get_mouse_position()

    if pr.check_collision_point_circle(mouse, start_point, 10.0) and pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
        move_start_point = True
    elif pr.check_collision_point_circle(mouse, end_point, 10.0) and pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
        move_end_point = True

    if move_start_point:
        start_point = mouse
        if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
            move_start_point = False

    if move_end_point:
        end_point = mouse
        if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
            move_end_point = False

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("MOVE START-END POINTS WITH MOUSE", 15, 20, 20, pr.GRAY)

    # Draw line Cubic Bezier, in-out interpolation (easing), no control points
    pr.draw_line_bezier(start_point, end_point, 4.0, pr.BLUE)

    # Draw start-end spline circles with some details
    pr.draw_circle_v(start_point, 14.0 if pr.check_collision_point_circle(mouse, start_point, 10.0) else 8.0,
                     pr.RED if move_start_point else pr.BLUE)
    pr.draw_circle_v(end_point, 14.0 if pr.check_collision_point_circle(mouse, end_point, 10.0) else 8.0,
                     pr.RED if move_end_point else pr.BLUE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
