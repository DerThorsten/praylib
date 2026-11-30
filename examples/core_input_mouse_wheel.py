"""raylib [core] example - input mouse wheel

Ported from raylib/examples/core/core_input_mouse_wheel.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - input mouse wheel")

box_position_y = SCREEN_HEIGHT // 2 - 40
SCROLL_SPEED = 4  # Scrolling speed in pixels

pr.set_target_fps(60)


def frame(dt):
    global box_position_y

    # Update
    box_position_y -= int(pr.get_mouse_wheel_move() * SCROLL_SPEED)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_rectangle(SCREEN_WIDTH // 2 - 40, box_position_y, 80, 80, pr.MAROON)

    pr.draw_text("Use mouse wheel to move the cube up and down!", 10, 10, 20, pr.GRAY)
    pr.draw_text(f"Box position Y: {box_position_y:03d}", 10, 40, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
