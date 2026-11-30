"""raylib [textures] example - background scrolling

Ported from raylib/examples/textures/textures_background_scrolling.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - background scrolling")

# NOTE: Be careful, background width must be equal or bigger than screen width
# if not, texture should be draw more than two times for scrolling effect
background = pr.load_texture(str(RESOURCES / "cyberpunk_street_background.png"))
midground = pr.load_texture(str(RESOURCES / "cyberpunk_street_midground.png"))
foreground = pr.load_texture(str(RESOURCES / "cyberpunk_street_foreground.png"))

scrolling_back = 0.0
scrolling_mid = 0.0
scrolling_fore = 0.0

pr.set_target_fps(60)


def draw_twice(texture, scrolling, y):
    """Draw the texture twice, side by side. NOTE: Texture is scaled twice its size"""
    pr.draw_texture_ex(texture, (scrolling, y), 0.0, 2.0, pr.WHITE)
    pr.draw_texture_ex(texture, (texture.width * 2 + scrolling, y), 0.0, 2.0, pr.WHITE)


def frame(dt):
    global scrolling_back, scrolling_mid, scrolling_fore

    scrolling_back -= 0.1
    scrolling_mid -= 0.5
    scrolling_fore -= 1.0

    # NOTE: Texture is scaled twice its size, so it sould be considered on scrolling
    if scrolling_back <= -background.width * 2:
        scrolling_back = 0
    if scrolling_mid <= -midground.width * 2:
        scrolling_mid = 0
    if scrolling_fore <= -foreground.width * 2:
        scrolling_fore = 0

    pr.begin_drawing()
    pr.clear_background(pr.get_color(0x052c46ff))

    draw_twice(background, scrolling_back, 20)
    draw_twice(midground, scrolling_mid, 20)
    draw_twice(foreground, scrolling_fore, 70)

    pr.draw_text("BACKGROUND SCROLLING & PARALLAX", 10, 10, 20, pr.RED)
    pr.draw_text("(c) Cyberpunk Street Environment by Luis Zuno (@ansimuz)",
                 SCREEN_WIDTH - 330, SCREEN_HEIGHT - 20, 10, pr.RAYWHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
