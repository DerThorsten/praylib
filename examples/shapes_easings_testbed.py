"""raylib [shapes] example - easings testbed

Ported from raylib/examples/shapes/shapes_easings_testbed.c (original by Juan Miguel López (@flashback-fx)
and Ramon Santamaria (@raysan5), zlib license). The easing functions are reasings.h's, in Python.
"""
import math

import praylib as pr

FONT_SIZE = 20

D_STEP = 20.0
D_STEP_FINE = 2.0
D_MIN = 1.0
D_MAX = 10000.0

PI = math.pi


# Like C's sqrtf() and powf(): NaN / inf instead of exceptions (with an unbounded t)
def sqrtf(x):
    return math.sqrt(x) if x >= 0.0 else math.nan


def pow2(x):
    try:
        return 2.0 ** x
    except OverflowError:
        return math.inf


# Easing functions (reasings.h): t = current time, b = begin value, c = change in value, d = duration
def ease_linear(t, b, c, d):
    return c * t / d + b


def ease_sine_in(t, b, c, d):
    return -c * math.cos(t / d * (PI / 2.0)) + c + b


def ease_sine_out(t, b, c, d):
    return c * math.sin(t / d * (PI / 2.0)) + b


def ease_sine_in_out(t, b, c, d):
    return -c / 2.0 * (math.cos(PI * t / d) - 1.0) + b


def ease_circ_in(t, b, c, d):
    t /= d
    return -c * (sqrtf(1.0 - t * t) - 1.0) + b


def ease_circ_out(t, b, c, d):
    t = t / d - 1.0
    return c * sqrtf(1.0 - t * t) + b


def ease_circ_in_out(t, b, c, d):
    t /= d / 2.0
    if t < 1.0:
        return -c / 2.0 * (sqrtf(1.0 - t * t) - 1.0) + b
    t -= 2.0
    return c / 2.0 * (sqrtf(1.0 - t * t) + 1.0) + b


def ease_cubic_in(t, b, c, d):
    t /= d
    return c * t * t * t + b


def ease_cubic_out(t, b, c, d):
    t = t / d - 1.0
    return c * (t * t * t + 1.0) + b


def ease_cubic_in_out(t, b, c, d):
    t /= d / 2.0
    if t < 1.0:
        return c / 2.0 * t * t * t + b
    t -= 2.0
    return c / 2.0 * (t * t * t + 2.0) + b


def ease_quad_in(t, b, c, d):
    t /= d
    return c * t * t + b


def ease_quad_out(t, b, c, d):
    t /= d
    return -c * t * (t - 2.0) + b


def ease_quad_in_out(t, b, c, d):
    t /= d / 2
    if t < 1:
        return (c / 2) * (t * t) + b
    return -c / 2.0 * ((t - 1.0) * (t - 3.0) - 1.0) + b


def ease_expo_in(t, b, c, d):
    return b if t == 0.0 else c * pow2(10.0 * (t / d - 1.0)) + b


def ease_expo_out(t, b, c, d):
    return b + c if t == d else c * (-pow2(-10.0 * t / d) + 1.0) + b


def ease_expo_in_out(t, b, c, d):
    if t == 0.0:
        return b
    if t == d:
        return b + c
    t /= d / 2.0
    if t < 1.0:
        return c / 2.0 * pow2(10.0 * (t - 1.0)) + b
    return c / 2.0 * (-pow2(-10.0 * (t - 1.0)) + 2.0) + b


def ease_back_in(t, b, c, d):
    s = 1.70158
    t /= d
    return c * t * t * ((s + 1.0) * t - s) + b


def ease_back_out(t, b, c, d):
    s = 1.70158
    t = t / d - 1.0
    return c * (t * t * ((s + 1.0) * t + s) + 1.0) + b


def ease_back_in_out(t, b, c, d):
    s = 1.70158 * 1.525
    t /= d / 2.0
    if t < 1.0:
        return c / 2.0 * (t * t * ((s + 1.0) * t - s)) + b
    t -= 2.0
    return c / 2.0 * (t * t * ((s + 1.0) * t + s) + 2.0) + b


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


