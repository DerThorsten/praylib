"""raylib [shaders] example - texture waves

Ported from raylib/examples/shaders/shaders_texture_waves.c (original by Anata, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - texture waves")

# Load texture texture to apply shaders
texture = pr.load_texture(str(RESOURCES / "space.png"))

# Load shader and setup location points and values
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/wave.fs"))

seconds_loc = pr.get_shader_location(shader, "seconds")

# Shader uniform values that can be updated at any time
uniforms = {
    "freqX": 25.0,
    "freqY": 25.0,
    "ampX": 5.0,
    "ampY": 5.0,
    "speedX": 8.0,
    "speedY": 8.0,
}

screen_size = (pr.get_screen_width(), pr.get_screen_height())
pr.set_shader_value(shader, pr.get_shader_location(shader, "size"), screen_size, pr.SHADER_UNIFORM_VEC2)
for name, value in uniforms.items():
    pr.set_shader_value(shader, pr.get_shader_location(shader, name), value, pr.SHADER_UNIFORM_FLOAT)

seconds = 0.0

pr.set_target_fps(60)


def frame(dt):
    global seconds
    seconds += pr.get_frame_time()

    pr.set_shader_value(shader, seconds_loc, seconds, pr.SHADER_UNIFORM_FLOAT)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_shader_mode(shader)
    pr.draw_texture(texture, 0, 0, pr.WHITE)
    pr.draw_texture(texture, texture.width, 0, pr.WHITE)
    pr.end_shader_mode()

    pr.end_drawing()


pr.set_main_loop_callback(frame)
