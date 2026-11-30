"""raylib [textures] example - gif player

Ported from raylib/examples/textures/textures_gif_player.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
MAX_FRAME_DELAY = 20
MIN_FRAME_DELAY = 1

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - gif player")

# Load all GIF animation frames into a single Image
# NOTE: GIF data is always loaded as RGBA (32bit) by default
# NOTE: Frames are just appended one after another in image.data memory
im_scarfy_anim, anim_frames = pr.load_image_anim(str(RESOURCES / "scarfy_run.gif"), 0)
frames = pr.image_data(im_scarfy_anim, anim_frames)  # (frames, height, width, 4)

# Load texture from image
# NOTE: We will update this texture when required with next frame data
# WARNING: It's not recommended to use this technique for sprites animation,
# use spritesheets instead, like illustrated in textures_sprite_animation example
tex_scarfy_anim = pr.load_texture_from_image(im_scarfy_anim)

next_frame_data_offset = 0  # Current byte offset to next frame in image.data
current_anim_frame = 0      # Current animation frame to load and draw
frame_delay = 8             # Frame delay to switch between animation frames
frame_counter = 0           # General frames counter

pr.set_target_fps(60)


def frame(dt):
    global current_anim_frame, frame_delay, frame_counter, next_frame_data_offset

    frame_counter += 1
    if frame_counter >= frame_delay:
        # Move to next frame
        # NOTE: If final frame is reached we return to first frame
        current_anim_frame = (current_anim_frame + 1) % anim_frames

        # Get memory offset position for next frame data in image.data
        next_frame_data_offset = im_scarfy_anim.width * im_scarfy_anim.height * 4 * current_anim_frame

        # Update GPU texture data with next frame image data
        pr.update_texture(tex_scarfy_anim, frames[current_anim_frame])

        frame_counter = 0

    # Control frames delay
    if pr.is_key_pressed(pr.KEY_RIGHT):
        frame_delay += 1
    elif pr.is_key_pressed(pr.KEY_LEFT):
        frame_delay -= 1
    frame_delay = min(max(frame_delay, MIN_FRAME_DELAY), MAX_FRAME_DELAY)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text(f"TOTAL GIF FRAMES:  {anim_frames:02}", 50, 30, 20, pr.LIGHTGRAY)
    pr.draw_text(f"CURRENT FRAME: {current_anim_frame:02}", 50, 60, 20, pr.GRAY)
    pr.draw_text(f"CURRENT FRAME IMAGE.DATA OFFSET: {next_frame_data_offset:02}", 50, 90, 20, pr.GRAY)

    pr.draw_text("FRAMES DELAY: ", 100, 305, 10, pr.DARKGRAY)
    pr.draw_text(f"{frame_delay:02} frames", 620, 305, 10, pr.DARKGRAY)
    pr.draw_text("PRESS RIGHT/LEFT KEYS to CHANGE SPEED!", 290, 350, 10, pr.DARKGRAY)

    for i in range(MAX_FRAME_DELAY):
        if i < frame_delay:
            pr.draw_rectangle(190 + 21 * i, 300, 20, 20, pr.RED)
        pr.draw_rectangle_lines(190 + 21 * i, 300, 20, 20, pr.MAROON)

    pr.draw_texture(tex_scarfy_anim, pr.get_screen_width() // 2 - tex_scarfy_anim.width // 2, 140, pr.WHITE)

    pr.draw_text("(c) Scarfy sprite by Eiden Marsal", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
