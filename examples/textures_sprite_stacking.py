"""raylib [textures] example - sprite stacking

Ported from raylib/examples/textures/textures_sprite_stacking.c (original by Robin, zlib license).
Redbooth model (c) 2017-2025 @kluchek under https://creativecommons.org/licenses/by/4.0/
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - sprite stacking")

stack_scale = 3.0  # Overall scale of the stacked sprite
stack_spacing = 2.0  # Vertical spacing between each layer
stack_count = 122  # Number of layers, used for calculating the size of a single slice

# booth.png is 112x11468: too tall for a GPU texture in the browser (WebGL max texture size),
# so the slices are split into several textures of at most 4096 pixels height
booth_image = pr.load_image(str(RESOURCES / "booth.png"))
frame_width = booth_image.width
frame_height = booth_image.height // stack_count
slices_per_part = 4096 // frame_height
booth_parts = []
for first in range(0, stack_count, slices_per_part):
    count = min(slices_per_part, stack_count - first)
    part = pr.image_from_image(booth_image, (0, first * frame_height, frame_width, count * frame_height))
    booth_parts.append(pr.load_texture_from_image(part))
    pr.unload_image(part)
pr.unload_image(booth_image)
rotation_speed = 30.0  # Stacked sprites rotation speed
rotation = 0.0  # Current rotation of the stacked sprite
SPEED_CHANGE = 0.25  # Amount speed will change by when the user presses A/D

pr.set_target_fps(60)


def frame(dt):
    global stack_spacing, rotation_speed, rotation

    # Use mouse wheel to affect stack separation
    stack_spacing += pr.get_mouse_wheel_move() * 0.1
    stack_spacing = min(max(stack_spacing, 0), 5)

    # Add a positive/negative offset to spin right/left at different speeds
    if pr.is_key_down(pr.KEY_LEFT) or pr.is_key_down(pr.KEY_A):
        rotation_speed -= SPEED_CHANGE
    if pr.is_key_down(pr.KEY_RIGHT) or pr.is_key_down(pr.KEY_D):
        rotation_speed += SPEED_CHANGE

    rotation += rotation_speed * pr.get_frame_time()

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Get the scaled resolution to draw at
    scaled_width = frame_width * stack_scale
    scaled_height = frame_height * stack_scale

    # Draw the stacked sprite, rotated to the correct angle, with an vertical offset applied based on its y location
    for i in range(stack_count - 1, -1, -1):
        # Center vertically
        part, row = divmod(i, slices_per_part)
        source = (0, row * frame_height, frame_width, frame_height)
        dest = (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + i * stack_spacing - stack_spacing * stack_count / 2,
                scaled_width, scaled_height)
        origin = (scaled_width / 2, scaled_height / 2)

        pr.draw_texture_pro(booth_parts[part], source, dest, origin, rotation, pr.WHITE)

    pr.draw_text("A/D to spin\nmouse wheel to change separation (aka 'angle')", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text(f"current spacing: {stack_spacing:.1f}", 10, 50, 20, pr.DARKGRAY)
    pr.draw_text(f"current speed: {rotation_speed:.2f}", 10, 70, 20, pr.DARKGRAY)
    pr.draw_text("redbooth model (c) kluchek under cc 4.0", 10, 420, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
