"""raylib [core] example - basic window

Ported from raylib/examples/core/core_basic_window.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - basic window")
pr.set_target_fps(60)  # Set our game to run at 60 frames-per-second


def frame(dt):
    # Update
    # TODO: Update your variables here

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_text("Congrats! You created your first window!", 190, 200, 20, pr.LIGHTGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
