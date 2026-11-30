"""raylib [shaders] example - hot reloading

Ported from raylib/examples/shaders/shaders_hot_reloading.c (original by Ramon Santamaria, zlib license).

Edit resources/shaders/shaders/glsl330/reload.fs while it runs (natively; in the
browser the file never changes, so it never reloads).
"""
import time
from pathlib import Path

import praylib as pr
from praylib import rlgl

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - hot reloading")

frag_shader_file_name = str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/reload.fs")
frag_shader_file_mod_time = pr.get_file_mod_time(frag_shader_file_name)

resolution = (SCREEN_WIDTH, SCREEN_HEIGHT)


def load_reload_shader():
    """Load the shader (None: the internal default vertex shader) and its uniform locations"""
    shader = pr.load_shader(None, frag_shader_file_name)
    locs = {name: pr.get_shader_location(shader, name) for name in ("resolution", "mouse", "time")}
    return shader, locs


shader, locs = load_reload_shader()
pr.set_shader_value(shader, locs["resolution"], resolution, pr.SHADER_UNIFORM_VEC2)

total_time = 0.0
shader_auto_reloading = False

pr.set_target_fps(60)


def frame(dt):
    global total_time, shader_auto_reloading, shader, locs, frag_shader_file_mod_time
    total_time += pr.get_frame_time()
    mouse = pr.get_mouse_position()

    # Set shader required uniform values
    pr.set_shader_value(shader, locs["time"], total_time, pr.SHADER_UNIFORM_FLOAT)
    pr.set_shader_value(shader, locs["mouse"], mouse, pr.SHADER_UNIFORM_VEC2)

    # Hot shader reloading
    if shader_auto_reloading or pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        current_frag_shader_mod_time = pr.get_file_mod_time(frag_shader_file_name)

        # Check if shader file has been modified
        if current_frag_shader_mod_time != frag_shader_file_mod_time:
            # Try reloading updated shader
            updated_shader, updated_locs = load_reload_shader()

            if updated_shader.id != rlgl.get_shader_id_default():  # It was correctly loaded
                pr.unload_shader(shader)
                shader, locs = updated_shader, updated_locs

                # Reset required uniforms
                pr.set_shader_value(shader, locs["resolution"], resolution, pr.SHADER_UNIFORM_VEC2)

            frag_shader_file_mod_time = current_frag_shader_mod_time

    if pr.is_key_pressed(pr.KEY_A):
        shader_auto_reloading = not shader_auto_reloading

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # We only draw a white full-screen rectangle, frame is generated in shader
    pr.begin_shader_mode(shader)
    pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, pr.WHITE)
    pr.end_shader_mode()

    pr.draw_text(f"PRESS [A] to TOGGLE SHADER AUTOLOADING: {'AUTO' if shader_auto_reloading else 'MANUAL'}",
                 10, 10, 10, pr.RED if shader_auto_reloading else pr.BLACK)
    if not shader_auto_reloading:
        pr.draw_text("MOUSE CLICK to SHADER RE-LOADING", 10, 30, 10, pr.BLACK)

    pr.draw_text(f"Shader last modification: {time.asctime(time.localtime(frag_shader_file_mod_time))}",
                 10, 430, 10, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
