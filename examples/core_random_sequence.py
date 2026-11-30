"""raylib [core] example - random sequence

Ported from raylib/examples/core/core_random_sequence.c (original by Dalton Overmyer, zlib license).

LoadRandomSequence() is not bound: python's random.sample does the same.
"""
import random
from dataclasses import dataclass

import praylib as pr
from praylib import raymath


@dataclass
class ColorRect:
    color: pr.Color
    rect: pr.Rectangle


def generate_random_color():
    return pr.Color(pr.get_random_value(0, 255), pr.get_random_value(0, 255), pr.get_random_value(0, 255), 255)


def generate_random_color_rect_sequence(rect_count, rect_width, screen_width, screen_height):
    seq = random.sample(range(rect_count), rect_count)
    rect_seq_width = rect_count * rect_width
    start_x = (screen_width - rect_seq_width) * 0.5

    rectangles = []
    for i in range(rect_count):
        rect_height = int(raymath.remap(seq[i], 0, rect_count - 1, 0, screen_height))
        rect = pr.Rectangle(start_x + i * rect_width, screen_height - rect_height, rect_width, rect_height)
        rectangles.append(ColorRect(generate_random_color(), rect))
    return rectangles


def shuffle_color_rect_sequence(rectangles):
    seq = random.sample(range(len(rectangles)), len(rectangles))
    for i1, i2 in enumerate(seq):
        r1, r2 = rectangles[i1], rectangles[i2]
        # Swap only the color and height
        r1.color, r2.color = r2.color, r1.color
        r1.rect.height, r2.rect.height = r2.rect.height, r1.rect.height
        r1.rect.y, r2.rect.y = r2.rect.y, r1.rect.y


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - random sequence")

rect_count = 20
rectangles = generate_random_color_rect_sequence(rect_count, SCREEN_WIDTH / rect_count, SCREEN_WIDTH, 0.75 * SCREEN_HEIGHT)

pr.set_target_fps(60)


def frame(dt):
    global rect_count, rectangles
    # Update
    if pr.is_key_pressed(pr.KEY_SPACE):
        shuffle_color_rect_sequence(rectangles)

    if pr.is_key_pressed(pr.KEY_UP):
        rect_count += 1
        # Re-generate random sequence with new count
        rectangles = generate_random_color_rect_sequence(rect_count, SCREEN_WIDTH / rect_count, SCREEN_WIDTH, 0.75 * SCREEN_HEIGHT)

    if pr.is_key_pressed(pr.KEY_DOWN) and rect_count >= 4:
        rect_count -= 1
        # Re-generate random sequence with new count
        rectangles = generate_random_color_rect_sequence(rect_count, SCREEN_WIDTH / rect_count, SCREEN_WIDTH, 0.75 * SCREEN_HEIGHT)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for r in rectangles:
        pr.draw_rectangle_rec(r.rect, r.color)

    pr.draw_text("Press SPACE to shuffle the current sequence", 10, SCREEN_HEIGHT - 96, 20, pr.BLACK)
    pr.draw_text("Press UP to add a rectangle and generate a new sequence", 10, SCREEN_HEIGHT - 64, 20, pr.BLACK)
    pr.draw_text("Press DOWN to remove a rectangle and generate a new sequence", 10, SCREEN_HEIGHT - 32, 20, pr.BLACK)
    pr.draw_text(f"Count: {rect_count} rectangles", 10, 10, 20, pr.MAROON)
    pr.draw_fps(SCREEN_WIDTH - 80, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
