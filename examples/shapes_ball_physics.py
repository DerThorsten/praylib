"""raylib [shapes] example - ball physics

Ported from raylib/examples/shapes/shapes_ball_physics.c (original by David Buzatto (@davidbuzatto), zlib license).
"""
import math
from dataclasses import dataclass, field

import praylib as pr

MAX_BALLS = 5000  # Maximum quantity of balls


@dataclass
class Ball:
    position: pr.Vector2
    speed: pr.Vector2
    radius: float
    color: pr.Color
    prev_position: pr.Vector2 = field(default_factory=lambda: pr.Vector2(0, 0))
    friction: float = 0.99
    elasticity: float = 0.9
    grabbed: bool = False


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - ball physics")

# Init first ball
balls = [Ball(position=pr.Vector2(pr.get_screen_width() / 2.0, pr.get_screen_height() / 2.0),
              speed=pr.Vector2(200, 200), radius=40, color=pr.BLUE)]

grabbed_ball = None             # The current ball that is grabbed
press_offset = pr.Vector2(0, 0)  # Mouse press offset relative to the ball that grabbed

gravity = 100.0                 # World gravity

window_position = pr.get_window_position()

pr.set_target_fps(60)


def frame(dt):
    global grabbed_ball, press_offset, gravity, window_position

    # Update
    delta = pr.get_frame_time()
    mouse_pos = pr.get_mouse_position()

    # Checks if a ball was grabbed
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        for ball in reversed(balls):
            press_offset = mouse_pos - ball.position

            # If the distance between the ball position and the mouse press position
            # is less than or equal to the ball radius, the event occurred inside the ball
            if math.hypot(press_offset.x, press_offset.y) <= ball.radius:
                ball.grabbed = True
                grabbed_ball = ball
                break

    # Releases any ball the was grabbed
    if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
        if grabbed_ball is not None:
            grabbed_ball.grabbed = False
            grabbed_ball = None

    # Creates a new ball
    if (pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT)
            or (pr.is_key_down(pr.KEY_LEFT_CONTROL) and pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT))):
        if len(balls) < MAX_BALLS:
            balls.append(Ball(
                position=mouse_pos,
                speed=pr.Vector2(pr.get_random_value(-300, 300), pr.get_random_value(-300, 300)),
                radius=20.0 + pr.get_random_value(0, 30),
                color=pr.Color(pr.get_random_value(0, 255), pr.get_random_value(0, 255), pr.get_random_value(0, 255), 255),
            ))

    # Get window position change for shaking
    window_position_delta = window_position - pr.get_window_position()

    if window_position_delta.length() > 5.0:
        for ball in balls:
            if not ball.grabbed:
                ball.speed = ball.speed + window_position_delta * 10.0

    # Shake balls
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_MIDDLE):
        for ball in balls:
            if not ball.grabbed:
                ball.speed = pr.Vector2(pr.get_random_value(-2000, 2000), pr.get_random_value(-2000, 2000))

    # Changes gravity
    gravity += pr.get_mouse_wheel_move() * 5

    # Updates each ball state
    for ball in balls:
        pos, speed = ball.position, ball.speed

        # The ball is not grabbed
        if not ball.grabbed:
            # Ball repositioning using the velocity
            pos.x += speed.x * delta
            pos.y += speed.y * delta

            # Does the ball hit the screen right boundary?
            if pos.x + ball.radius >= SCREEN_WIDTH:
                pos.x = SCREEN_WIDTH - ball.radius  # Ball repositioning
                speed.x = -speed.x * ball.elasticity  # Elasticity makes the ball lose 10% of its velocity on hit
            # Does the ball hit the screen left boundary?
            elif pos.x - ball.radius <= 0:
                pos.x = ball.radius
                speed.x = -speed.x * ball.elasticity

            # The same for y axis
            if pos.y + ball.radius >= SCREEN_HEIGHT:
                pos.y = SCREEN_HEIGHT - ball.radius
                speed.y = -speed.y * ball.elasticity
            elif pos.y - ball.radius <= 0:
                pos.y = ball.radius
                speed.y = -speed.y * ball.elasticity

            # Friction makes the ball lose 1% of its velocity each frame
            speed.x = speed.x * ball.friction
            # Gravity affects only the y axis
            speed.y = speed.y * ball.friction + gravity
        else:
            # Ball repositioning using the mouse position
            pos.x = mouse_pos.x - press_offset.x
            pos.y = mouse_pos.y - press_offset.y

            # While the ball is grabbed, recalculates its velocity
            speed.x = (pos.x - ball.prev_position.x) / delta
            speed.y = (pos.y - ball.prev_position.y) / delta
            ball.prev_position = pr.Vector2(pos.x, pos.y)

    window_position = pr.get_window_position()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for ball in balls:
        pr.draw_circle_v(ball.position, ball.radius, ball.color)
        pr.draw_circle_lines_v(ball.position, ball.radius, pr.BLACK)

    pr.draw_text("grab a ball by pressing with the mouse and throw it by releasing", 10, 10, 10, pr.DARKGRAY)
    pr.draw_text("right click to create new balls (keep left control pressed to create a lot)", 10, 30, 10, pr.DARKGRAY)
    pr.draw_text("use mouse wheel to change gravity", 10, 50, 10, pr.DARKGRAY)
    pr.draw_text("middle click to shake", 10, 70, 10, pr.DARKGRAY)
    pr.draw_text(f"BALL COUNT: {len(balls)}", 10, pr.get_screen_height() - 70, 20, pr.BLACK)
    pr.draw_text(f"GRAVITY: {gravity:.2f}", 10, pr.get_screen_height() - 40, 20, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
