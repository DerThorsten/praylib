"""raylib [core] example - input multitouch

Ported from raylib/examples/core/core_input_multitouch.c (original by Berni, zlib license).
"""
import praylib as pr

MAX_TOUCH_POINTS = 10

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - input multitouch")

pr.set_target_fps(60)


def frame(dt):
    # Update
    # Get the touch point count (how many fingers are touching the screen),
    # clamped to the maximum touch points allowed
    t_count = min(pr.get_touch_point_count(), MAX_TOUCH_POINTS)
    # Get touch points positions
    touch_positions = [pr.get_touch_position(i) for i in range(t_count)]

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for i, pos in enumerate(touch_positions):
        # Make sure point is not (0, 0) as this means there is no touch for it
        if pos.x > 0 and pos.y > 0:
            # Draw circle and touch index number
            pr.draw_circle_v(pos, 34, pr.ORANGE)
            pr.draw_text(str(i), int(pos.x) - 10, int(pos.y) - 70, 40, pr.BLACK)

    pr.draw_text("touch the screen at multiple locations to get multiple balls", 10, 10, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
