"""raylib [shapes] example - clock of clocks

Ported from raylib/examples/shapes/shapes_clock_of_clocks.c (original by JP Mortiboys (@themushroompirates), zlib license).
"""
import time

import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - clock of clocks")

bg_color = pr.color_lerp(pr.DARKBLUE, pr.BLACK, 0.75)
hands_color = pr.color_lerp(pr.YELLOW, pr.RAYWHITE, 0.25)

CLOCK_FACE_SIZE = 24.0
CLOCK_FACE_SPACING = 8.0
SECTION_SPACING = 16.0

# (big hand, little hand) angles
TL = (0.0, 90.0)     # Top-left corner
TR = (90.0, 180.0)   # Top-right corner
BR = (180.0, 270.0)  # Bottom-right corner
BL = (0.0, 270.0)    # Bottom-left corner
HH = (0.0, 180.0)    # Horizontal line
VV = (90.0, 270.0)   # Vertical line
ZZ = (135.0, 135.0)  # Not relevant

DIGIT_ANGLES = [
    [TL, HH, HH, TR, VV, TL, TR, VV, VV, VV, VV, VV, VV, VV, VV, VV, VV, BL, BR, VV, BL, HH, HH, BR],  # 0
    [TL, HH, TR, ZZ, BL, TR, VV, ZZ, ZZ, VV, VV, ZZ, ZZ, VV, VV, ZZ, TL, BR, BL, TR, BL, HH, HH, BR],  # 1
    [TL, HH, HH, TR, BL, HH, TR, VV, TL, HH, BR, VV, VV, TL, HH, BR, VV, BL, HH, TR, BL, HH, HH, BR],  # 2
    [TL, HH, HH, TR, BL, HH, TR, VV, TL, HH, BR, VV, BL, HH, TR, VV, TL, HH, BR, VV, BL, HH, HH, BR],  # 3
    [TL, TR, TL, TR, VV, VV, VV, VV, VV, BL, BR, VV, BL, HH, TR, VV, ZZ, ZZ, VV, VV, ZZ, ZZ, BL, BR],  # 4
    [TL, HH, HH, TR, VV, TL, HH, BR, VV, BL, HH, TR, BL, HH, TR, VV, TL, HH, BR, VV, BL, HH, HH, BR],  # 5
    [TL, HH, HH, TR, VV, TL, HH, BR, VV, BL, HH, TR, VV, TL, TR, VV, VV, BL, BR, VV, BL, HH, HH, BR],  # 6
    [TL, HH, HH, TR, BL, HH, TR, VV, ZZ, ZZ, VV, VV, ZZ, ZZ, VV, VV, ZZ, ZZ, VV, VV, ZZ, ZZ, BL, BR],  # 7
    [TL, HH, HH, TR, VV, TL, TR, VV, VV, BL, BR, VV, VV, TL, TR, VV, VV, BL, BR, VV, BL, HH, HH, BR],  # 8
    [TL, HH, HH, TR, VV, TL, TR, VV, VV, BL, BR, VV, BL, HH, TR, VV, TL, HH, BR, VV, BL, HH, HH, BR],  # 9
]

# Time for the hands to move to the new position (in seconds); this must be <1s
HANDS_MOVE_DURATION = 0.5

prev_seconds = -1
current_angles = [[(0.0, 0.0)] * 24 for _ in range(6)]
src_angles = [[(0.0, 0.0)] * 24 for _ in range(6)]
dst_angles = [[(0.0, 0.0)] * 24 for _ in range(6)]

hands_move_timer = 0.0
hour_mode = 24

pr.set_target_fps(60)


def frame(dt):
    global prev_seconds, hands_move_timer, hour_mode

    # Update
    # Get the current time
    timeinfo = time.localtime()

    if timeinfo.tm_sec != prev_seconds:
        # The time has changed, so we need to move the hands to the new positions
        prev_seconds = timeinfo.tm_sec

        # Format the current time so we can access the individual digits
        clock_digits = f"{timeinfo.tm_hour % hour_mode:02d}{timeinfo.tm_min:02d}{timeinfo.tm_sec:02d}"

        # Fetch where we want all the hands to be
        for digit in range(6):
            for cell in range(24):
                sx, sy = current_angles[digit][cell]
                dst = DIGIT_ANGLES[int(clock_digits[digit])][cell]

                # Quick exception for 12h mode
                if digit == 0 and hour_mode == 12 and clock_digits[0] == "0":
                    dst = ZZ
                if sx > dst[0]:
                    sx -= 360.0
                if sy > dst[1]:
                    sy -= 360.0
                src_angles[digit][cell] = (sx, sy)
                dst_angles[digit][cell] = dst

        # Reset the timer
        hands_move_timer = -pr.get_frame_time()

    # Now let's animate all the hands if we need to
    if hands_move_timer < HANDS_MOVE_DURATION:
        # Increase the timer but don't go above the maximum
        hands_move_timer = min(max(hands_move_timer + pr.get_frame_time(), 0.0), HANDS_MOVE_DURATION)

        # Calculate the completion of the animation
        t = hands_move_timer / HANDS_MOVE_DURATION

        # A little cheeky smoothstep
        t = t * t * (3.0 - 2.0 * t)

        for digit in range(6):
            for cell in range(24):
                (sx, sy), (ex, ey) = src_angles[digit][cell], dst_angles[digit][cell]
                current_angles[digit][cell] = (sx + (ex - sx) * t, sy + (ey - sy) * t)

    # Handle input
    if pr.is_key_pressed(pr.KEY_SPACE):
        hour_mode = 36 - hour_mode  # Toggle between 12 and 24 hour mode with space

    # Draw
    pr.begin_drawing()
    pr.clear_background(bg_color)

    pr.draw_text(f"{hour_mode}-h mode, space to change", 10, 30, 20, pr.RAYWHITE)

    x_offset = 4.0

    for digit in range(6):
        for row in range(6):
            for col in range(4):
                centre = pr.Vector2(
                    x_offset + col * (CLOCK_FACE_SIZE + CLOCK_FACE_SPACING) + CLOCK_FACE_SIZE * 0.5,
                    100 + row * (CLOCK_FACE_SIZE + CLOCK_FACE_SPACING) + CLOCK_FACE_SIZE * 0.5,
                )

                pr.draw_ring(centre, CLOCK_FACE_SIZE * 0.5 - 2.0, CLOCK_FACE_SIZE * 0.5, 0, 360, 24, pr.DARKGRAY)

                big, little = current_angles[digit][row * 4 + col]
                # Big hand
                pr.draw_rectangle_pro((centre.x, centre.y, CLOCK_FACE_SIZE * 0.5 + 4.0, 4.0), (2.0, 2.0), big, hands_color)
                # Little hand
                pr.draw_rectangle_pro((centre.x, centre.y, CLOCK_FACE_SIZE * 0.5 + 2.0, 4.0), (2.0, 2.0), little, hands_color)

        x_offset += (CLOCK_FACE_SIZE + CLOCK_FACE_SPACING) * 4
        if digit % 2 == 1:
            pr.draw_ring((x_offset + 4.0, 160.0), 6.0, 8.0, 0.0, 360.0, 24, hands_color)
            pr.draw_ring((x_offset + 4.0, 225.0), 6.0, 8.0, 0.0, 360.0, 24, hands_color)
            x_offset += SECTION_SPACING

    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
