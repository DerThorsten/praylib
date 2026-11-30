"""raylib [shaders] example - raymarching rendering

Ported from raylib/examples/shaders/shaders_raymarching_rendering.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

if not pr.is_web():  # in the browser a resizable canvas grows to fill the page
    pr.set_config_flags(pr.FLAG_WINDOW_RESIZABLE)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - raymarching rendering")

camera = pr.Camera3D(
    position=(2.5, 2.5, 3.0),
    target=(0.0, 0.0, 0.7),
    up=(0.0, 1.0, 0.0),
    fovy=65.0,
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load raymarching shader (None for the vertex shader: the default one)
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/raymarching.fs"))

view_eye_loc = pr.get_shader_location(shader, "viewEye")
view_center_loc = pr.get_shader_location(shader, "viewCenter")
run_time_loc = pr.get_shader_location(shader, "runTime")
resolution_loc = pr.get_shader_location(shader, "resolution")

pr.set_shader_value(shader, resolution_loc, (SCREEN_WIDTH, SCREEN_HEIGHT), pr.SHADER_UNIFORM_VEC2)

run_time = 0.0

pr.disable_cursor()  # Limit cursor to relative movement inside the window (browser: after a click)
pr.set_target_fps(60)


def frame(dt):
    global run_time
    pr.update_camera(camera, pr.CAMERA_FIRST_PERSON)

    run_time += pr.get_frame_time()

    pr.set_shader_value(shader, view_eye_loc, camera.position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, view_center_loc, camera.target, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, run_time_loc, run_time, pr.SHADER_UNIFORM_FLOAT)

    # Check if screen is resized
    if pr.is_window_resized():
        resolution = (pr.get_screen_width(), pr.get_screen_height())
        pr.set_shader_value(shader, resolution_loc, resolution, pr.SHADER_UNIFORM_VEC2)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Only a white full-screen rectangle: the frame is generated in the shader
    pr.begin_shader_mode(shader)
    pr.draw_rectangle(0, 0, pr.get_screen_width(), pr.get_screen_height(), pr.WHITE)
    pr.end_shader_mode()

    pr.draw_text("(c) Raymarching shader by Iñigo Quilez. MIT License.",
                 pr.get_screen_width() - 280, pr.get_screen_height() - 20, 10, pr.BLACK)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
