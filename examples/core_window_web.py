"""raylib [core] example - window web

Ported from raylib/examples/core/core_window_web.c (original by Ramon Santamaria, zlib license).

The C example shows the structure for PLATFORM_WEB (emscripten_set_main_loop with an
UpdateDrawFrame function): in praylib every example has it, set_main_loop_callback
runs the frame function natively and in the browser.
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - window web")
pr.set_target_fps(60)  # Set our game to run at 60 frames-per-second


def update_draw_frame(dt):
    """Update and Draw one frame"""
    # Update
    # TODO: Update your variables here

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_text("Welcome to raylib web structure!", 220, 200, 20, pr.SKYBLUE)
    pr.end_drawing()


pr.set_main_loop_callback(update_draw_frame)
