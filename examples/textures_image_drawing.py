"""raylib [textures] example - image drawing

Ported from raylib/examples/textures/textures_image_drawing.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - image drawing")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)

cat = pr.load_image(str(RESOURCES / "cat.png"))  # Load image in CPU memory (RAM)
pr.image_crop(cat, (100, 10, 280, 380))  # Crop an image piece
pr.image_flip_horizontal(cat)  # Flip cropped image horizontally
pr.image_resize(cat, 150, 200)  # Resize flipped-cropped image

parrots = pr.load_image(str(RESOURCES / "parrots.png"))  # Load image in CPU memory (RAM)

# Draw one image over the other with a scaling of 1.5
pr.image_draw_image_pro(parrots, cat, (0, 0, cat.width, cat.height),
                        (30, 40, cat.width * 1.5, cat.height * 1.5), (0, 0), 0.0, pr.WHITE)
pr.image_crop(parrots, (0, 50, parrots.width, parrots.height - 100))  # Crop resulting image

# Draw on the image with a few image draw methods
pr.image_draw_pixel(parrots, 10, 10, pr.RAYWHITE)
pr.image_draw_circle_lines(parrots, 10, 10, 5, pr.RAYWHITE)
pr.image_draw_rectangle(parrots, 5, 20, 10, 10, pr.RAYWHITE)

pr.unload_image(cat)  # Unload image from RAM

# Load custom font for drawing on image
font = pr.load_font(str(RESOURCES / "custom_jupiter_crash.png"))

# Draw over image using custom font
pr.image_draw_text_ex(parrots, font, "PARROTS & CAT", (300, 230), font.base_size, -2, pr.WHITE)

pr.unload_font(font)  # Unload custom font (already drawn used on image)

texture = pr.load_texture_from_image(parrots)  # Image converted to texture, uploaded to GPU memory (VRAM)
pr.unload_image(parrots)  # Once image has been converted to texture and uploaded to VRAM, it can be unloaded from RAM

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    x = SCREEN_WIDTH // 2 - texture.width // 2
    y = SCREEN_HEIGHT // 2 - texture.height // 2 - 40
    pr.draw_texture(texture, x, y, pr.WHITE)
    pr.draw_rectangle_lines(x, y, texture.width, texture.height, pr.DARKGRAY)

    pr.draw_text("We are drawing only one texture from various images composed!", 240, 350, 10, pr.DARKGRAY)
    pr.draw_text("Source images have been cropped, scaled, flipped and copied one over the other.",
                 190, 370, 10, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
