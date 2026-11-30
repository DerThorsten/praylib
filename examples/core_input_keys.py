"""raylib [core] example - input keys

Ported from raylib/examples/core/core_input_keys.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - input keys")

ball_position = pr.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)

pr.set_target_fps(60)


def frame(dt):
    # Update
    if pr.is_key_down(pr.KEY_RIGHT):
        ball_position.x += 2.0
    if pr.is_key_down(pr.KEY_LEFT):
        ball_position.x -= 2.0
    if pr.is_key_down(pr.KEY_UP):
        ball_position.y -= 2.0
    if pr.is_key_down(pr.KEY_DOWN):
        ball_position.y += 2.0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_text("move the ball with arrow keys", 10, 10, 20, pr.DARKGRAY)
    pr.draw_circle_v(ball_position, 50, pr.MAROON)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
