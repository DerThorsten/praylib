"""raylib [textures] example - image loading

Ported from raylib/examples/textures/textures_image_loading.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - image loading")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)
image = pr.load_image(str(RESOURCES / "raylib_logo.png"))  # Loaded in CPU memory (RAM)
texture = pr.load_texture_from_image(image)  # Image converted to texture, GPU memory (VRAM)
pr.unload_image(image)  # Once image has been converted to texture and uploaded to VRAM, it can be unloaded from RAM

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_texture(texture, SCREEN_WIDTH // 2 - texture.width // 2, SCREEN_HEIGHT // 2 - texture.height // 2, pr.WHITE)

    pr.draw_text("this IS a texture loaded from an image!", 300, 370, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
