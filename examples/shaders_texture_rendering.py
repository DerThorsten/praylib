"""raylib [shaders] example - texture rendering

Ported from raylib/examples/shaders/shaders_texture_rendering.c (original by Michał Ciesielski, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - texture rendering")

im_blank = pr.gen_image_color(1024, 1024, pr.BLANK)
texture = pr.load_texture_from_image(im_blank)  # Load blank texture to fill on shader
pr.unload_image(im_blank)

shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/cubes_panning.fs"))

time_loc = pr.get_shader_location(shader, "uTime")
pr.set_shader_value(shader, time_loc, 0.0, pr.SHADER_UNIFORM_FLOAT)

pr.set_target_fps(60)


def frame(dt):
    pr.set_shader_value(shader, time_loc, pr.get_time(), pr.SHADER_UNIFORM_FLOAT)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_shader_mode(shader)  # Enable our custom shader for next shapes/textures drawings
    pr.draw_texture(texture, 0, 0, pr.WHITE)  # Drawing BLANK texture, all rendering magic happens on shader
    pr.end_shader_mode()  # Disable our custom shader, return to default shader

    pr.draw_text("BACKGROUND is PAINTED and ANIMATED on SHADER!", 10, 10, 20, pr.MAROON)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
