"""raylib [textures] example - image processing

Ported from raylib/examples/textures/textures_image_processing.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# The processes: name, function applied to the image copy
PROCESSES = [
    ("NO PROCESSING", lambda image: None),
    ("COLOR GRAYSCALE", pr.image_color_grayscale),
    ("COLOR TINT", lambda image: pr.image_color_tint(image, pr.GREEN)),
    ("COLOR INVERT", pr.image_color_invert),
    ("COLOR CONTRAST", lambda image: pr.image_color_contrast(image, -40)),
    ("COLOR BRIGHTNESS", lambda image: pr.image_color_brightness(image, -80)),
    ("GAUSSIAN BLUR", lambda image: pr.image_blur_gaussian(image, 10)),
    ("FLIP VERTICAL", pr.image_flip_vertical),
    ("FLIP HORIZONTAL", pr.image_flip_horizontal),
]

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - image processing")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)

im_origin = pr.load_image(str(RESOURCES / "parrots.png"))  # Loaded in CPU memory (RAM)
pr.image_format(im_origin, pr.PIXELFORMAT_UNCOMPRESSED_R8G8B8A8)  # Format image to RGBA 32bit (required for texture update)
texture = pr.load_texture_from_image(im_origin)  # Image converted to texture, GPU memory (VRAM)

im_copy = pr.image_copy(im_origin)

current_process = 0
texture_reload = False

toggle_recs = [pr.Rectangle(40, 50 + 32 * i, 150, 30) for i in range(len(PROCESSES))]
mouse_hover_rec = -1

pr.set_target_fps(60)


def frame(dt):
    global im_copy, current_process, texture_reload, mouse_hover_rec

    # Mouse toggle group logic
    mouse_hover_rec = -1
    for i, rec in enumerate(toggle_recs):
        if pr.check_collision_point_rec(pr.get_mouse_position(), rec):
            mouse_hover_rec = i
            if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
                current_process = i
                texture_reload = True
            break

    # Keyboard toggle group logic
    if pr.is_key_pressed(pr.KEY_DOWN):
        current_process = (current_process + 1) % len(PROCESSES)
        texture_reload = True
    elif pr.is_key_pressed(pr.KEY_UP):
        current_process = (current_process - 1) % len(PROCESSES)
        texture_reload = True

    # Reload texture when required
    if texture_reload:
        pr.unload_image(im_copy)  # Unload image-copy data
        im_copy = pr.image_copy(im_origin)  # Restore image-copy from image-origin

        # NOTE: Image processing is a costly CPU process to be done every frame,
        # If image processing is required in a frame-basis, it should be done
        # with a texture and by shaders
        PROCESSES[current_process][1](im_copy)

        pixels = pr.load_image_colors(im_copy)  # Load pixel data from image (RGBA 32bit)
        pr.update_texture(texture, pixels)  # Update texture with new image data

        texture_reload = False

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("IMAGE PROCESSING:", 40, 30, 10, pr.DARKGRAY)

    # Draw rectangles
    for i, (rec, (text, _)) in enumerate(zip(toggle_recs, PROCESSES)):
        active = i == current_process or i == mouse_hover_rec
        pr.draw_rectangle_rec(rec, pr.SKYBLUE if active else pr.LIGHTGRAY)
        pr.draw_rectangle_lines(int(rec.x), int(rec.y), int(rec.width), int(rec.height),
                                pr.BLUE if active else pr.GRAY)
        pr.draw_text(text, int(rec.x + rec.width / 2 - pr.measure_text(text, 10) / 2), int(rec.y) + 11, 10,
                     pr.DARKBLUE if active else pr.DARKGRAY)

    x = SCREEN_WIDTH - texture.width - 60
    y = SCREEN_HEIGHT // 2 - texture.height // 2
    pr.draw_texture(texture, x, y, pr.WHITE)
    pr.draw_rectangle_lines(x, y, texture.width, texture.height, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
