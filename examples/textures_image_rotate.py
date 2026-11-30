"""raylib [textures] example - image rotate

Ported from raylib/examples/textures/textures_image_rotate.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - image rotate")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)
textures = []
for degrees in (45, 90, -90):
    image = pr.load_image(str(RESOURCES / "raylib_logo.png"))
    pr.image_rotate(image, degrees)
    textures.append(pr.load_texture_from_image(image))
    pr.unload_image(image)

current_texture = 0

pr.set_target_fps(60)


def frame(dt):
    global current_texture

    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) or pr.is_key_pressed(pr.KEY_RIGHT):
        current_texture = (current_texture + 1) % len(textures)  # Cycle between the textures

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    texture = textures[current_texture]
    pr.draw_texture(texture, SCREEN_WIDTH // 2 - texture.width // 2, SCREEN_HEIGHT // 2 - texture.height // 2, pr.WHITE)

    pr.draw_text("Press LEFT MOUSE BUTTON to rotate the image clockwise", 250, 420, 10, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
