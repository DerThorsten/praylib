"""raylib [text] example - format text

Ported from raylib/examples/text/text_format_text.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [text] example - format text")

score = 100020
hiscore = 200450
lives = 5

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # f-strings instead of TextFormat()
    pr.draw_text(f"Score: {score:08}", 200, 80, 20, pr.RED)
    pr.draw_text(f"HiScore: {hiscore:08}", 200, 120, 20, pr.GREEN)
    pr.draw_text(f"Lives: {lives:02}", 200, 160, 40, pr.BLUE)
    pr.draw_text(f"Elapsed Time: {pr.get_frame_time() * 1000:02.02f} ms", 200, 220, 20, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
