"""raylib [textures] example - blend modes

Ported from raylib/examples/textures/textures_blend_modes.c (original by Karlo Licudine, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - blend modes")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)
bg_image = pr.load_image(str(RESOURCES / "cyberpunk_street_background.png"))  # Loaded in CPU memory (RAM)
bg_texture = pr.load_texture_from_image(bg_image)  # Image converted to texture, GPU memory (VRAM)

fg_image = pr.load_image(str(RESOURCES / "cyberpunk_street_foreground.png"))  # Loaded in CPU memory (RAM)
fg_texture = pr.load_texture_from_image(fg_image)  # Image converted to texture, GPU memory (VRAM)

# Once image has been converted to texture and uploaded to VRAM, it can be unloaded from RAM
pr.unload_image(bg_image)
pr.unload_image(fg_image)

blend_modes = [
    (pr.BLEND_ALPHA, "BLEND_ALPHA"),
    (pr.BLEND_ADDITIVE, "BLEND_ADDITIVE"),
    (pr.BLEND_MULTIPLIED, "BLEND_MULTIPLIED"),
    (pr.BLEND_ADD_COLORS, "BLEND_ADD_COLORS"),
]
blend_mode = 0

pr.set_target_fps(60)


def frame(dt):
    global blend_mode

    if pr.is_key_pressed(pr.KEY_SPACE):
        blend_mode = (blend_mode + 1) % len(blend_modes)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_texture(bg_texture, SCREEN_WIDTH // 2 - bg_texture.width // 2,
                    SCREEN_HEIGHT // 2 - bg_texture.height // 2, pr.WHITE)

    # Apply the blend mode and then draw the foreground texture
    mode, name = blend_modes[blend_mode]
    pr.begin_blend_mode(mode)
    pr.draw_texture(fg_texture, SCREEN_WIDTH // 2 - fg_texture.width // 2,
                    SCREEN_HEIGHT // 2 - fg_texture.height // 2, pr.WHITE)
    pr.end_blend_mode()

    # Draw the texts
    pr.draw_text("Press SPACE to change blend modes.", 310, 350, 10, pr.GRAY)
    pr.draw_text(f"Current: {name}", SCREEN_WIDTH // 2 - 60, 370, 10, pr.GRAY)

    pr.draw_text("(c) Cyberpunk Street Environment by Luis Zuno (@ansimuz)",
                 SCREEN_WIDTH - 330, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
