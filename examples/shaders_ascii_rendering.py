"""raylib [shaders] example - ascii rendering

Ported from raylib/examples/shaders/shaders_ascii_rendering.c (original by Maicon Santana, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - ascii rendering")

# Texture to test static drawing
fudesumi = pr.load_texture(str(RESOURCES / "fudesumi.png"))
# Texture to test moving drawing
raysan = pr.load_texture(str(RESOURCES / "raysan.png"))

# Load shader to be used on postprocessing
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/ascii.fs"))

# These locations are used to send data to the GPU
resolution_loc = pr.get_shader_location(shader, "resolution")
font_size_loc = pr.get_shader_location(shader, "fontSize")

# Set the character size for the ASCII effect (fontsize should be 9 or more)
font_size = 9.0

# Send the updated values to the shader
pr.set_shader_value(shader, resolution_loc, (SCREEN_WIDTH, SCREEN_HEIGHT), pr.SHADER_UNIFORM_VEC2)

circle_pos = pr.Vector2(40.0, SCREEN_HEIGHT * 0.5)
circle_speed = 1.0

# RenderTexture to apply the postprocessing later
target = pr.load_render_texture(SCREEN_WIDTH, SCREEN_HEIGHT)

pr.set_target_fps(60)


def frame(dt):
    global circle_speed, font_size
    circle_pos.x += circle_speed
    if circle_pos.x > 200.0 or circle_pos.x < 40.0:
        circle_speed *= -1  # Revert speed

    if pr.is_key_pressed(pr.KEY_LEFT) and font_size > 9.0:
        font_size -= 1  # Reduce fontSize
    if pr.is_key_pressed(pr.KEY_RIGHT) and font_size < 15.0:
        font_size += 1  # Increase fontSize

    # Set fontsize for the shader
    pr.set_shader_value(shader, font_size_loc, font_size, pr.SHADER_UNIFORM_FLOAT)

    pr.begin_texture_mode(target)
    pr.clear_background(pr.WHITE)
    # Draw scene in our render texture
    pr.draw_texture(fudesumi, 500, -30, pr.WHITE)
    pr.draw_texture_v(raysan, circle_pos, pr.WHITE)
    pr.end_texture_mode()

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_shader_mode(shader)
    # Draw the scene texture (that we rendered earlier) to the screen
    # The shader will process every pixel of this texture
    pr.draw_texture_rec(target.texture, (0, 0, target.texture.width, -target.texture.height), (0, 0), pr.WHITE)
    pr.end_shader_mode()

    pr.draw_rectangle(0, 0, SCREEN_WIDTH, 40, pr.BLACK)
    pr.draw_text(f"Ascii effect - FontSize:{font_size:2.0f} - [Left] -1 [Right] +1 ", 120, 10, 20, pr.LIGHTGRAY)
    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
