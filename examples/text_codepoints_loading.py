"""raylib [text] example - codepoints loading

Ported from raylib/examples/text/text_codepoints_loading.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES_OWN = Path(__file__).parent / "resources" / "text_codepoints_loading"

# Text to be displayed
# NOTE: It can contain all the required text for the game,
# this text will be scanned to get all the required codepoints
TEXT = "いろはにほへと　ちりぬるを\nわかよたれそ　つねならむ\nうゐのおくやま　けふこえて\nあさきゆめみし　ゑひもせす"

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - codepoints loading")

# Convert each utf-8 character into its
# corresponding codepoint in the font file
codepoints = pr.load_codepoints(TEXT)

# Removed duplicate codepoints to generate smaller font atlas (keeping the order)
codepoints_no_dups = list(dict.fromkeys(codepoints))

# Load font containing all the provided codepoint glyphs
# A texture font atlas is automatically generated
font = pr.load_font_ex(str(RESOURCES_OWN / "DotGothic16-Regular.ttf"), 36, codepoints_no_dups)

# Set bilinear scale filter for better font scaling
pr.set_texture_filter(font.texture, pr.TEXTURE_FILTER_BILINEAR)

pr.set_text_line_spacing(20)  # Set line spacing for multiline text (when line breaks are included '\n')

show_font_atlas = False

# Testing code: a position in the text, moved by codepoints
position = 0

pr.set_target_fps(60)


def frame(dt):
    global show_font_atlas, position

    if pr.is_key_pressed(pr.KEY_SPACE):
        show_font_atlas = not show_font_atlas

    # Testing code: getting next and previous codepoints on provided text
    # (python strings are indexed by codepoint already)
    if pr.is_key_pressed(pr.KEY_RIGHT):
        position = min(position + 1, len(TEXT))
    elif pr.is_key_pressed(pr.KEY_LEFT):
        position = max(position - 1, 0)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_rectangle(0, 0, pr.get_screen_width(), 70, pr.BLACK)
    pr.draw_text(f"Total codepoints contained in provided text: {len(codepoints)}", 10, 10, 20, pr.GREEN)
    pr.draw_text(f"Total codepoints required for font atlas (duplicates excluded): {len(codepoints_no_dups)}",
                 10, 40, 20, pr.GREEN)

    if show_font_atlas:
        # Draw generated font texture atlas containing provided codepoints
        pr.draw_texture(font.texture, 150, 100, pr.BLACK)
        pr.draw_rectangle_lines(150, 100, font.texture.width, font.texture.height, pr.BLACK)
    else:
        # Draw provided text with loaded font, containing all required codepoint glyphs
        pr.draw_text_ex(font, TEXT, (160, 110), 48, 5, pr.BLACK)

    pr.draw_text("Press SPACE to toggle font atlas view!", 10, pr.get_screen_height() - 30, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
