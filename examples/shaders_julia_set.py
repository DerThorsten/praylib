"""raylib [shaders] example - julia set

Ported from raylib/examples/shaders/shaders_julia_set.c (original by Josh Colclough and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"

# A few good julia sets
POINTS_OF_INTEREST = [
    (-0.348827, 0.607167),
    (-0.786268, 0.169728),
    (-0.8, 0.156),
    (0.285, 0.0),
    (-0.835, -0.2321),
    (-0.70176, -0.3842),
]
NUMBER_KEYS = [pr.KEY_ONE, pr.KEY_TWO, pr.KEY_THREE, pr.KEY_FOUR, pr.KEY_FIVE, pr.KEY_SIX]

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
ZOOM_SPEED = 1.01
OFFSET_SPEED_MUL = 2.0
STARTING_ZOOM = 0.75

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - julia set")

# Load julia set shader (None for the vertex shader: the default one)
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/julia_set.fs"))

# Create a RenderTexture2D to be used for render to texture
target = pr.load_render_texture(pr.get_screen_width(), pr.get_screen_height())

c = list(POINTS_OF_INTEREST[0])  # c constant to use in z^2 + c
offset = [0.0, 0.0]
zoom = STARTING_ZOOM

c_loc = pr.get_shader_location(shader, "c")
zoom_loc = pr.get_shader_location(shader, "zoom")
offset_loc = pr.get_shader_location(shader, "offset")

pr.set_shader_value(shader, c_loc, c, pr.SHADER_UNIFORM_VEC2)
pr.set_shader_value(shader, zoom_loc, zoom, pr.SHADER_UNIFORM_FLOAT)
pr.set_shader_value(shader, offset_loc, offset, pr.SHADER_UNIFORM_VEC2)

increment_speed = 0  # Multiplier of speed to change c value
show_controls = True

pr.set_target_fps(60)


def frame(dt):
    global c, zoom, offset, increment_speed, show_controls

    # Press [1 - 6] to reset c to a point of interest
    for key, point in zip(NUMBER_KEYS, POINTS_OF_INTEREST):
        if pr.is_key_pressed(key):
            c = list(point)
            pr.set_shader_value(shader, c_loc, c, pr.SHADER_UNIFORM_VEC2)
            break

    # If "R" is pressed, reset zoom and offset
    if pr.is_key_pressed(pr.KEY_R):
        zoom = STARTING_ZOOM
        offset = [0.0, 0.0]
        pr.set_shader_value(shader, zoom_loc, zoom, pr.SHADER_UNIFORM_FLOAT)
        pr.set_shader_value(shader, offset_loc, offset, pr.SHADER_UNIFORM_VEC2)

    if pr.is_key_pressed(pr.KEY_SPACE):
        increment_speed = 0  # Pause animation (c change)
    if pr.is_key_pressed(pr.KEY_F1):
        show_controls = not show_controls

    if pr.is_key_pressed(pr.KEY_RIGHT):
        increment_speed += 1
    elif pr.is_key_pressed(pr.KEY_LEFT):
        increment_speed -= 1

    # If either left or right button is pressed, zoom in/out
    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) or pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
        zoom *= ZOOM_SPEED if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) else 1.0 / ZOOM_SPEED

        mouse_pos = pr.get_mouse_position()
        # Move towards the mouse, magnitude adjusted by the current zoom
        velocity_x = (mouse_pos.x / SCREEN_WIDTH - 0.5) * OFFSET_SPEED_MUL / zoom
        velocity_y = (mouse_pos.y / SCREEN_HEIGHT - 0.5) * OFFSET_SPEED_MUL / zoom

        offset[0] += pr.get_frame_time() * velocity_x
        offset[1] += pr.get_frame_time() * velocity_y

        pr.set_shader_value(shader, zoom_loc, zoom, pr.SHADER_UNIFORM_FLOAT)
        pr.set_shader_value(shader, offset_loc, offset, pr.SHADER_UNIFORM_VEC2)

    # Increment c value with time
    dc = pr.get_frame_time() * increment_speed * 0.0005
    c[0] += dc
    c[1] += dc
    pr.set_shader_value(shader, c_loc, c, pr.SHADER_UNIFORM_VEC2)

    # Using a render texture to draw Julia set
    pr.begin_texture_mode(target)
    pr.clear_background(pr.BLACK)
    pr.draw_rectangle(0, 0, pr.get_screen_width(), pr.get_screen_height(), pr.BLACK)
    pr.end_texture_mode()

    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    # Draw the saved texture with the julia set shader (Y flip is done in the shader)
    pr.begin_shader_mode(shader)
    pr.draw_texture_ex(target.texture, (0.0, 0.0), 0.0, 1.0, pr.WHITE)
    pr.end_shader_mode()

    if show_controls:
        pr.draw_text("Press Mouse buttons right/left to zoom in/out and move", 10, 15, 10, pr.RAYWHITE)
        pr.draw_text("Press KEY_F1 to toggle these controls", 10, 30, 10, pr.RAYWHITE)
        pr.draw_text("Press KEYS [1 - 6] to change point of interest", 10, 45, 10, pr.RAYWHITE)
        pr.draw_text("Press KEY_LEFT | KEY_RIGHT to change speed", 10, 60, 10, pr.RAYWHITE)
        pr.draw_text("Press KEY_SPACE to stop movement animation", 10, 75, 10, pr.RAYWHITE)
        pr.draw_text("Press KEY_R to recenter the camera", 10, 90, 10, pr.RAYWHITE)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
