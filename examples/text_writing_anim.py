"""raylib [text] example - writing anim

Ported from raylib/examples/text/text_writing_anim.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - writing anim")

message = "This sample illustrates a text writing\nanimation effect! Check it out! ;)"

frames_counter = 0

pr.set_target_fps(60)


def frame(dt):
    global frames_counter

    if pr.is_key_down(pr.KEY_SPACE):
        frames_counter += 8
    else:
        frames_counter += 1

    if pr.is_key_pressed(pr.KEY_ENTER):
        frames_counter = 0

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text(message[:frames_counter // 10], 210, 160, 20, pr.MAROON)

    pr.draw_text("PRESS [ENTER] to RESTART!", 240, 260, 20, pr.LIGHTGRAY)
    pr.draw_text("HOLD [SPACE] to SPEED UP!", 239, 300, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
