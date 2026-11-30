"""raylib [textures] example - clipboard image

Ported from raylib/examples/textures/textures_clipboard_image.c (original by Maicon Santana, zlib license).
NOTE: raylib reads images from the clipboard on Windows only.
"""
from dataclasses import dataclass

import praylib as pr

MAX_TEXTURE_COLLECTION = 20


@dataclass
class TextureCollection:
    texture: pr.Texture2D
    position: pr.Vector2


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - clipboard image")

collection = []

pr.set_target_fps(60)


def frame(dt):
    if pr.is_key_pressed(pr.KEY_R):  # Reset image collection
        # Unload textures to avoid memory leaks
        for item in collection:
            pr.unload_texture(item.texture)
        collection.clear()

    if (pr.is_key_down(pr.KEY_LEFT_CONTROL) and pr.is_key_pressed(pr.KEY_V)
            and len(collection) < MAX_TEXTURE_COLLECTION):
        image = pr.get_clipboard_image()
        if pr.is_image_valid(image):
            collection.append(TextureCollection(pr.load_texture_from_image(image), pr.get_mouse_position()))
            pr.unload_image(image)
        else:
            pr.trace_log(pr.LOG_INFO, "IMAGE: Could not retrieve image from clipboard")

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for item in collection:
        texture = item.texture
        if pr.is_texture_valid(texture):
            pr.draw_texture_pro(texture, (0, 0, texture.width, texture.height),
                                (item.position.x, item.position.y, texture.width, texture.height),
                                (texture.width * 0.5, texture.height * 0.5), 0.0, pr.WHITE)

    pr.draw_rectangle(0, 0, SCREEN_WIDTH, 40, pr.BLACK)
    pr.draw_text("Clipboard Image - Ctrl+V to Paste and R to Reset ", 120, 10, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
