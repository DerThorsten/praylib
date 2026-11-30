"""raylib [text] example - words alignment

Ported from raylib/examples/text/text_words_alignment.c (original by JP Mortiboys, zlib license).
"""
import praylib as pr
from praylib import raymath

# Text alignment: 0 = left / top, 1 = centre / middle, 2 = right / bottom
TEXT_ALIGN_NAME_H = ["Left", "Centre", "Right"]
TEXT_ALIGN_NAME_V = ["Top", "Middle", "Bottom"]

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - words alignment")

# Define the rectangle we will draw the text in
text_container_rect = pr.Rectangle(SCREEN_WIDTH / 2 - SCREEN_WIDTH / 4, SCREEN_HEIGHT / 2 - SCREEN_HEIGHT / 3,
                                   SCREEN_WIDTH / 2, SCREEN_HEIGHT * 2 / 3)

# Define the text we're going to draw in the rectangle
words = "raylib is a simple and easy-to-use library to enjoy videogames programming".split(" ")

# Initialize the font size we're going to use
font_size = 40

# And of course the font...
font = pr.get_font_default()

# Initialize the alignment variables
h_align = 1  # TEXT_ALIGN_CENTRE
v_align = 1  # TEXT_ALIGN_MIDDLE

pr.set_target_fps(60)


def frame(dt):
    global h_align, v_align

    if pr.is_key_pressed(pr.KEY_LEFT):
        h_align = max(h_align - 1, 0)
    if pr.is_key_pressed(pr.KEY_RIGHT):
        h_align = min(h_align + 1, 2)
    if pr.is_key_pressed(pr.KEY_UP):
        v_align = max(v_align - 1, 0)
    if pr.is_key_pressed(pr.KEY_DOWN):
        v_align = min(v_align + 1, 2)

    # One word per second
    word_index = int(pr.get_time()) % len(words)

    pr.begin_drawing()
    pr.clear_background(pr.DARKBLUE)

    pr.draw_text("Use Arrow Keys to change the text alignment", 20, 20, 20, pr.LIGHTGRAY)
    pr.draw_text(f"Alignment: Horizontal = {TEXT_ALIGN_NAME_H[h_align]}, Vertical = {TEXT_ALIGN_NAME_V[v_align]}",
                 20, 40, 20, pr.LIGHTGRAY)

    pr.draw_rectangle_rec(text_container_rect, pr.BLUE)

    # Get the size of the text to draw
    text_size = pr.measure_text_ex(font, words[word_index], font_size, font_size * 0.1)

    # Calculate the top-left text position based on the rectangle and alignment
    text_pos = (
        text_container_rect.x + raymath.lerp(0.0, text_container_rect.width - text_size.x, h_align * 0.5),
        text_container_rect.y + raymath.lerp(0.0, text_container_rect.height - text_size.y, v_align * 0.5),
    )

    # Draw the text
    pr.draw_text_ex(font, words[word_index], text_pos, font_size, font_size * 0.1, pr.RAYWHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
