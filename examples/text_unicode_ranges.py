"""raylib [text] example - unicode ranges

Ported from raylib/examples/text/text_unicode_ranges.c (original by Vadim Gunko and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES_OWN = Path(__file__).parent / "resources" / "text_unicode_ranges"
FONT_PATH = str(RESOURCES_OWN / "NotoSansTC-Regular.ttf")

# Codepoint ranges added for each key [1]..[4], every range includes the ones before
UNICODE_RANGES = {
    # Unicode range: European Languages
    1: [(0xc0, 0x17f), (0x180, 0x24f)],
    # Unicode range: Greek
    2: [(0x370, 0x3ff), (0x1f00, 0x1fff)],
    # Unicode range: Cyrillic
    3: [(0x400, 0x4ff), (0x500, 0x52f), (0x2de0, 0x2dff), (0xa640, 0xa69f)],
    # Unicode range: CJK (Japanese and Chinese)
    # WARNING: Loading thousands of codepoints requires lot of time!
    # A better strategy is prefilter the required codepoints for the text
    # in the game and just load the required ones
    4: [(0x4e00, 0x9fff), (0x3400, 0x4dbf), (0x3000, 0x303f), (0x3040, 0x309f), (0x30a0, 0x30ff),
        (0x31f0, 0x31ff), (0xff00, 0xffef), (0xac00, 0xd7af), (0x1100, 0x11ff)],
}


def add_codepoint_ranges(font, font_path, ranges):
    """Add codepoint ranges to existing font (reloads it, regenerating font image and texture)"""
    codepoints = [glyph.value for glyph in font.glyphs]  # Get current codepoint list
    for start, stop in ranges:
        codepoints += range(start, stop + 1)  # Add new codepoints to list (provided range)

    pr.unload_font(font)
    return pr.load_font_ex(font_path, 32, codepoints)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - unicode ranges")

# Load font with default Unicode range: Basic ASCII [32-127]
font = pr.load_font(FONT_PATH)
pr.set_texture_filter(font.texture, pr.TEXTURE_FILTER_BILINEAR)

unicode_range = 0       # Track the ranges of codepoints added to font
prev_unicode_range = 0  # Previous Unicode range to avoid reloading every frame

pr.set_target_fps(60)

NUMBER_KEYS = [pr.KEY_ZERO, pr.KEY_ONE, pr.KEY_TWO, pr.KEY_THREE, pr.KEY_FOUR]


def frame(dt):
    global font, unicode_range, prev_unicode_range

    if unicode_range != prev_unicode_range:
        pr.unload_font(font)

        # Load font with default Unicode range: Basic ASCII [32-127]
        font = pr.load_font(FONT_PATH)

        # Add required ranges to loaded font (all ranges up to the selected one)
        ranges = [r for n in range(unicode_range, 0, -1) for r in UNICODE_RANGES[n]]
        if ranges:
            font = add_codepoint_ranges(font, FONT_PATH, ranges)

        prev_unicode_range = unicode_range
        pr.set_texture_filter(font.texture, pr.TEXTURE_FILTER_BILINEAR)  # Set font atlas scale filter

    for n, key in enumerate(NUMBER_KEYS):
        if pr.is_key_pressed(key):
            unicode_range = n
            break

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("ADD CODEPOINTS: [1][2][3][4]", 20, 20, 20, pr.MAROON)

    # Render test strings in different languages
    pr.draw_text_ex(font, "> English: Hello World!", (50, 70), 32, 1, pr.DARKGRAY)        # English
    pr.draw_text_ex(font, "> Español: Hola mundo!", (50, 120), 32, 1, pr.DARKGRAY)        # Spanish
    pr.draw_text_ex(font, "> Ελληνικά: Γειά σου κόσμε!", (50, 170), 32, 1, pr.DARKGRAY)   # Greek
    pr.draw_text_ex(font, "> Русский: Привет мир!", (50, 220), 32, 0, pr.DARKGRAY)        # Russian
    pr.draw_text_ex(font, "> 中文: 你好世界!", (50, 270), 32, 1, pr.DARKGRAY)               # Chinese
    pr.draw_text_ex(font, "> 日本語: こんにちは世界!", (50, 320), 32, 1, pr.DARKGRAY)        # Japanese

    # Draw font texture scaled to screen
    atlas = font.texture
    atlas_scale = 380.0 / atlas.width
    dst = pr.Rectangle(400.0, 16.0, atlas.width * atlas_scale, atlas.height * atlas_scale)
    pr.draw_rectangle_rec(dst, pr.BLACK)
    pr.draw_texture_pro(atlas, (0, 0, atlas.width, atlas.height), dst, (0, 0), 0.0, pr.WHITE)
    pr.draw_rectangle_lines(400, 16, 380, 380, pr.RED)

    pr.draw_text(f"ATLAS SIZE: {atlas.width}x{atlas.height} px (x{atlas_scale:02.2f})", 20, 380, 20, pr.BLUE)
    pr.draw_text(f"CODEPOINTS GLYPHS LOADED: {font.glyph_count}", 20, 410, 20, pr.LIME)

    # Display font attribution
    pr.draw_text("Font: Noto Sans TC. License: SIL Open Font License 1.1", SCREEN_WIDTH - 300, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    if prev_unicode_range != unicode_range:
        pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, pr.fade(pr.WHITE, 0.8))
        pr.draw_rectangle(0, 125, SCREEN_WIDTH, 200, pr.GRAY)
        pr.draw_text("GENERATING FONT ATLAS...", 120, 210, 40, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
