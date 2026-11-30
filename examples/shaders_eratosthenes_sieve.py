"""raylib [shaders] example - eratosthenes sieve

Ported from raylib/examples/shaders/shaders_eratosthenes_sieve.c (original by ProfJski, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - eratosthenes sieve")

target = pr.load_render_texture(SCREEN_WIDTH, SCREEN_HEIGHT)

# Load Eratosthenes shader
# NOTE: None for the vertex shader forces usage of internal default vertex shader
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/eratosthenes.fs"))

pr.set_target_fps(60)


def frame(dt):
    # Nothing to update, everything is happening in the shader

    pr.begin_texture_mode(target)  # Enable drawing to texture
    pr.clear_background(pr.BLACK)  # Clear the render texture

    # Draw a rectangle in shader mode to be used as shader canvas
    # NOTE: Rectangle uses font white character texture coordinates,
    # so shader can not be applied here directly because input vertexTexCoord
    # do not represent full screen coordinates (space where want to apply shader)
    pr.draw_rectangle(0, 0, pr.get_screen_width(), pr.get_screen_height(), pr.BLACK)
    pr.end_texture_mode()  # End drawing to texture (now we have a blank texture available for the shader)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)  # Clear screen background

    pr.begin_shader_mode(shader)
    # NOTE: Render texture must be y-flipped due to default OpenGL coordinates (left-bottom)
    pr.draw_texture_rec(target.texture, (0, 0, target.texture.width, -target.texture.height), (0.0, 0.0), pr.WHITE)
    pr.end_shader_mode()
    pr.end_drawing()


pr.set_main_loop_callback(frame)
