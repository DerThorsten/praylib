"""raylib [shaders] example - mandelbrot set

Ported from raylib/examples/shaders/shaders_mandelbrot_set.c (original by Jordi Santonja, zlib license).
"""
import math
from pathlib import Path

import praylib as pr

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"

# A few good interesting places: (offset x, offset y, zoom)
POINTS_OF_INTEREST = [
    (-1.76826775, -0.00422996283, 28435.9238),
    (0.322004497, -0.0357099883, 56499.7266),
    (-0.748880744, -0.0562955774, 9237.59082),
    (-1.78385007, -0.0156200649, 14599.5283),
    (-0.0985441282, -0.924688697, 26259.8535),
    (0.317785531, -0.0322612226, 29297.9258),
]
NUMBER_KEYS = [pr.KEY_ONE, pr.KEY_TWO, pr.KEY_THREE, pr.KEY_FOUR, pr.KEY_FIVE, pr.KEY_SIX]

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
ZOOM_SPEED = 1.01
OFFSET_SPEED_MUL = 2.0
STARTING_ZOOM = 0.6
STARTING_OFFSET = (-0.5, 0.0)

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - mandelbrot set")

# Load mandelbrot set shader (None for the vertex shader: the default one)
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/mandelbrot_set.fs"))

# Create a RenderTexture2D to be used for render to texture
target = pr.load_render_texture(pr.get_screen_width(), pr.get_screen_height())

offset = list(STARTING_OFFSET)
zoom = STARTING_ZOOM
# The maximum number of iterations is adapted to the zoom (UP/DOWN keys change the multiplier)
if pr.is_web():
    max_iterations, max_iterations_multiplier = 43, 22.0
else:
    max_iterations, max_iterations_multiplier = 333, 166.5

zoom_loc = pr.get_shader_location(shader, "zoom")
offset_loc = pr.get_shader_location(shader, "offset")
max_iterations_loc = pr.get_shader_location(shader, "maxIterations")

pr.set_shader_value(shader, zoom_loc, zoom, pr.SHADER_UNIFORM_FLOAT)
pr.set_shader_value(shader, offset_loc, offset, pr.SHADER_UNIFORM_VEC2)
pr.set_shader_value(shader, max_iterations_loc, max_iterations, pr.SHADER_UNIFORM_INT)

show_controls = True

pr.set_target_fps(60)


def frame(dt):
    global offset, zoom, max_iterations, max_iterations_multiplier, show_controls
    update_shader = False

    # Press [1 - 6] to go to a point of interest
    for key, (x, y, z) in zip(NUMBER_KEYS, POINTS_OF_INTEREST):
        if pr.is_key_pressed(key):
            offset = [x, y]
            zoom = z
            update_shader = True
            break

    # If "R" is pressed, reset zoom and offset
    if pr.is_key_pressed(pr.KEY_R):
        offset = list(STARTING_OFFSET)
        zoom = STARTING_ZOOM
        update_shader = True

    if pr.is_key_pressed(pr.KEY_F1):
        show_controls = not show_controls

    # Change number of max iterations with UP and DOWN keys
    if pr.is_key_pressed(pr.KEY_UP):
        max_iterations_multiplier *= 1.4
        update_shader = True
    elif pr.is_key_pressed(pr.KEY_DOWN):
        max_iterations_multiplier /= 1.4
        update_shader = True

    # If either left or right button is pressed, zoom in/out
    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) or pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
        zoom *= ZOOM_SPEED if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) else 1.0 / ZOOM_SPEED

        mouse_pos = pr.get_mouse_position()
        velocity_x = (mouse_pos.x / SCREEN_WIDTH - 0.5) * OFFSET_SPEED_MUL / zoom
        velocity_y = (mouse_pos.y / SCREEN_HEIGHT - 0.5) * OFFSET_SPEED_MUL / zoom

        offset[0] += pr.get_frame_time() * velocity_x
        offset[1] += pr.get_frame_time() * velocity_y
        update_shader = True

    if update_shader:
        # As we zoom in, increase the number of max iterations (approximate formula)
        max_iterations = int(math.sqrt(2.0 * math.sqrt(abs(1.0 - math.sqrt(37.5 * zoom)))) * max_iterations_multiplier)

        pr.set_shader_value(shader, zoom_loc, zoom, pr.SHADER_UNIFORM_FLOAT)
        pr.set_shader_value(shader, offset_loc, offset, pr.SHADER_UNIFORM_VEC2)
        pr.set_shader_value(shader, max_iterations_loc, max_iterations, pr.SHADER_UNIFORM_INT)

    # Using a render texture to draw Mandelbrot set
    pr.begin_texture_mode(target)
    pr.clear_background(pr.BLACK)
    pr.draw_rectangle(0, 0, pr.get_screen_width(), pr.get_screen_height(), pr.BLACK)
    pr.end_texture_mode()

    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    # Draw the saved texture with the mandelbrot shader (Y flip is done in the shader)
    pr.begin_shader_mode(shader)
    pr.draw_texture_ex(target.texture, (0.0, 0.0), 0.0, 1.0, pr.WHITE)
    pr.end_shader_mode()

    if show_controls:
        pr.draw_text("Press Mouse buttons right/left to zoom in/out and move", 10, 15, 10, pr.RAYWHITE)
        pr.draw_text("Press F1 to toggle these controls", 10, 30, 10, pr.RAYWHITE)
        pr.draw_text("Press [1 - 6] to change point of interest", 10, 45, 10, pr.RAYWHITE)
        pr.draw_text("Press UP | DOWN to change number of iterations", 10, 60, 10, pr.RAYWHITE)
        pr.draw_text("Press R to recenter the camera", 10, 75, 10, pr.RAYWHITE)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