def ease_bounce_in(t, b, c, d):
    return c - ease_bounce_out(d - t, 0.0, c, d) + b


def ease_bounce_in_out(t, b, c, d):
    if t < d / 2.0:
        return ease_bounce_in(t * 2.0, 0.0, c, d) * 0.5 + b
    return ease_bounce_out(t * 2.0 - d, 0.0, c, d) * 0.5 + c * 0.5 + b


def ease_elastic_in(t, b, c, d):
    if t == 0.0:
        return b
    t /= d
    if t == 1.0:
        return b + c
    p = d * 0.3
    s = p / 4.0
    t -= 1.0
    post_fix = c * pow2(10.0 * t)
    return -(post_fix * math.sin((t * d - s) * (2.0 * PI) / p)) + b


def ease_elastic_out(t, b, c, d):
    if t == 0.0:
        return b
    t /= d
    if t == 1.0:
        return b + c
    p = d * 0.3
    s = p / 4.0
    return c * pow2(-10.0 * t) * math.sin((t * d - s) * (2.0 * PI) / p) + c + b


def ease_elastic_in_out(t, b, c, d):
    if t == 0.0:
        return b
    t /= d / 2.0
    if t == 2.0:
        return b + c
    p = d * (0.3 * 1.5)
    s = p / 4.0
    if t < 1.0:
        t -= 1.0
        post_fix = c * pow2(10.0 * t)
        return -0.5 * (post_fix * math.sin((t * d - s) * (2.0 * PI) / p)) + b
    t -= 1.0
    post_fix = c * pow2(-10.0 * t)
    return post_fix * math.sin((t * d - s) * (2.0 * PI) / p) * 0.5 + c + b


def no_ease(t, b, c, d):
    """Used when "no easing" is selected for any axis: ignores all parameters besides b"""
    return b


# Easing functions reference data: (name, function)
EASINGS = [
    ("EaseLinearNone", ease_linear),
    ("EaseLinearIn", ease_linear),
    ("EaseLinearOut", ease_linear),
    ("EaseLinearInOut", ease_linear),
    ("EaseSineIn", ease_sine_in),
    ("EaseSineOut", ease_sine_out),
    ("EaseSineInOut", ease_sine_in_out),
    ("EaseCircIn", ease_circ_in),
    ("EaseCircOut", ease_circ_out),
    ("EaseCircInOut", ease_circ_in_out),
    ("EaseCubicIn", ease_cubic_in),
    ("EaseCubicOut", ease_cubic_out),
    ("EaseCubicInOut", ease_cubic_in_out),
    ("EaseQuadIn", ease_quad_in),
    ("EaseQuadOut", ease_quad_out),
    ("EaseQuadInOut", ease_quad_in_out),
    ("EaseExpoIn", ease_expo_in),
    ("EaseExpoOut", ease_expo_out),
    ("EaseExpoInOut", ease_expo_in_out),
    ("EaseBackIn", ease_back_in),
    ("EaseBackOut", ease_back_out),
    ("EaseBackInOut", ease_back_in_out),
    ("EaseBounceOut", ease_bounce_out),
    ("EaseBounceIn", ease_bounce_in),
    ("EaseBounceInOut", ease_bounce_in_out),
    ("EaseElasticIn", ease_elastic_in),
    ("EaseElasticOut", ease_elastic_out),
    ("EaseElasticInOut", ease_elastic_in_out),
    ("None", no_ease),
]
EASING_NONE = len(EASINGS) - 1

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - easings testbed")

ball_position = pr.Vector2(100.0, 100.0)

t = 0.0          # Current time (in any unit measure, but same unit as duration)
d = 300.0        # Total time it should take to complete (duration)
paused = True
bounded_t = True  # If true, t will stop when d >= td, otherwise t will keep adding td to its value every loop

easing_x = EASING_NONE  # Easing selected for x axis
easing_y = EASING_NONE  # Easing selected for y axis

pr.set_target_fps(60)


