"""raylib [shapes] example - dashed line

Ported from raylib/examples/shapes/shapes_dashed_line.c (original by Luís Almeida (@luis605), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - dashed line")

# Line Properties
line_start_position = pr.Vector2(20.0, 50.0)
line_end_position = pr.Vector2(780.0, 400.0)
dash_length = 25.0
blank_length = 15.0

# Color selection
line_colors = [pr.RED, pr.ORANGE, pr.GOLD, pr.GREEN, pr.BLUE, pr.VIOLET, pr.PINK, pr.BLACK]
color_index = 0

pr.set_target_fps(60)


def frame(dt):
    global line_end_position, dash_length, blank_length, color_index

    # Update
    line_end_position = pr.get_mouse_position()  # Line endpoint follows the mouse

    # Change Dash Length (UP/DOWN arrows)
    if pr.is_key_down(pr.KEY_UP):
        dash_length += 1.0
    if pr.is_key_down(pr.KEY_DOWN) and dash_length > 1.0:
        dash_length -= 1.0

    # Change Space Length (LEFT/RIGHT arrows)
    if pr.is_key_down(pr.KEY_RIGHT):
        blank_length += 1.0
    if pr.is_key_down(pr.KEY_LEFT) and blank_length > 1.0:
        blank_length -= 1.0

    # Cycle through colors ('C' key)
    if pr.is_key_pressed(pr.KEY_C):
        color_index = (color_index + 1) % len(line_colors)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw the dashed line with the current properties
    pr.draw_line_dashed(line_start_position, line_end_position, int(dash_length), int(blank_length), line_colors[color_index])

    # Draw UI and Instructions
    pr.draw_rectangle(5, 5, 265, 95, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(5, 5, 265, 95, pr.BLUE)

    pr.draw_text("CONTROLS:", 15, 15, 10, pr.BLACK)
    pr.draw_text("UP/DOWN: Change Dash Length", 15, 35, 10, pr.BLACK)
    pr.draw_text("LEFT/RIGHT: Change Space Length", 15, 55, 10, pr.BLACK)
    pr.draw_text("C: Cycle Color", 15, 75, 10, pr.BLACK)

    pr.draw_text(f"Dash: {dash_length:.0f} | Space: {blank_length:.0f}", 15, 115, 10, pr.DARKGRAY)

    pr.draw_fps(SCREEN_WIDTH - 80, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
