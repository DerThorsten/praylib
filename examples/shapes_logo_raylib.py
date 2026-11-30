"""raylib [shapes] example - logo raylib

Ported from raylib/examples/shapes/shapes_logo_raylib.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - logo raylib")
pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_rectangle(SCREEN_WIDTH // 2 - 128, SCREEN_HEIGHT // 2 - 128, 256, 256, pr.BLACK)
    pr.draw_rectangle(SCREEN_WIDTH // 2 - 112, SCREEN_HEIGHT // 2 - 112, 224, 224, pr.RAYWHITE)
    pr.draw_text("raylib", SCREEN_WIDTH // 2 - 44, SCREEN_HEIGHT // 2 + 48, 50, pr.BLACK)

    pr.draw_text("this is NOT a texture!", 350, 370, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
