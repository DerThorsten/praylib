"""raylib [textures] example - sprite explosion

Ported from raylib/examples/textures/textures_sprite_explosion.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
RESOURCES_OWN = Path(__file__).parent / "resources" / "textures_sprite_explosion"
NUM_FRAMES_PER_LINE = 5
NUM_LINES = 5

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - sprite explosion")

pr.init_audio_device()

# Load explosion sound
fx_boom = pr.load_sound(str(RESOURCES / "boom.wav"))

# Load explosion texture
explosion = pr.load_texture(str(RESOURCES_OWN / "explosion.png"))

# Init variables for animation
frame_width = explosion.width / NUM_FRAMES_PER_LINE  # Sprite one frame rectangle width
frame_height = explosion.height / NUM_LINES  # Sprite one frame rectangle height
current_frame = 0
current_line = 0

frame_rec = pr.Rectangle(0, 0, frame_width, frame_height)
position = pr.Vector2(0, 0)

active = False
frames_counter = 0

pr.set_target_fps(60)


def frame(dt):
    global position, active, current_frame, current_line, frames_counter

    # Check for mouse button pressed and activate explosion (if not active)
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and not active:
        position = pr.get_mouse_position()
        active = True

        position.x -= frame_width / 2
        position.y -= frame_height / 2

        pr.play_sound(fx_boom)

    # Compute explosion animation frames
    if active:
        frames_counter += 1

        if frames_counter > 2:
            current_frame += 1

            if current_frame >= NUM_FRAMES_PER_LINE:
                current_frame = 0
                current_line += 1

                if current_line >= NUM_LINES:
                    current_line = 0
                    active = False

            frames_counter = 0

    frame_rec.x = frame_width * current_frame
    frame_rec.y = frame_height * current_line

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw explosion required frame rectangle
    if active:
        pr.draw_texture_rec(explosion, frame_rec, position, pr.WHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
