"""raylib [text] example - animations

Ported from raylib/examples/text/text_animations.c (original by Gabriel Piangers, zlib license).
"""
import math
from dataclasses import dataclass

import praylib as pr
from praylib import raymath

TEXT_SPACING = 4


# Easing functions (from reasings.h): t current time, b start value, c change, d duration
def ease_linear_none(t, b, c, d):
    return c * t / d + b


def ease_sine_in(t, b, c, d):
    return -c * math.cos(t / d * (math.pi / 2.0)) + c + b


def ease_sine_out(t, b, c, d):
    return c * math.sin(t / d * (math.pi / 2.0)) + b


def ease_sine_in_out(t, b, c, d):
    return (-c / 2.0) * (math.cos(math.pi * t / d) - 1.0) + b


# Animated text type
@dataclass
class AnimatedText:
    text: str          # Text to animate
    position: tuple    # Text position on screen
    delta: float       # Intensity of the effect (does not apply for flashing)
    offset: float      # Time offset (in frames) between each char
    duration: float    # Time duration (in frames) of the animation


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - animations")

animations = ["Waving", "Flashing", "Shaking"]
current_animation = 0

text = AnimatedText("This is an animated text!", (200, 250), 24.0, 6, 60)
frame_count = 0

pr.set_target_fps(60)


def frame(dt):
    global current_animation, frame_count

    frame_count += 1

    if pr.is_key_pressed(pr.KEY_S):
        text.delta = raymath.clamp(text.delta - 2.0, 10.0, 60.0)
    elif pr.is_key_pressed(pr.KEY_W):
        text.delta = raymath.clamp(text.delta + 2.0, 10.0, 60.0)
    if pr.is_key_pressed(pr.KEY_A):
        text.duration = int(raymath.clamp(text.duration - 5.0, 20.0, 120.0))
    elif pr.is_key_pressed(pr.KEY_D):
        text.duration = int(raymath.clamp(text.duration + 5.0, 20.0, 120.0))
    if pr.is_key_pressed(pr.KEY_Z):
        text.offset = raymath.clamp(text.offset - 1.0, 0.0, 15.0)
    elif pr.is_key_pressed(pr.KEY_X):
        text.offset = raymath.clamp(text.offset + 1.0, 0.0, 15.0)
    if pr.is_key_pressed(pr.KEY_Q):
        current_animation = (current_animation - 1) % len(animations)
    elif pr.is_key_pressed(pr.KEY_E):
        current_animation = (current_animation + 1) % len(animations)

    # NOTE: Calculating every glyph position by its width
    pos_x, pos_y = text.position
    glyph_position = []
    glyph_alpha = []
    offset_x = 0
    for ch in text.text:
        glyph_position.append([pos_x + offset_x, pos_y])
        glyph_alpha.append(255)
        offset_x += pr.measure_text(ch, 30) + TEXT_SPACING

    for i in range(len(text.text)):
        time = float(int(frame_count + i * text.offset) % int(text.duration))

        if current_animation == 0:  # Waving animation
            if time < text.duration / 2:
                glyph_position[i][1] = ease_sine_in(time, pos_y, text.delta, text.duration)
            else:
                glyph_position[i][1] = ease_sine_out(time, pos_y + text.delta, -text.delta, text.duration)
        elif current_animation == 1:  # Flashing animation
            glyph_alpha[i] = int(ease_sine_in_out(time, 255.0, -255.0, text.duration))
        elif current_animation == 2:  # Shaking animation
            delta_x = float(pr.get_random_value(int(-text.delta / 10), int(text.delta / 10)))
            delta_y = float(pr.get_random_value(int(-text.delta / 10), int(text.delta / 10)))
            half = text.duration / 2

            if time < half:
                glyph_position[i][0] = ease_linear_none(time, glyph_position[i][0], delta_x, half)
                glyph_position[i][1] = ease_linear_none(time, pos_y, delta_y, half)
            else:
                glyph_position[i][0] = ease_linear_none(time - half, glyph_position[i][0] + delta_x, -delta_x, half)
                glyph_position[i][1] = ease_linear_none(time - half, pos_y + delta_y, -delta_y, half)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text(f"Duration (A | D): {int(text.duration)}", 20, 20, 20, pr.GRAY)
    pr.draw_text(f"Delta (W | S): {text.delta:.1f}", 20, 50, 20, pr.GRAY)
    pr.draw_text(f"Offset (Z | X): {text.offset:.1f}", 20, 80, 20, pr.GRAY)
    pr.draw_text(f"Curent Animation (Q | E): {animations[current_animation]}", 20, 110, 20, pr.GRAY)

    font = pr.get_font_default()
    for ch, position, alpha in zip(text.text, glyph_position, glyph_alpha):
        # NOTE: Drawing text glyph by glyph, so, spacing is actually not used
        pr.draw_text_ex(font, ch, position, font.base_size * 3.0, 0, pr.Color(200, 122, 255, alpha))

    pr.end_drawing()


pr.set_main_loop_callback(frame)
