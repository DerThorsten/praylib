"""raylib [text] example - font loading

Ported from raylib/examples/text/text_font_loading.c (original by Ramon Santamaria, zlib license).

NOTE: raylib can load fonts from multiple input file formats:

  - TTF/OTF > Sprite font atlas is generated on loading, user can configure
              some of the generation parameters (size, characters to include)
  - BMFonts > Angel code font fileformat, sprite font image must be provided
              together with the .fnt file, font generation can not be configured
  - XNA Spritefont > Sprite font image, following XNA Spritefont conventions,
              Characters in image must follow some spacing and order rules
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "text"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - font loading")

# Define characters to draw
# NOTE: raylib supports UTF-8 encoding, following list is actually codified as UTF8 internally
msg = ("!\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHI\nJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklm\n"
       "nopqrstuvwxyz{|}~¿ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒ\nÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõö\n÷øùúûüýþÿ")

# NOTE: Textures/Fonts MUST be loaded after Window initialization (OpenGL context is required)

# BMFont (AngelCode) : Font data and image atlas have been generated using external program
font_bm = pr.load_font(str(RESOURCES / "pixantiqua.fnt"))  # Requires "resources/pixantiqua.png"

# TTF font : Font data and atlas are generated directly from TTF
# NOTE: We define a font base size of 32 pixels tall and up-to 250 characters
font_ttf = pr.load_font_ex(str(RESOURCES / "pixantiqua.ttf"), 32, None, 250)

pr.set_text_line_spacing(16)  # Set line spacing for multiline text (when line breaks are included '\n')

pr.set_target_fps(60)


def frame(dt):
    use_ttf = pr.is_key_down(pr.KEY_SPACE)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("Hold SPACE to use TTF generated font", 20, 20, 20, pr.LIGHTGRAY)

    if not use_ttf:
        pr.draw_text_ex(font_bm, msg, (20.0, 100.0), font_bm.base_size, 2, pr.MAROON)
        pr.draw_text("Using BMFont (Angelcode) imported", 20, pr.get_screen_height() - 30, 20, pr.GRAY)
    else:
        pr.draw_text_ex(font_ttf, msg, (20.0, 100.0), font_ttf.base_size, 2, pr.LIME)
        pr.draw_text("Using TTF font generated", 20, pr.get_screen_height() - 30, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
