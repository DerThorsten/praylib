"""raylib [textures] example - bunnymark

Ported from raylib/examples/textures/textures_bunnymark.c (original by Ramon Santamaria, zlib license).
Positions and speeds live in numpy arrays; fewer bunnies than in C (one Python call per bunny to draw).
"""
from pathlib import Path

import numpy as np

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
MAX_BUNNIES = 10000  # 10K bunnies limit (80K in C)

# This is the maximum amount of elements (quads) per batch
# NOTE: This value is defined in [rlgl] module and can be changed there
MAX_BATCH_ELEMENTS = 8192

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - bunnymark")

# Load bunny texture
tex_bunny = pr.load_texture(str(RESOURCES / "raybunny.png"))

# Bunnies data: positions and speeds as numpy arrays, colors as a list
positions = np.zeros((MAX_BUNNIES, 2), dtype=np.float32)
speeds = np.zeros((MAX_BUNNIES, 2), dtype=np.float32)
colors = []

bunnies_count = 0  # Bunnies counter
paused = False

pr.set_target_fps(0)  # Set our game to run with an uncapped framerate


def frame(dt):
    global bunnies_count, paused

    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
        # Create more bunnies
        n = min(100, MAX_BUNNIES - bunnies_count)
        if n > 0:
            new = slice(bunnies_count, bunnies_count + n)
            positions[new] = tuple(pr.get_mouse_position())
            speeds[new] = np.random.randint(-250, 251, size=(n, 2))
            colors.extend(pr.Color(int(r), int(g), int(b), 255) for r, g, b in zip(
                np.random.randint(50, 241, n), np.random.randint(80, 241, n), np.random.randint(100, 241, n)))
            bunnies_count += n

    if pr.is_key_pressed(pr.KEY_P):
        paused = not paused

    if not paused:
        # Update bunnies
        pos = positions[:bunnies_count]
        speed = speeds[:bunnies_count]
        pos += speed * pr.get_frame_time()

        x = pos[:, 0] + tex_bunny.width / 2
        y = pos[:, 1] + tex_bunny.height / 2
        speed[(x > pr.get_screen_width()) | (x < 0), 0] *= -1
        speed[(y > pr.get_screen_height()) | (y - 40 < 0), 1] *= -1

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for (x, y), color in zip(positions[:bunnies_count].astype(np.int32).tolist(), colors):
        # NOTE: When internal batch buffer limit is reached (MAX_BATCH_ELEMENTS),
        # a draw call is launched and buffer starts being filled again
        pr.draw_texture(tex_bunny, x, y, color)

    pr.draw_rectangle(0, 0, SCREEN_WIDTH, 40, pr.BLACK)
    pr.draw_text(f"bunnies: {bunnies_count}", 120, 10, 20, pr.GREEN)
    pr.draw_text(f"batched draw calls: {1 + bunnies_count // MAX_BATCH_ELEMENTS}", 320, 10, 20, pr.MAROON)

    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
