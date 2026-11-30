"""raylib [textures] example - sprite animation

Ported from raylib/examples/textures/textures_sprite_animation.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
MAX_FRAME_SPEED = 15
MIN_FRAME_SPEED = 1

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - sprite animation")

# NOTE: Textures MUST be loaded after Window initialization (OpenGL context is required)
scarfy = pr.load_texture(str(RESOURCES / "scarfy.png"))  # Texture loading

position = pr.Vector2(350, 280)
frame_rec = pr.Rectangle(0, 0, scarfy.width / 6, scarfy.height)
current_frame = 0

frames_counter = 0
frames_speed = 8  # Number of spritesheet frames shown by second

pr.set_target_fps(60)


def frame(dt):
    global current_frame, frames_counter, frames_speed

    frames_counter += 1

    if frames_counter >= 60 // frames_speed:
        frames_counter = 0
        current_frame = (current_frame + 1) % 6
        frame_rec.x = current_frame * scarfy.width / 6

    # Control frames speed
    if pr.is_key_pressed(pr.KEY_RIGHT):
        frames_speed += 1
    elif pr.is_key_pressed(pr.KEY_LEFT):
        frames_speed -= 1

    frames_speed = min(max(frames_speed, MIN_FRAME_SPEED), MAX_FRAME_SPEED)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_texture(scarfy, 15, 40, pr.WHITE)
    pr.draw_rectangle_lines(15, 40, scarfy.width, scarfy.height, pr.LIME)
    pr.draw_rectangle_lines(15 + int(frame_rec.x), 40 + int(frame_rec.y), int(frame_rec.width), int(frame_rec.height),
                            pr.RED)

    pr.draw_text("FRAME SPEED: ", 165, 210, 10, pr.DARKGRAY)
    pr.draw_text(f"{frames_speed:02d} FPS", 575, 210, 10, pr.DARKGRAY)
    pr.draw_text("PRESS RIGHT/LEFT KEYS to CHANGE SPEED!", 290, 240, 10, pr.DARKGRAY)

    for i in range(MAX_FRAME_SPEED):
        if i < frames_speed:
            pr.draw_rectangle(250 + 21 * i, 205, 20, 20, pr.RED)
        pr.draw_rectangle_lines(250 + 21 * i, 205, 20, 20, pr.MAROON)

    pr.draw_texture_rec(scarfy, frame_rec, position, pr.WHITE)  # Draw part of the texture

    pr.draw_text("(c) Scarfy sprite by Eiden Marsal", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
