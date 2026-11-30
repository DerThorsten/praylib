"""raylib [core] example - clipboard text

Ported from raylib/examples/core/core_clipboard_text.c (original by Ananth S, zlib license).
"""
import praylib as pr
from praylib import gui

# Define some sample texts
SAMPLE_TEXTS = [
    "Hello from raylib!",
    "The quick brown fox jumps over the lazy dog",
    "Clipboard operations are useful!",
    "raylib is a simple and easy-to-use library",
    "Copy and paste me!",
]

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - clipboard text")

clipboard_text = None
input_buffer = "Hello from raylib!"  # Random initial string

# UI required variables
text_box_edit_mode = False

btn_cut_pressed = False
btn_copy_pressed = False
btn_paste_pressed = False
btn_clear_pressed = False
btn_random_pressed = False

# Set UI style
gui.set_style(gui.DEFAULT, gui.TEXT_SIZE, 20)
gui.set_icon_scale(2)

pr.set_target_fps(60)


def frame(dt):
    global clipboard_text, input_buffer, text_box_edit_mode
    global btn_cut_pressed, btn_copy_pressed, btn_paste_pressed, btn_clear_pressed, btn_random_pressed
    # Update
    # Handle button interactions
    if btn_cut_pressed:
        pr.set_clipboard_text(input_buffer)
        clipboard_text = pr.get_clipboard_text()
        input_buffer = ""

    if btn_copy_pressed:
        pr.set_clipboard_text(input_buffer)  # Copy text to clipboard
        clipboard_text = pr.get_clipboard_text()  # Get text from clipboard

    if btn_paste_pressed:
        # Paste text from clipboard
        clipboard_text = pr.get_clipboard_text()
        if clipboard_text is not None:
            input_buffer = clipboard_text

    if btn_clear_pressed:
        input_buffer = ""

    if btn_random_pressed:
        # Get random text from sample list
        input_buffer = SAMPLE_TEXTS[pr.get_random_value(0, len(SAMPLE_TEXTS) - 1)]

    # Quick cut/copy/paste with keyboard shortcuts
    if pr.is_key_down(pr.KEY_LEFT_CONTROL) or pr.is_key_down(pr.KEY_RIGHT_CONTROL):
        if pr.is_key_pressed(pr.KEY_X):
            pr.set_clipboard_text(input_buffer)
            input_buffer = ""

        if pr.is_key_pressed(pr.KEY_C):
            pr.set_clipboard_text(input_buffer)

        if pr.is_key_pressed(pr.KEY_V):
            clipboard_text = pr.get_clipboard_text()
            if clipboard_text is not None:
                input_buffer = clipboard_text

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw instructions
    gui.label((50, 20, 700, 36), "Use the BUTTONS or KEY SHORTCUTS:")
    pr.draw_text("[CTRL+X] - CUT | [CTRL+C] COPY | [CTRL+V] | PASTE", 50, 60, 20, pr.MAROON)

    # Draw text box
    result, input_buffer = gui.text_box((50, 120, 652, 40), input_buffer, 256, text_box_edit_mode)
    if result:
        text_box_edit_mode = not text_box_edit_mode

    # Random text button
    btn_random_pressed = gui.button((50 + 652 + 8, 120, 40, 40), "#77#")

    # Draw buttons
    btn_cut_pressed = gui.button((50, 180, 158, 40), "#17#CUT")
    btn_copy_pressed = gui.button((50 + 165, 180, 158, 40), "#16#COPY")
    btn_paste_pressed = gui.button((50 + 165 * 2, 180, 158, 40), "#18#PASTE")
    btn_clear_pressed = gui.button((50 + 165 * 3, 180, 158, 40), "#143#CLEAR")

    # Draw clipboard status
    gui.set_state(gui.STATE_DISABLED)
    gui.label((50, 260, 700, 40), "Clipboard current text data:")
    gui.set_style(gui.TEXTBOX, gui.TEXT_READONLY, 1)
    gui.text_box((50, 300, 700, 40), clipboard_text or "", 256, False)
    gui.set_style(gui.TEXTBOX, gui.TEXT_READONLY, 0)
    gui.label((50, 360, 700, 40), "Try copying text from other applications and pasting here!")
    gui.set_state(gui.STATE_NORMAL)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
