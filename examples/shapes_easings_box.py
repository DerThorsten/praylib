"""raylib [shapes] example - easings box

Ported from raylib/examples/shapes/shapes_easings_box.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import math

import praylib as pr


# Easing functions from raylib's reasings.h
# t: current time, b: begin value, c: value variation, d: duration
def ease_sine_out(t, b, c, d):
    return c * math.sin(t / d * (math.pi / 2.0)) + b


def ease_circ_out(t, b, c, d):
    t = t / d - 1.0
    return c * math.sqrt(1.0 - t * t) + b


def ease_quad_out(t, b, c, d):
    t /= d
    return -c * t * (t - 2.0) + b


def ease_bounce_out(t, b, c, d):
    t /= d
    if t < 1.0 / 2.75:
        return c * (7.5625 * t * t) + b
    elif t < 2.0 / 2.75:
        t -= 1.5 / 2.75
        return c * (7.5625 * t * t + 0.75) + b
    elif t < 2.5 / 2.75:
        t -= 2.25 / 2.75
        return c * (7.5625 * t * t + 0.9375) + b
    else:
        t -= 2.625 / 2.75
        return c * (7.5625 * t * t + 0.984375) + b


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
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - easings box")


def reset():
    """Box variables to be animated with easings"""
    global rec, rotation, alpha, state, frames_counter
    rec = pr.Rectangle(pr.get_screen_width() / 2.0, -100, 100, 100)
    rotation = 0.0
    alpha = 1.0
    state = 0
    frames_counter = 0


reset()
pr.set_target_fps(60)


def frame(dt):
    global rotation, alpha, state, frames_counter

    # Update
    if state == 0:  # Move box down to center of screen
        frames_counter += 1

        # NOTE: Remember that 3rd parameter of easing function refers to
        # desired value variation, do not confuse it with expected final value!
        rec.y = ease_elastic_out(frames_counter, -100, pr.get_screen_height() / 2.0 + 100, 120)

        if frames_counter >= 120:
            frames_counter = 0
            state = 1
    elif state == 1:  # Scale box to an horizontal bar
        frames_counter += 1
        rec.height = ease_bounce_out(frames_counter, 100, -90, 120)
        rec.width = ease_bounce_out(frames_counter, 100, float(pr.get_screen_width()), 120)

        if frames_counter >= 120:
            frames_counter = 0
            state = 2
    elif state == 2:  # Rotate horizontal bar rectangle
        frames_counter += 1
        rotation = ease_quad_out(frames_counter, 0.0, 270.0, 240)

        if frames_counter >= 240:
            frames_counter = 0
            state = 3
    elif state == 3:  # Increase bar size to fill all screen
        frames_counter += 1
        rec.height = ease_circ_out(frames_counter, 10, float(pr.get_screen_width()), 120)

        if frames_counter >= 120:
            frames_counter = 0
            state = 4
    elif state == 4:  # Fade out animation
        frames_counter += 1
        alpha = ease_sine_out(frames_counter, 1.0, -1.0, 160)

        if frames_counter >= 160:
            frames_counter = 0
            state = 5

    # Reset animation at any moment
    if pr.is_key_pressed(pr.KEY_SPACE):
        reset()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_rectangle_pro(rec, (rec.width / 2, rec.height / 2), rotation, pr.fade(pr.BLACK, alpha))

    pr.draw_text("PRESS [SPACE] TO RESET BOX ANIMATION!", 10, pr.get_screen_height() - 25, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
