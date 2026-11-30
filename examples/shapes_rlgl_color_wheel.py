"""raylib [shapes] example - rlgl color wheel

Ported from raylib/examples/shapes/shapes_rlgl_color_wheel.c (original by Robin (@RobinsAviary), zlib license).
"""
import math

import praylib as pr
from praylib import gui, rlgl
from praylib import raymath as rm

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# The minimum/maximum points the circle can have
POINTS_MIN = 3
POINTS_MAX = 256

# The current number of points and the radius of the circle
triangle_count = 64
point_scale = 150.0

# Slider value, literally maps to value in HSV
value = 1.0

# The center of the screen
center = pr.Vector2(SCREEN_WIDTH / 2.0, SCREEN_HEIGHT / 2.0)
# The location of the color wheel
circle_position = pr.Vector2(center.x, center.y)

# The currently selected color
color = pr.Color(255, 255, 255, 255)

# Indicates if the slider is being clicked
slider_clicked = False

# Indicates if the current color going to be updated, as well as the handle position
setting_color = False

# How the color wheel will be rendered
render_type = rlgl.RL_TRIANGLES

# Enable anti-aliasing
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - rlgl color wheel")

pr.set_target_fps(60)


def wheel_angle():
    """Angle (0..1) of the handle around the wheel"""
    return (rm.vector2_angle((0.0, -point_scale), center - circle_position) / pr.PI + 1.0) / 2.0


def on_wheel(angle):
    return center + pr.Vector2(math.sin(angle * pr.PI * 2.0) * point_scale, -math.cos(angle * pr.PI * 2.0) * point_scale)


