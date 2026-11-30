"""raylib [shapes] example - mouse trail

Ported from raylib/examples/shapes/shapes_mouse_trail.c (original by Balamurugan R (@Bala050814), zlib license).
"""
from collections import deque

import praylib as pr

# Define the maximum number of positions to store in the trail
MAX_TRAIL_LENGTH = 30

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - mouse trail")

# History of mouse positions (our fixed-size queue): the newest first, the oldest is dropped
trail_positions = deque(maxlen=MAX_TRAIL_LENGTH)

pr.set_target_fps(60)


def frame(dt):
    # Update
    mouse_position = pr.get_mouse_position()

    # Store the new, current mouse position at the start of the queue
    trail_positions.appendleft(mouse_position)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    # Draw the trail by looping through the history
    for i, position in enumerate(trail_positions):
        # Skip the origin (no mouse position yet)
        if position.x != 0.0 or position.y != 0.0:
            # Calculate relative trail strength (ratio is near 1.0 for new, near 0.0 for old)
            ratio = (MAX_TRAIL_LENGTH - i) / MAX_TRAIL_LENGTH

            # Fade effect: oldest positions are more transparent (alpha is 0.5 to 1.0 based on ratio)
            trail_color = pr.fade(pr.SKYBLUE, ratio * 0.5 + 0.5)

            # Size effect: oldest positions are smaller
            trail_radius = 15.0 * ratio

            pr.draw_circle_v(position, trail_radius, trail_color)

    # Draw a distinct white circle for the current mouse position
    pr.draw_circle_v(mouse_position, 15.0, pr.WHITE)

    pr.draw_text("Move the mouse to see the trail effect!", 10, SCREEN_HEIGHT - 30, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
