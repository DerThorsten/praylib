"""raylib [shapes] example - easings ball

Ported from raylib/examples/shapes/shapes_easings_ball.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import math

import praylib as pr


# Easing functions from raylib's reasings.h
# t: current time, b: begin value, c: value variation, d: duration
def ease_cubic_out(t, b, c, d):
    t = t / d - 1.0
    return c * (t * t * t + 1.0) + b


def ease_elastic_in(t, b, c, d):
    if t == 0.0:
        return b
    t /= d
    if t == 1.0:
        return b + c
    p = d * 0.3
    s = p / 4.0
    t -= 1.0
    return -(c * 2.0 ** (10.0 * t) * math.sin((t * d - s) * (2.0 * math.pi) / p)) + b


def ease_elastic_out(t, b, c, d):
    if t == 0.0:
        return b
    t /= d
    if t == 1.0:
        return b + c
    p = d * 0.3
    s = p / 4.0
    return c * 2.0 ** (-10.0 * t) * math.sin((t * d - s) * (2.0 * math.pi) / p) + c + b


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - easings ball")

# Ball variable value to be animated with easings
ball_position_x = -100
ball_radius = 20
ball_alpha = 0.0

state = 0
frames_counter = 0

pr.set_target_fps(60)


def frame(dt):
    global ball_position_x, ball_radius, ball_alpha, state, frames_counter

    # Update
    if state == 0:  # Move ball position X with easing
        frames_counter += 1
        ball_position_x = int(ease_elastic_out(frames_counter, -100, SCREEN_WIDTH / 2.0 + 100, 120))

        if frames_counter >= 120:
            frames_counter = 0
            state = 1
    elif state == 1:  # Increase ball radius with easing
        frames_counter += 1
        ball_radius = int(ease_elastic_in(frames_counter, 20, 500, 200))

        if frames_counter >= 200:
            frames_counter = 0
            state = 2
    elif state == 2:  # Change ball alpha with easing (background color blending)
        frames_counter += 1
        ball_alpha = ease_cubic_out(frames_counter, 0.0, 1.0, 200)

        if frames_counter >= 200:
            frames_counter = 0
            state = 3
    elif state == 3:  # Reset state to play again
        if pr.is_key_pressed(pr.KEY_ENTER):
            # Reset required variables to play again
            ball_position_x = -100
            ball_radius = 20
            ball_alpha = 0.0
            state = 0

    if pr.is_key_pressed(pr.KEY_R):
        frames_counter = 0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if state >= 2:
        pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, pr.GREEN)
    pr.draw_circle(ball_position_x, 200, float(ball_radius), pr.fade(pr.RED, 1.0 - ball_alpha))

    if state == 3:
        pr.draw_text("PRESS [ENTER] TO PLAY AGAIN!", 240, 200, 20, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
