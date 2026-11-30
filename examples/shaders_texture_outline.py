"""raylib [shaders] example - texture outline

Ported from raylib/examples/shaders/shaders_texture_outline.c (original by Serenity Skiff, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - texture outline")

texture = pr.load_texture(str(RESOURCES / "fudesumi.png"))

shdr_outline = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/outline.fs"))

outline_size = 2.0
outline_color = (1.0, 0.0, 0.0, 1.0)  # Normalized RED color
texture_size = (texture.width, texture.height)

# Get shader locations
outline_size_loc = pr.get_shader_location(shdr_outline, "outlineSize")
outline_color_loc = pr.get_shader_location(shdr_outline, "outlineColor")
texture_size_loc = pr.get_shader_location(shdr_outline, "textureSize")

# Set shader values (they can be changed later)
pr.set_shader_value(shdr_outline, outline_size_loc, outline_size, pr.SHADER_UNIFORM_FLOAT)
pr.set_shader_value(shdr_outline, outline_color_loc, outline_color, pr.SHADER_UNIFORM_VEC4)
pr.set_shader_value(shdr_outline, texture_size_loc, texture_size, pr.SHADER_UNIFORM_VEC2)

pr.set_target_fps(60)


def frame(dt):
    global outline_size
    outline_size += pr.get_mouse_wheel_move()
    if outline_size < 1.0:
        outline_size = 1.0

    pr.set_shader_value(shdr_outline, outline_size_loc, outline_size, pr.SHADER_UNIFORM_FLOAT)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_shader_mode(shdr_outline)
    pr.draw_texture(texture, pr.get_screen_width() // 2 - texture.width // 2, -30, pr.WHITE)
    pr.end_shader_mode()

    pr.draw_text("Shader-based\ntexture\noutline", 10, 10, 20, pr.GRAY)
    pr.draw_text("Scroll mouse wheel to\nchange outline size", 10, 72, 20, pr.GRAY)
    pr.draw_text(f"Outline size: {int(outline_size)} px", 10, 120, 20, pr.MAROON)

    pr.draw_fps(710, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
