"""raylib [core] example - scissor test

Ported from raylib/examples/core/core_scissor_test.c (original by Chris Dill, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - scissor test")

scissor_area = pr.Rectangle(0, 0, 300, 300)
scissor_mode = True

pr.set_target_fps(60)


def frame(dt):
    global scissor_mode
    # Update
    if pr.is_key_pressed(pr.KEY_S):
        scissor_mode = not scissor_mode

    # Centre the scissor area around the mouse position
    scissor_area.x = pr.get_mouse_x() - scissor_area.width / 2
    scissor_area.y = pr.get_mouse_y() - scissor_area.height / 2

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if scissor_mode:
        pr.begin_scissor_mode(int(scissor_area.x), int(scissor_area.y), int(scissor_area.width), int(scissor_area.height))

    # Draw full screen rectangle and some text
    # NOTE: Only part defined by scissor area will be rendered
    pr.draw_rectangle(0, 0, pr.get_screen_width(), pr.get_screen_height(), pr.RED)
    pr.draw_text("Move the mouse around to reveal this text!", 190, 200, 20, pr.LIGHTGRAY)

    if scissor_mode:
        pr.end_scissor_mode()

    pr.draw_rectangle_lines_ex(scissor_area, 1, pr.BLACK)
    pr.draw_text("Press S to toggle scissor test", 10, 10, 20, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
