"""raylib [shapes] example - easings rectangles

Ported from raylib/examples/shapes/shapes_easings_rectangles.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import math

import praylib as pr

RECS_WIDTH = 50
RECS_HEIGHT = 50

MAX_RECS_X = 800 // RECS_WIDTH
MAX_RECS_Y = 450 // RECS_HEIGHT

PLAY_TIME_IN_FRAMES = 240  # At 60 fps = 4 seconds


# Easing functions from raylib's reasings.h
# t: current time, b: begin value, c: value variation, d: duration
def ease_linear_in(t, b, c, d):
    return c * t / d + b


def ease_circ_out(t, b, c, d):
    t = t / d - 1.0
    return c * math.sqrt(1.0 - t * t) + b


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - easings rectangles")

recs = [pr.Rectangle(RECS_WIDTH / 2.0 + RECS_WIDTH * x, RECS_HEIGHT / 2.0 + RECS_HEIGHT * y, RECS_WIDTH, RECS_HEIGHT)
        for y in range(MAX_RECS_Y) for x in range(MAX_RECS_X)]

rotation = 0.0
frames_counter = 0
state = 0  # Rectangles animation state: 0-Playing, 1-Finished

pr.set_target_fps(60)


def frame(dt):
    global rotation, frames_counter, state

    # Update
    if state == 0:
        frames_counter += 1

        # All rectangles share the same size
        height = max(ease_circ_out(frames_counter, RECS_HEIGHT, -RECS_HEIGHT, PLAY_TIME_IN_FRAMES), 0)
        width = max(ease_circ_out(frames_counter, RECS_WIDTH, -RECS_WIDTH, PLAY_TIME_IN_FRAMES), 0)
        for rec in recs:
            rec.height = height
            rec.width = width

        if height == 0 and width == 0:
            state = 1  # Finish playing

        rotation = ease_linear_in(frames_counter, 0.0, 360.0, PLAY_TIME_IN_FRAMES)
    elif state == 1 and pr.is_key_pressed(pr.KEY_SPACE):
        # When animation has finished, press space to restart
        frames_counter = 0
        for rec in recs:
            rec.height = RECS_HEIGHT
            rec.width = RECS_WIDTH
        state = 0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if state == 0:
        for rec in recs:
            pr.draw_rectangle_pro(rec, (rec.width / 2, rec.height / 2), rotation, pr.RED)
    elif state == 1:
        pr.draw_text("PRESS [SPACE] TO PLAY AGAIN!", 240, 200, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
