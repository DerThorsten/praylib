"""raylib [text] example - font spritefont

Ported from raylib/examples/text/text_font_spritefont.c (original by Ramon Santamaria, zlib license).

NOTE: Sprite fonts should be generated following this conventions:

  - Characters must be ordered starting with character 32 (Space)
  - Every character must be contained within the same Rectangle height
  - Every character and every line must be separated by the same distance (margin/padding)
  - Rectangles must be defined by a MAGENTA color background

Following those constraints, a font can be provided just by an image,
this is quite handy to avoid additional font descriptor files (like BMFonts use)
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "text"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - font spritefont")

msg1 = "THIS IS A custom SPRITE FONT..."
msg2 = "...and this is ANOTHER CUSTOM font..."
msg3 = "...and a THIRD one! GREAT! :D"

# NOTE: Textures/Fonts MUST be loaded after Window initialization (OpenGL context is required)
font1 = pr.load_font(str(RESOURCES / "custom_mecha.png"))          # Font loading
font2 = pr.load_font(str(RESOURCES / "custom_alagard.png"))        # Font loading
font3 = pr.load_font(str(RESOURCES / "custom_jupiter_crash.png"))  # Font loading

font_position1 = (SCREEN_WIDTH / 2.0 - pr.measure_text_ex(font1, msg1, font1.base_size, -3).x / 2,
                  SCREEN_HEIGHT / 2.0 - font1.base_size / 2.0 - 80.0)
font_position2 = (SCREEN_WIDTH / 2.0 - pr.measure_text_ex(font2, msg2, font2.base_size, -2.0).x / 2.0,
                  SCREEN_HEIGHT / 2.0 - font2.base_size / 2.0 - 10.0)
font_position3 = (SCREEN_WIDTH / 2.0 - pr.measure_text_ex(font3, msg3, font3.base_size, 2.0).x / 2.0,
                  SCREEN_HEIGHT / 2.0 - font3.base_size / 2.0 + 50.0)

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text_ex(font1, msg1, font_position1, font1.base_size, -3, pr.WHITE)
    pr.draw_text_ex(font2, msg2, font_position2, font2.base_size, -2, pr.WHITE)
    pr.draw_text_ex(font3, msg3, font_position3, font3.base_size, 2, pr.WHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
