"""raylib [textures] example - screen buffer

Ported from raylib/examples/textures/textures_screen_buffer.c (original by Agnis Aldins, zlib license).
The per-pixel flame update runs on numpy arrays.
"""
import numpy as np

import praylib as pr

MAX_COLORS = 256
SCALE_FACTOR = 2

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - screen buffer")

image_width = SCREEN_WIDTH // SCALE_FACTOR
image_height = SCREEN_HEIGHT // SCALE_FACTOR
flame_width = SCREEN_WIDTH // SCALE_FACTOR

index_buffer = np.zeros((image_height, image_width), dtype=np.int32)
flame_root_buffer = np.zeros(flame_width, dtype=np.int32)

screen_image = pr.gen_image_color(image_width, image_height, pr.BLACK)
screen_texture = pr.load_texture_from_image(screen_image)
pr.unload_image(screen_image)

# Generate flame color palette
palette = np.zeros((MAX_COLORS, 4), dtype=np.uint8)
for i in range(MAX_COLORS):
    t = i / (MAX_COLORS - 1)
    hue = t * t
    saturation = t
    value = t
    palette[i] = tuple(pr.color_from_hsv(250 + 150 * hue, saturation, value))

pr.set_target_fps(60)


def frame(dt):
    global index_buffer

    # Grow flameRoot
    flame_root_buffer[2:] = np.minimum(flame_root_buffer[2:] + np.random.randint(0, 3, flame_width - 2), 255)

    # Transfer flameRoot to indexBuffer
    index_buffer[image_height - 1, :flame_width] = flame_root_buffer

    # Clear top row, because it can't move any higher
    index_buffer[0] = 0

    # Move every pixel (skip top row) a row above, randomly one left/right, with some decay
    ys, xs = np.nonzero(index_buffer[1:])
    ys += 1
    color_index = index_buffer[ys, xs]
    new_x = xs + np.random.randint(-1, 2, xs.size)
    inside = (new_x > 0) & (new_x < image_width)
    decay = np.random.randint(0, 4, xs.size)
    color_index -= np.minimum(decay, color_index)

    moved = np.zeros_like(index_buffer)
    moved[ys[inside] - 1, new_x[inside]] = color_index[inside]
    index_buffer = moved

    # Update screen pixels with palette colors (top row stays black)
    pixels = palette[index_buffer]
    pixels[0] = (0, 0, 0, 255)
    pr.update_texture(screen_texture, pixels)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_texture_ex(screen_texture, (0, 0), 0, 2, pr.WHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
