"""raylib [shaders] example - shapes textures

Ported from raylib/examples/shaders/shaders_shapes_textures.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - shapes textures")

fudesumi = pr.load_texture(str(RESOURCES / "fudesumi.png"))

# Load shader to be used on some parts drawing
# NOTE: None for the vertex shader forces usage of internal default vertex shader
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/grayscale.fs"))

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Start drawing with default shader
    pr.draw_text("USING DEFAULT SHADER", 20, 40, 10, pr.RED)

    pr.draw_circle(80, 120, 35, pr.DARKBLUE)
    pr.draw_circle_gradient((80.0, 220.0), 60, pr.GREEN, pr.SKYBLUE)
    pr.draw_circle_lines(80, 340, 80, pr.DARKBLUE)

    # Activate our custom shader to be applied on next shapes/textures drawings
    pr.begin_shader_mode(shader)

    pr.draw_text("USING CUSTOM SHADER", 190, 40, 10, pr.RED)

    pr.draw_rectangle(250 - 60, 90, 120, 60, pr.RED)
    pr.draw_rectangle_gradient_h(250 - 90, 170, 180, 130, pr.MAROON, pr.GOLD)
    pr.draw_rectangle_lines(250 - 40, 320, 80, 60, pr.ORANGE)

    # Activate our default shader for next drawings
    pr.end_shader_mode()

    pr.draw_text("USING DEFAULT SHADER", 370, 40, 10, pr.RED)

    pr.draw_triangle((430, 80), (430 - 60, 150), (430 + 60, 150), pr.VIOLET)
    pr.draw_triangle_lines((430, 160), (430 - 20, 230), (430 + 20, 230), pr.DARKBLUE)
    pr.draw_poly((430, 320), 6, 80, 0, pr.BROWN)

    # Activate our custom shader to be applied on next shapes/textures drawings
    pr.begin_shader_mode(shader)
    pr.draw_texture(fudesumi, 500, -30, pr.WHITE)  # Using custom shader
    pr.end_shader_mode()

    pr.draw_text("(c) Fudesumi sprite by Eiden Marsal", 380, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
