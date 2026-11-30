"""raylib [text] example - input box

Ported from raylib/examples/text/text_input_box.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

MAX_INPUT_CHARS = 9

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - input box")

name = ""
text_box = pr.Rectangle(SCREEN_WIDTH / 2.0 - 100, 180, 225, 50)
mouse_on_text = False
frames_counter = 0

pr.set_target_fps(60)


def frame(dt):
    global name, mouse_on_text, frames_counter

    mouse_on_text = pr.check_collision_point_rec(pr.get_mouse_position(), text_box)

    if mouse_on_text:
        # Set the window's cursor to the I-Beam
        pr.set_mouse_cursor(pr.MOUSE_CURSOR_IBEAM)

        # Get char pressed (unicode character) on the queue
        key = pr.get_char_pressed()

        # Check if more characters have been pressed on the same frame
        while key > 0:
            # NOTE: Only allow keys in range [32..125]
            if 32 <= key <= 125 and len(name) < MAX_INPUT_CHARS:
                name += chr(key)

            key = pr.get_char_pressed()  # Check next character in the queue

        if pr.is_key_pressed(pr.KEY_BACKSPACE):
            name = name[:-1]
    else:
        pr.set_mouse_cursor(pr.MOUSE_CURSOR_DEFAULT)

    frames_counter = frames_counter + 1 if mouse_on_text else 0

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("PLACE MOUSE OVER INPUT BOX!", 240, 140, 20, pr.GRAY)

    pr.draw_rectangle_rec(text_box, pr.LIGHTGRAY)
    border = pr.RED if mouse_on_text else pr.DARKGRAY
    pr.draw_rectangle_lines(int(text_box.x), int(text_box.y), int(text_box.width), int(text_box.height), border)

    pr.draw_text(name, int(text_box.x) + 5, int(text_box.y) + 8, 40, pr.MAROON)

    pr.draw_text(f"INPUT CHARS: {len(name)}/{MAX_INPUT_CHARS}", 315, 250, 20, pr.DARKGRAY)

    if mouse_on_text:
        if len(name) < MAX_INPUT_CHARS:
            # Draw blinking underscore char
            if (frames_counter // 20) % 2 == 0:
                pr.draw_text("_", int(text_box.x) + 8 + pr.measure_text(name, 40), int(text_box.y) + 12, 40, pr.MAROON)
        else:
            pr.draw_text("Press BACKSPACE to delete chars...", 230, 300, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