def frame(dt):
    global triangle_count, point_scale, value, circle_position, color
    global slider_clicked, setting_color, render_type

    # Update
    wheel = round(pr.get_mouse_wheel_move())
    triangle_count = int(rm.clamp(triangle_count + wheel, POINTS_MIN, POINTS_MAX))

    slider_rectangle = pr.Rectangle(42.0, 16.0 + 64.0 + 45.0, 64.0, 16.0)
    mouse_position = pr.get_mouse_position()

    # Checks if the user is hovering over the value slider
    slider_hover = pr.check_collision_point_rec(mouse_position, slider_rectangle)

    # Copy color as hex
    if pr.is_key_down(pr.KEY_LEFT_CONTROL) and pr.is_key_down(pr.KEY_C):
        if pr.is_key_pressed(pr.KEY_C):
            pr.set_clipboard_text(f"#{color.r:02X}{color.g:02X}{color.b:02X}")

    # Scale up the color wheel, adjusting the handle visually
    if pr.is_key_down(pr.KEY_UP):
        point_scale *= 1.025
        if point_scale > SCREEN_HEIGHT / 2.0:
            point_scale = SCREEN_HEIGHT / 2.0
        else:
            circle_position = (circle_position - center) * 1.025 + center

    # Scale down the wheel, adjusting the handle visually
    if pr.is_key_down(pr.KEY_DOWN):
        point_scale *= 0.975
        if point_scale < 32.0:
            point_scale = 32.0
        else:
            circle_position = (circle_position - center) * 0.975 + center

        distance = rm.vector2_distance(center, circle_position) / point_scale
        if distance > 1.0:
            circle_position = on_wheel(wheel_angle())

    # Checks if the user clicked on the color wheel
    if (pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT)
            and rm.vector2_distance(pr.get_mouse_position(), center) <= point_scale + 10.0):
        setting_color = True

    # Update flag when mouse button is released
    if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
        setting_color = False

    # Check if the user clicked/released the slider for the color's value
    if slider_hover and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        slider_clicked = True

    if slider_clicked and pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
        slider_clicked = False

    # Update render mode accordingly
    if pr.is_key_pressed(pr.KEY_SPACE):
        render_type = rlgl.RL_LINES
    if pr.is_key_released(pr.KEY_SPACE):
        render_type = rlgl.RL_TRIANGLES

    # If the slider or the wheel was clicked, update the current color
    if setting_color or slider_clicked:
        if setting_color:
            circle_position = pr.get_mouse_position()

        distance = rm.vector2_distance(center, circle_position) / point_scale

        angle = wheel_angle()
        if setting_color and distance > 1.0:
            circle_position = on_wheel(angle)

        angle360 = angle * 360.0
        value_actual = rm.clamp(distance, 0.0, 1.0)
        grey = int(value * 255.0)
        color = pr.color_lerp((grey, grey, grey, 255), pr.color_from_hsv(angle360, value_actual, 1.0), value_actual)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Begin rendering color wheel
    rlgl.begin(render_type)
    angle_offset = (pr.PI * 2.0) / triangle_count
    for i in range(triangle_count):
        angle = angle_offset * i
        angle_offset_calculated = (i + 1) * angle_offset

        position = center + pr.Vector2(math.sin(angle), -math.cos(angle)) * point_scale
        position2 = center + pr.Vector2(math.sin(angle_offset_calculated), -math.cos(angle_offset_calculated)) * point_scale

        angle_non_radian = (angle / (2.0 * pr.PI)) * 360.0
        angle_non_radian_offset = (angle_offset / (2.0 * pr.PI)) * 360.0

        current_color = pr.color_from_hsv(angle_non_radian, 1.0, 1.0)
        offset_color = pr.color_from_hsv(angle_non_radian + angle_non_radian_offset, 1.0, 1.0)

        # Input vertices differently depending on mode
        if render_type == rlgl.RL_TRIANGLES:
            # RL_TRIANGLES expects three vertices per triangle
            rlgl.color4ub(*current_color)
            rlgl.vertex2f(position.x, position.y)
            rlgl.color4f(value, value, value, 1.0)
            rlgl.vertex2f(center.x, center.y)
            rlgl.color4ub(*offset_color)
            rlgl.vertex2f(position2.x, position2.y)
        else:
            # RL_LINES expects two vertices per line
            rlgl.color4ub(*current_color)
            rlgl.vertex2f(position.x, position.y)
            rlgl.color4ub(*pr.WHITE)
            rlgl.vertex2f(center.x, center.y)

            rlgl.vertex2f(center.x, center.y)
            rlgl.color4ub(*offset_color)
            rlgl.vertex2f(position2.x, position2.y)

            rlgl.vertex2f(position2.x, position2.y)
            rlgl.color4ub(*current_color)
            rlgl.vertex2f(position.x, position.y)
    rlgl.end()

    # Make the handle slightly more visible overtop darker colors
    handle_color = pr.BLACK
    if rm.vector2_distance(center, circle_position) / point_scale <= 0.5 and value <= 0.5:
        handle_color = pr.DARKGRAY

    # Draw the color handle
    pr.draw_circle_lines_v(circle_position, 4.0, handle_color)

    # Draw the color in a preview, with a darkened outline.
    pr.draw_rectangle_v((8.0, 8.0), (64.0, 64.0), color)
    pr.draw_rectangle_lines_ex((8.0, 8.0, 64.0, 64.0), 2.0, pr.color_lerp(color, pr.BLACK, 0.5))

    # Draw current color as hex and decimal
    r, g, b = color.r, color.g, color.b
    pr.draw_text(f"#{r:02X}{g:02X}{b:02X}\n({r}, {g}, {b})", 8, 8 + 64 + 8, 20, pr.DARKGRAY)

    # Update the visuals for the copying text
    copy_color = pr.DARKGRAY
    offset = 0
    if pr.is_key_down(pr.KEY_LEFT_CONTROL) and pr.is_key_down(pr.KEY_C):
        copy_color = pr.DARKGREEN
        offset = 4

    # Draw the copying text
    pr.draw_text("press ctrl+c to copy!", 8, 425 - offset, 20, copy_color)

    # Display the number of rendered triangles
    pr.draw_text(f"triangle count: {triangle_count}", 8, 395, 20, pr.DARKGRAY)

    # Slider to change color's value
    _, value = gui.slider_bar(slider_rectangle, "value: ", "", value, 0.0, 1.0)

    # Draw FPS next to outlined color preview
    pr.draw_fps(64 + 16, 8)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
