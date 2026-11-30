"""raylib [text] example - font filters

Ported from raylib/examples/text/text_font_filters.c (original by Ramon Santamaria, zlib license).

NOTE: After font loading, font texture atlas filter could be configured for a softer
display of the font when scaling it to different sizes, that way, it's not required
to generate multiple fonts at multiple sizes (as long as the scaling is not very different)
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "text"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - font filters")

msg = "Loaded Font"

# NOTE: Textures/Fonts MUST be loaded after Window initialization (OpenGL context is required)

# TTF Font loading with custom generation parameters
font = pr.load_font_ex(str(RESOURCES / "KAISG.ttf"), 96)

# Generate mipmap levels to use trilinear filtering
# NOTE: On 2D drawing it won't be noticeable, it looks like FILTER_BILINEAR
pr.gen_texture_mipmaps(font.texture)

font_size = float(font.base_size)
font_position = pr.Vector2(40.0, SCREEN_HEIGHT / 2.0 - 80.0)
text_size = pr.Vector2(0.0, 0.0)

# Setup texture scaling filter
pr.set_texture_filter(font.texture, pr.TEXTURE_FILTER_POINT)
current_font_filter = 0  # TEXTURE_FILTER_POINT

pr.set_target_fps(60)


def frame(dt):
    global font, font_size, text_size, current_font_filter

    font_size += pr.get_mouse_wheel_move() * 4.0

    # Choose font texture filter method
    if pr.is_key_pressed(pr.KEY_ONE):
        pr.set_texture_filter(font.texture, pr.TEXTURE_FILTER_POINT)
        current_font_filter = 0
    elif pr.is_key_pressed(pr.KEY_TWO):
        pr.set_texture_filter(font.texture, pr.TEXTURE_FILTER_BILINEAR)
        current_font_filter = 1
    elif pr.is_key_pressed(pr.KEY_THREE):
        # NOTE: Trilinear filter won't be noticed on 2D drawing
        pr.set_texture_filter(font.texture, pr.TEXTURE_FILTER_TRILINEAR)
        current_font_filter = 2

    text_size = pr.measure_text_ex(font, msg, font_size, 0)

    if pr.is_key_down(pr.KEY_LEFT):
        font_position.x -= 10
    elif pr.is_key_down(pr.KEY_RIGHT):
        font_position.x += 10

    # Load a dropped TTF file dynamically (at current font_size)
    if pr.is_file_dropped():
        dropped_files = pr.load_dropped_files()

        # NOTE: We only support first ttf file dropped
        if pr.is_file_extension(dropped_files[0], ".ttf"):
            pr.unload_font(font)
            font = pr.load_font_ex(dropped_files[0], int(font_size))

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("Use mouse wheel to change font size", 20, 20, 10, pr.GRAY)
    pr.draw_text("Use KEY_RIGHT and KEY_LEFT to move text", 20, 40, 10, pr.GRAY)
    pr.draw_text("Use 1, 2, 3 to change texture filter", 20, 60, 10, pr.GRAY)
    pr.draw_text("Drop a new TTF font for dynamic loading", 20, 80, 10, pr.DARKGRAY)

    pr.draw_text_ex(font, msg, font_position, font_size, 0, pr.BLACK)

    # TODO: It seems texSize measurement is not accurate due to chars offsets...
    # pr.draw_rectangle_lines(int(font_position.x), int(font_position.y), int(text_size.x), int(text_size.y), pr.RED)

    pr.draw_rectangle(0, SCREEN_HEIGHT - 80, SCREEN_WIDTH, 80, pr.LIGHTGRAY)
    pr.draw_text(f"Font size: {font_size:02.02f}", 20, SCREEN_HEIGHT - 50, 10, pr.DARKGRAY)
    pr.draw_text(f"Text size: [{text_size.x:02.02f}, {text_size.y:02.02f}]", 20, SCREEN_HEIGHT - 30, 10, pr.DARKGRAY)
    pr.draw_text("CURRENT TEXTURE FILTER:", 250, 400, 20, pr.GRAY)

    pr.draw_text(["POINT", "BILINEAR", "TRILINEAR"][current_font_filter], 570, 400, 20, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
