"""raylib [textures] example - image kernel

Ported from raylib/examples/textures/textures_image_kernel.c (original by Karim Salem, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"


def normalize_kernel(kernel):
    total = sum(kernel)
    return [k / total for k in kernel] if total != 0 else kernel


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - image kernel")

image = pr.load_image(str(RESOURCES / "cat.png"))  # Loaded in CPU memory (RAM)

gaussian_kernel = normalize_kernel([
    1.0, 2.0, 1.0,
    2.0, 4.0, 2.0,
    1.0, 2.0, 1.0,
])

sobel_kernel = normalize_kernel([
    1.0, 0.0, -1.0,
    2.0, 0.0, -2.0,
    1.0, 0.0, -1.0,
])

sharpen_kernel = normalize_kernel([
    0.0, -1.0, 0.0,
    -1.0, 5.0, -1.0,
    0.0, -1.0, 0.0,
])

cat_sharpend = pr.image_copy(image)
pr.image_kernel_convolution(cat_sharpend, sharpen_kernel)

cat_sobel = pr.image_copy(image)
pr.image_kernel_convolution(cat_sobel, sobel_kernel)

cat_gaussian = pr.image_copy(image)
for i in range(6):
    pr.image_kernel_convolution(cat_gaussian, gaussian_kernel)

for img in (image, cat_gaussian, cat_sobel, cat_sharpend):
    pr.image_crop(img, (0, 0, 200, 450))

# Images converted to texture, GPU memory (VRAM)
texture = pr.load_texture_from_image(image)
cat_sharpend_texture = pr.load_texture_from_image(cat_sharpend)
cat_sobel_texture = pr.load_texture_from_image(cat_sobel)
cat_gaussian_texture = pr.load_texture_from_image(cat_gaussian)

# Once images have been converted to texture and uploaded to VRAM,
# they can be unloaded from RAM
for img in (image, cat_gaussian, cat_sobel, cat_sharpend):
    pr.unload_image(img)

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_texture(cat_sharpend_texture, 0, 0, pr.WHITE)
    pr.draw_texture(cat_sobel_texture, 200, 0, pr.WHITE)
    pr.draw_texture(cat_gaussian_texture, 400, 0, pr.WHITE)
    pr.draw_texture(texture, 600, 0, pr.WHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
