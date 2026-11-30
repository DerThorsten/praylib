"""raylib [core] example - input mouse

Ported from raylib/examples/core/core_input_mouse.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - input mouse")

ball_position = pr.Vector2(-100.0, -100.0)
ball_color = pr.DARKBLUE

# Mouse buttons and the ball color they select
BUTTON_COLORS = [
    (pr.MOUSE_BUTTON_LEFT, pr.MAROON),
    (pr.MOUSE_BUTTON_MIDDLE, pr.LIME),
    (pr.MOUSE_BUTTON_RIGHT, pr.DARKBLUE),
    (pr.MOUSE_BUTTON_SIDE, pr.PURPLE),
    (pr.MOUSE_BUTTON_EXTRA, pr.YELLOW),
    (pr.MOUSE_BUTTON_FORWARD, pr.ORANGE),
    (pr.MOUSE_BUTTON_BACK, pr.BEIGE),
]

pr.set_target_fps(60)


def frame(dt):
    global ball_position, ball_color

    # Update
    if pr.is_key_pressed(pr.KEY_H):
        if pr.is_cursor_hidden():
            pr.show_cursor()
        else:
            pr.hide_cursor()

    ball_position = pr.get_mouse_position()

    for button, color in BUTTON_COLORS:
        if pr.is_mouse_button_pressed(button):
            ball_color = color
            break

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_circle_v(ball_position, 40, ball_color)

    pr.draw_text("move ball with mouse and click mouse button to change color", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text("Press 'H' to toggle cursor visibility", 10, 30, 20, pr.DARKGRAY)

    if pr.is_cursor_hidden():
        pr.draw_text("CURSOR HIDDEN", 20, 60, 20, pr.RED)
    else:
        pr.draw_text("CURSOR VISIBLE", 20, 60, 20, pr.LIME)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
