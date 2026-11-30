"""raylib [shapes] example - rlgl triangle

Ported from raylib/examples/shapes/shapes_rlgl_triangle.c (original by Robin (@RobinsAviary), zlib license).
"""
import praylib as pr
from praylib import rlgl

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - rlgl triangle")

# Starting postions and rendered triangle positions
STARTING_POSITIONS = [(400.0, 150.0), (300.0, 300.0), (500.0, 300.0)]
triangle_positions = [pr.Vector2(x, y) for x, y in STARTING_POSITIONS]

# Currently selected vertex, -1 means none
triangle_index = -1
lines_mode = False
HANDLE_RADIUS = 8.0

pr.set_target_fps(60)


def frame(dt):
    global triangle_positions, triangle_index, lines_mode

    # Update
    if pr.is_key_pressed(pr.KEY_SPACE):
        lines_mode = not lines_mode

    # Check selected vertex
    for i in range(3):
        # If the mouse is within the handle circle
        if (pr.check_collision_point_circle(pr.get_mouse_position(), triangle_positions[i], HANDLE_RADIUS)
                and pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT)):
            triangle_index = i
            break

    # If the user has selected a vertex, offset it by the mouse's delta this frame
    if triangle_index != -1:
        position = triangle_positions[triangle_index]
        mouse_delta = pr.get_mouse_delta()
        position.x += mouse_delta.x
        position.y += mouse_delta.y

    # Reset index on release
    if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
        triangle_index = -1

    # Enable/disable backface culling (2-sided triangles, slower to render)
    if pr.is_key_pressed(pr.KEY_LEFT):
        rlgl.enable_backface_culling()
    if pr.is_key_pressed(pr.KEY_RIGHT):
        rlgl.disable_backface_culling()

    # Reset triangle vertices to starting positions and reset backface culling
    if pr.is_key_pressed(pr.KEY_R):
        triangle_positions = [pr.Vector2(x, y) for x, y in STARTING_POSITIONS]
        rlgl.enable_backface_culling()

    p0, p1, p2 = triangle_positions

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if lines_mode:
        # Draw triangle with lines
        rlgl.begin(rlgl.RL_LINES)
        # Three lines, six points
        # Define color for next vertex
        rlgl.color4ub(255, 0, 0, 255)
        # Define vertex
        rlgl.vertex2f(p0.x, p0.y)
        rlgl.color4ub(0, 255, 0, 255)
        rlgl.vertex2f(p1.x, p1.y)

        rlgl.color4ub(0, 255, 0, 255)
        rlgl.vertex2f(p1.x, p1.y)
        rlgl.color4ub(0, 0, 255, 255)
        rlgl.vertex2f(p2.x, p2.y)

        rlgl.color4ub(0, 0, 255, 255)
        rlgl.vertex2f(p2.x, p2.y)
        rlgl.color4ub(255, 0, 0, 255)
        rlgl.vertex2f(p0.x, p0.y)
        rlgl.end()
    else:
        # Draw triangle as a triangle
        rlgl.begin(rlgl.RL_TRIANGLES)
        # One triangle, three points
        rlgl.color4ub(255, 0, 0, 255)
        rlgl.vertex2f(p0.x, p0.y)
        rlgl.color4ub(0, 255, 0, 255)
        rlgl.vertex2f(p1.x, p1.y)
        rlgl.color4ub(0, 0, 255, 255)
        rlgl.vertex2f(p2.x, p2.y)
        rlgl.end()

    # Render the vertex handles, reacting to mouse movement/input
    for i, position in enumerate(triangle_positions):
        # Draw handle fill focused by mouse
        if pr.check_collision_point_circle(pr.get_mouse_position(), position, HANDLE_RADIUS):
            pr.draw_circle_v(position, HANDLE_RADIUS, pr.color_alpha(pr.DARKGRAY, 0.5))

        # Draw handle fill selected
        if i == triangle_index:
            pr.draw_circle_v(position, HANDLE_RADIUS, pr.DARKGRAY)

        # Draw handle outline
        pr.draw_circle_lines_v(position, HANDLE_RADIUS, pr.BLACK)

    # Draw controls
    pr.draw_text("SPACE: Toggle lines mode", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text("LEFT-RIGHT: Toggle backface culling", 10, 40, 20, pr.DARKGRAY)
    pr.draw_text("MOUSE: Click and drag vertex points", 10, 70, 20, pr.DARKGRAY)
    pr.draw_text("R: Reset triangle to start positions", 10, 100, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