def frame(dt):
    global t, d, paused, bounded_t, easing_x, easing_y

    # Update
    if pr.is_key_pressed(pr.KEY_T):
        bounded_t = not bounded_t

    # Choose easing for the X axis
    if pr.is_key_pressed(pr.KEY_RIGHT):
        easing_x = (easing_x + 1) % (EASING_NONE + 1)
    elif pr.is_key_pressed(pr.KEY_LEFT):
        easing_x = (easing_x - 1) % (EASING_NONE + 1)

    # Choose easing for the Y axis
    if pr.is_key_pressed(pr.KEY_DOWN):
        easing_y = (easing_y + 1) % (EASING_NONE + 1)
    elif pr.is_key_pressed(pr.KEY_UP):
        easing_y = (easing_y - 1) % (EASING_NONE + 1)

    # Change d (duration) value
    if pr.is_key_pressed(pr.KEY_W) and d < D_MAX - D_STEP:
        d += D_STEP
    elif pr.is_key_pressed(pr.KEY_Q) and d > D_MIN + D_STEP:
        d -= D_STEP

    if pr.is_key_down(pr.KEY_S) and d < D_MAX - D_STEP_FINE:
        d += D_STEP_FINE
    elif pr.is_key_down(pr.KEY_A) and d > D_MIN + D_STEP_FINE:
        d -= D_STEP_FINE

    # Play, pause and restart controls
    if (pr.is_key_pressed(pr.KEY_SPACE) or pr.is_key_pressed(pr.KEY_T)
            or pr.is_key_pressed(pr.KEY_RIGHT) or pr.is_key_pressed(pr.KEY_LEFT)
            or pr.is_key_pressed(pr.KEY_DOWN) or pr.is_key_pressed(pr.KEY_UP)
            or pr.is_key_pressed(pr.KEY_W) or pr.is_key_pressed(pr.KEY_Q)
            or pr.is_key_down(pr.KEY_S) or pr.is_key_down(pr.KEY_A)
            or (pr.is_key_pressed(pr.KEY_ENTER) and bounded_t and t >= d)):
        t = 0.0
        ball_position.x = 100.0
        ball_position.y = 100.0
        paused = True

    if pr.is_key_pressed(pr.KEY_ENTER):
        paused = not paused

    # Movement computation
    if not paused and ((bounded_t and t < d) or not bounded_t):
        ball_position.x = EASINGS[easing_x][1](t, 100.0, 700.0 - 170.0, d)
        ball_position.y = EASINGS[easing_y][1](t, 100.0, 400.0 - 170.0, d)
        t += 1.0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw information text
    pr.draw_text(f"Easing x: {EASINGS[easing_x][0]}", 20, FONT_SIZE, FONT_SIZE, pr.LIGHTGRAY)
    pr.draw_text(f"Easing y: {EASINGS[easing_y][0]}", 20, FONT_SIZE * 2, FONT_SIZE, pr.LIGHTGRAY)
    pr.draw_text(f"t ({'b' if bounded_t else 'u'}) = {t:.2f} d = {d:.2f}", 20, FONT_SIZE * 3, FONT_SIZE, pr.LIGHTGRAY)

    # Draw instructions text
    h = pr.get_screen_height()
    pr.draw_text("Use ENTER to play or pause movement, use SPACE to restart", 20, h - FONT_SIZE * 2, FONT_SIZE, pr.LIGHTGRAY)
    pr.draw_text("Use Q and W or A and S keys to change duration", 20, h - FONT_SIZE * 3, FONT_SIZE, pr.LIGHTGRAY)
    pr.draw_text("Use LEFT or RIGHT keys to choose easing for the x axis", 20, h - FONT_SIZE * 4, FONT_SIZE, pr.LIGHTGRAY)
    pr.draw_text("Use UP or DOWN keys to choose easing for the y axis", 20, h - FONT_SIZE * 5, FONT_SIZE, pr.LIGHTGRAY)

    # Draw ball
    pr.draw_circle_v(ball_position, 16.0, pr.MAROON)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
