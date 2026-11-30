"""raylib [shaders] example - palette switch

Ported from raylib/examples/shaders/shaders_palette_switch.c (original by Marco Lizza, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

COLORS_PER_PALETTE = 8

# Palettes: (name, RGB triplets)
PALETTES = [
    ("3-BIT RGB", [
        (0, 0, 0), (255, 0, 0), (0, 255, 0), (0, 0, 255),
        (0, 255, 255), (255, 0, 255), (255, 255, 0), (255, 255, 255),
    ]),
    ("AMMO-8 (GameBoy-like)", [
        (4, 12, 6), (17, 35, 24), (30, 58, 41), (48, 93, 66),
        (77, 128, 97), (137, 162, 87), (190, 220, 127), (238, 255, 204),
    ]),
    ("RKBV (2-strip film)", [
        (21, 25, 26), (138, 76, 88), (217, 98, 117), (230, 184, 193),
        (69, 107, 115), (75, 151, 166), (165, 189, 194), (255, 245, 247),
    ]),
]

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - palette switch")

# Load shader to be used on some parts drawing
# NOTE: None for the vertex shader forces usage of internal default vertex shader
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/palette_switch.fs"))

# Get variable (uniform) location on the shader to connect with the program
# NOTE: If uniform variable could not be found in the shader, function returns -1
palette_loc = pr.get_shader_location(shader, "palette")

current_palette = 0
line_height = SCREEN_HEIGHT // COLORS_PER_PALETTE

pr.set_target_fps(60)


def frame(dt):
    global current_palette
    if pr.is_key_pressed(pr.KEY_RIGHT):
        current_palette += 1
    elif pr.is_key_pressed(pr.KEY_LEFT):
        current_palette -= 1
    current_palette %= len(PALETTES)

    # Send palette data to the shader to be used on drawing
    # NOTE: We are sending RGB triplets w/o the alpha channel
    name, palette = PALETTES[current_palette]
    pr.set_shader_value_v(shader, palette_loc, palette, pr.SHADER_UNIFORM_IVEC3, COLORS_PER_PALETTE)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_shader_mode(shader)
    for i in range(COLORS_PER_PALETTE):
        # Draw horizontal screen-wide rectangles with increasing "palette index"
        # The used palette index is encoded in the RGB components of the pixel
        pr.draw_rectangle(0, line_height * i, pr.get_screen_width(), line_height, (i, i, i, 255))
    pr.end_shader_mode()

    pr.draw_text("< >", 10, 10, 30, pr.DARKBLUE)
    pr.draw_text("CURRENT PALETTE:", 60, 15, 20, pr.RAYWHITE)
    pr.draw_text(name, 300, 15, 20, pr.RED)

    pr.draw_fps(700, 15)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
