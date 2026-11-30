"""raylib [text] example - font sdf

Ported from raylib/examples/text/text_font_sdf.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "text"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - font sdf")

# NOTE: Textures/Fonts MUST be loaded after Window initialization (OpenGL context is required)

msg = "Signed Distance Fields"

# Loading file to memory
file_data = (RESOURCES / "anonymous_pro_bold.ttf").read_bytes()

# Default font generation from TTF font
font_default = pr.Font()
font_default.base_size = 16
# Loading font data from memory data
# Parameters > font size: 16, no glyphs array provided (None), glyphs count: 95 (autogenerate chars array)
font_default.glyphs = pr.load_font_data(file_data, 16, None, pr.FONT_DEFAULT, 95)
# Parameters > font size: 16, glyphs padding in image: 4 px, pack method: 0 (default)
atlas, font_default.recs = pr.gen_image_font_atlas(font_default.glyphs, 16, 4, 0)
font_default.texture = pr.load_texture_from_image(atlas)
pr.unload_image(atlas)

# SDF font generation from TTF font
font_sdf = pr.Font()
font_sdf.base_size = 16
# Parameters > font size: 16, no glyphs array provided (None), glyphs count: 0 (defaults to 95)
font_sdf.glyphs = pr.load_font_data(file_data, 16, None, pr.FONT_SDF, 0)
# Parameters > font size: 16, glyphs padding in image: 0 px, pack method: 1 (Skyline algorythm)
atlas, font_sdf.recs = pr.gen_image_font_atlas(font_sdf.glyphs, 16, 0, 1)
font_sdf.texture = pr.load_texture_from_image(atlas)
pr.unload_image(atlas)

# Load SDF required shader (we use default vertex shader)
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/sdf.fs"))
pr.set_texture_filter(font_sdf.texture, pr.TEXTURE_FILTER_BILINEAR)  # Required for SDF font

font_size = 16.0

pr.set_target_fps(60)


def frame(dt):
    global font_size

    font_size = max(font_size + pr.get_mouse_wheel_move() * 8.0, 6)

    current_font = 1 if pr.is_key_down(pr.KEY_SPACE) else 0  # 0 - font_default, 1 - font_sdf
    font = font_sdf if current_font == 1 else font_default

    text_size = pr.measure_text_ex(font, msg, font_size, 0)
    font_position = (pr.get_screen_width() / 2 - text_size.x / 2,
                     pr.get_screen_height() / 2 - text_size.y / 2 + 80)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if current_font == 1:
        # NOTE: SDF fonts require a custom SDF shader to compute fragment color
        pr.begin_shader_mode(shader)  # Activate SDF font shader
        pr.draw_text_ex(font_sdf, msg, font_position, font_size, 0, pr.BLACK)
        pr.end_shader_mode()          # Activate our default shader for next drawings

        pr.draw_texture(font_sdf.texture, 10, 10, pr.BLACK)
        pr.draw_text("SDF!", 320, 20, 80, pr.RED)
    else:
        pr.draw_text_ex(font_default, msg, font_position, font_size, 0, pr.BLACK)
        pr.draw_texture(font_default.texture, 10, 10, pr.BLACK)
        pr.draw_text("default font", 315, 40, 30, pr.GRAY)

    pr.draw_text("FONT SIZE: 16.0", pr.get_screen_width() - 240, 20, 20, pr.DARKGRAY)
    pr.draw_text(f"RENDER SIZE: {font_size:02.02f}", pr.get_screen_width() - 240, 50, 20, pr.DARKGRAY)
    pr.draw_text("Use MOUSE WHEEL to SCALE TEXT!", pr.get_screen_width() - 240, 90, 10, pr.DARKGRAY)

    pr.draw_text("HOLD SPACE to USE SDF FONT VERSION!", 340, pr.get_screen_height() - 30, 20, pr.MAROON)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
