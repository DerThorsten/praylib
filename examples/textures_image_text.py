"""raylib [textures] example - image text

Ported from raylib/examples/textures/textures_image_text.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - image text")

parrots = pr.load_image(str(RESOURCES / "parrots.png"))  # Load image in CPU memory (RAM)

# When no codepoints are provided, load_font_ex() loads a default set of codepoints
# This set includes '@', which "KAISG.ttf" doesn't have a glyph for, causing a warning to be logged
# We avoid this by just excluding it from the list of codepoints we load
codepoints = pr.load_codepoints(
    " !\"#$%&'()*+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~")
# TTF Font loading with custom generation parameters
font = pr.load_font_ex(str(RESOURCES / "KAISG.ttf"), 64, codepoints)

# Draw over image using custom font
pr.image_draw_text_ex(parrots, font, "[Parrots font drawing]", (20, 20), font.base_size, 0, pr.RED)

texture = pr.load_texture_from_image(parrots)  # Image converted to texture, uploaded to GPU memory (VRAM)
pr.unload_image(parrots)  # Once image has been converted to texture and uploaded to VRAM, it can be unloaded from RAM

position = pr.Vector2(SCREEN_WIDTH / 2 - texture.width / 2, SCREEN_HEIGHT / 2 - texture.height / 2 - 20)

pr.set_target_fps(60)


def frame(dt):
    show_font = pr.is_key_down(pr.KEY_SPACE)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if not show_font:
        # Draw texture with text already drawn inside
        pr.draw_texture_v(texture, position, pr.WHITE)

        # Draw text directly using sprite font
        pr.draw_text_ex(font, "[Parrots font drawing]", (position.x + 20, position.y + 20 + 280),
                        font.base_size, 0, pr.WHITE)
    else:
        # Make the font atlas texture fit the screen, so we can see the whole thing
        atlas = font.texture
        if atlas.width / atlas.height >= SCREEN_WIDTH / SCREEN_HEIGHT:
            scale = SCREEN_WIDTH / atlas.width
        else:
            scale = SCREEN_HEIGHT / atlas.height

        width = atlas.width * scale
        height = atlas.height * scale

        pr.draw_texture_ex(atlas, ((SCREEN_WIDTH - width) / 2, (SCREEN_HEIGHT - height) / 2), 0, scale, pr.BLACK)

    pr.draw_text("PRESS SPACE to SHOW FONT ATLAS USED", 290, 420, 10, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
