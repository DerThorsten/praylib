"""raylib [text] example - sprite fonts

Ported from raylib/examples/text/text_sprite_fonts.c (original by Ramon Santamaria, zlib license).

NOTE: raylib is distributed with some free to use fonts (even for commercial pourposes!)
      To view details and credits for those fonts, check raylib license file
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "text"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - sprite fonts")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)
names = ["alagard", "pixelplay", "mecha", "setback", "romulus", "pixantiqua", "alpha_beta", "jupiter_crash"]
fonts = [pr.load_font(str(RESOURCES / f"sprite_fonts/{name}.png")) for name in names]

messages = [
    "ALAGARD FONT designed by Hewett Tsoi",
    "PIXELPLAY FONT designed by Aleksander Shevchuk",
    "MECHA FONT designed by Captain Falcon",
    "SETBACK FONT designed by Brian Kent (AEnigma)",
    "ROMULUS FONT designed by Hewett Tsoi",
    "PIXANTIQUA FONT designed by Gerhard Grossmann",
    "ALPHA_BETA FONT designed by Brian Kent (AEnigma)",
    "JUPITER_CRASH FONT designed by Brian Kent (AEnigma)",
]

spacings = [2, 4, 8, 4, 3, 4, 4, 1]

positions = []
for i, (font, message, spacing) in enumerate(zip(fonts, messages, spacings)):
    width = pr.measure_text_ex(font, message, font.base_size * 2.0, spacing).x
    positions.append(pr.Vector2(SCREEN_WIDTH / 2.0 - width / 2.0, 60.0 + font.base_size + 45.0 * i))

# Small Y position corrections
positions[3].y += 8
positions[4].y += 2
positions[7].y -= 8

colors = [pr.MAROON, pr.ORANGE, pr.DARKGREEN, pr.DARKBLUE, pr.DARKPURPLE, pr.LIME, pr.GOLD, pr.RED]

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("free sprite fonts included with raylib", 220, 20, 20, pr.DARKGRAY)
    pr.draw_line(220, 50, 600, 50, pr.DARKGRAY)

    for font, message, position, spacing, color in zip(fonts, messages, positions, spacings, colors):
        pr.draw_text_ex(font, message, position, font.base_size * 2.0, spacing, color)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
