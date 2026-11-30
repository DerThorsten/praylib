"""raylib [shapes] example - lines drawing

Ported from raylib/examples/shapes/shapes_lines_drawing.c (original by Robin (@RobinsAviary), zlib license).
"""
import praylib as pr
from praylib import raymath as rm

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - lines drawing")

# Hint text that shows before you click the screen
start_text = True

# The mouse's position on the previous frame
mouse_position_previous = pr.get_mouse_position()

# The canvas to draw lines on
canvas = pr.load_render_texture(SCREEN_WIDTH, SCREEN_HEIGHT)

# The line's thickness
line_thickness = 8.0
# The lines hue (in HSV, from 0-360)
line_hue = 0.0

# Clear the canvas to the background color
pr.begin_texture_mode(canvas)
pr.clear_background(pr.RAYWHITE)
pr.end_texture_mode()

pr.set_target_fps(60)


def frame(dt):
    global start_text, mouse_position_previous, line_thickness, line_hue

    # Update
    # Disable the hint text once the user clicks
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and start_text:
        start_text = False

    # Clear the canvas when the user middle-clicks
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_MIDDLE):
        pr.begin_texture_mode(canvas)
        pr.clear_background(pr.RAYWHITE)
        pr.end_texture_mode()

    # Store whether the left and right buttons are down
    left_button_down = pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT)
    right_button_down = pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT)

    mouse_position = pr.get_mouse_position()

    if left_button_down or right_button_down:
        if left_button_down:
            # Increase the hue value by the distance our cursor has moved since the last frame (divided by 3)
            line_hue += rm.vector2_distance(mouse_position_previous, mouse_position) / 3.0

            # While the hue is >=360, subtract it to bring it down into the range 0-360
            # This is more visually accurate than resetting to zero
            while line_hue >= 360.0:
                line_hue -= 360.0

            # Create the final color
            draw_color = pr.color_from_hsv(line_hue, 1.0, 1.0)
        else:
            draw_color = pr.RAYWHITE  # Use the background color as an "eraser"

        # Draw the line onto the canvas
        pr.begin_texture_mode(canvas)
        # Circles act as "caps", smoothing corners
        pr.draw_circle_v(mouse_position_previous, line_thickness / 2.0, draw_color)
        pr.draw_circle_v(mouse_position, line_thickness / 2.0, draw_color)
        pr.draw_line_ex(mouse_position_previous, mouse_position, line_thickness, draw_color)
        pr.end_texture_mode()

    # Update line thickness based on mousewheel
    line_thickness += pr.get_mouse_wheel_move()
    line_thickness = rm.clamp(line_thickness, 1.0, 500.0)

    # Update mouse's previous position
    mouse_position_previous = mouse_position

    # Draw
    pr.begin_drawing()

    # Draw the render texture to the screen, flipped vertically to make it appear top-side up
    pr.draw_texture_rec(canvas.texture, (0.0, 0.0, canvas.texture.width, -canvas.texture.height), (0, 0), pr.WHITE)

    # Draw the preview circle
    if not left_button_down:
        pr.draw_circle_lines_v(mouse_position, line_thickness / 2.0, pr.Color(127, 127, 127, 127))

    # Draw the hint text
    if start_text:
        pr.draw_text("try clicking and dragging!", 275, 215, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
