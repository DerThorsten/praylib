"""raylib [shapes] example - bouncing ball

Ported from raylib/examples/shapes/shapes_bouncing_ball.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - bouncing ball")

ball_position = pr.Vector2(pr.get_screen_width() / 2.0, pr.get_screen_height() / 2.0)
ball_speed = pr.Vector2(5.0, 4.0)
ball_radius = 20
gravity = 0.2

use_gravity = True
pause = False
frames_counter = 0

pr.set_target_fps(60)


def frame(dt):
    global use_gravity, pause, frames_counter

    # Update
    if pr.is_key_pressed(pr.KEY_G):
        use_gravity = not use_gravity
    if pr.is_key_pressed(pr.KEY_SPACE):
        pause = not pause

    if not pause:
        ball_position.x += ball_speed.x
        ball_position.y += ball_speed.y

        if use_gravity:
            ball_speed.y += gravity

        # Check walls collision for bouncing
        if ball_position.x >= pr.get_screen_width() - ball_radius or ball_position.x <= ball_radius:
            ball_speed.x *= -1.0
        if ball_position.y >= pr.get_screen_height() - ball_radius or ball_position.y <= ball_radius:
            ball_speed.y *= -0.95
    else:
        frames_counter += 1

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_circle_v(ball_position, float(ball_radius), pr.MAROON)
    pr.draw_text("PRESS SPACE to PAUSE BALL MOVEMENT", 10, pr.get_screen_height() - 25, 20, pr.LIGHTGRAY)

    if use_gravity:
        pr.draw_text("GRAVITY: ON (Press G to disable)", 10, pr.get_screen_height() - 50, 20, pr.DARKGREEN)
    else:
        pr.draw_text("GRAVITY: OFF (Press G to enable)", 10, pr.get_screen_height() - 50, 20, pr.RED)

    # On pause, we draw a blinking message
    if pause and (frames_counter // 30) % 2:
        pr.draw_text("PAUSED", 350, 200, 30, pr.GRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
