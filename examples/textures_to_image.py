"""raylib [textures] example - to image

Ported from raylib/examples/textures/textures_to_image.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - to image")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)
image = pr.load_image(str(RESOURCES / "raylib_logo.png"))  # Load image data into CPU memory (RAM)
if pr.is_web():
    # WebGL reads texture pixels back (glReadPixels) only as RGBA: the logo is RGB
    pr.image_format(image, pr.PIXELFORMAT_UNCOMPRESSED_R8G8B8A8)
texture = pr.load_texture_from_image(image)  # Image converted to texture, GPU memory (RAM -> VRAM)
pr.unload_image(image)  # Unload image data from CPU memory (RAM)

image = pr.load_image_from_texture(texture)  # Load image from GPU texture (VRAM -> RAM)
pr.unload_texture(texture)  # Unload texture from GPU memory (VRAM)

texture = pr.load_texture_from_image(image)  # Recreate texture from retrieved image data (RAM -> VRAM)
pr.unload_image(image)  # Unload retrieved image data from CPU memory (RAM)

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_texture(texture, SCREEN_WIDTH // 2 - texture.width // 2, SCREEN_HEIGHT // 2 - texture.height // 2, pr.WHITE)

    pr.draw_text("this IS a texture loaded from an image!", 300, 370, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
