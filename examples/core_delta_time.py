"""raylib [core] example - delta time

Ported from raylib/examples/core/core_delta_time.c (original by Robin (@RobinsAviary), zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - delta time")

current_fps = 60

# Store the position for the both of the circles
delta_circle = pr.Vector2(0, SCREEN_HEIGHT / 3.0)
frame_circle = pr.Vector2(0, SCREEN_HEIGHT * (2.0 / 3.0))

# The speed applied to both circles
SPEED = 10.0
CIRCLE_RADIUS = 32.0

pr.set_target_fps(current_fps)


def frame(dt):
    global current_fps

    # Update
    # Adjust the FPS target based on the mouse wheel
    mouse_wheel = pr.get_mouse_wheel_move()
    if mouse_wheel != 0:
        current_fps = max(current_fps + int(mouse_wheel), 0)
        pr.set_target_fps(current_fps)

    # get_frame_time() returns the time it took to draw the last frame, in seconds (delta time)
    # Uses the delta time to make the circle look like it's moving at a "consistent" speed regardless of FPS

    # Multiply by 6.0 (an arbitrary value) in order to make the speed
    # visually closer to the other circle (at 60 fps), for comparison
    delta_circle.x += pr.get_frame_time() * 6.0 * SPEED
    # This circle can move faster or slower visually depending on the FPS
    frame_circle.x += 0.1 * SPEED

    # If either circle is off the screen, reset it back to the start
    if delta_circle.x > SCREEN_WIDTH:
        delta_circle.x = 0
    if frame_circle.x > SCREEN_WIDTH:
        frame_circle.x = 0

    # Reset both circles positions
    if pr.is_key_pressed(pr.KEY_R):
        delta_circle.x = 0
        frame_circle.x = 0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw both circles to the screen
    pr.draw_circle_v(delta_circle, CIRCLE_RADIUS, pr.RED)
    pr.draw_circle_v(frame_circle, CIRCLE_RADIUS, pr.BLUE)

    # Determine what help text to show depending on the current FPS target
    if current_fps <= 0:
        fps_text = f"FPS: unlimited ({pr.get_fps()})"
    else:
        fps_text = f"FPS: {pr.get_fps()} (target: {current_fps})"
    pr.draw_text(fps_text, 10, 10, 20, pr.DARKGRAY)
    pr.draw_text(f"Frame time: {pr.get_frame_time() * 1000.0:.2f} ms", 10, 30, 20, pr.DARKGRAY)
    pr.draw_text("Use the scroll wheel to change the fps limit, r to reset", 10, 50, 20, pr.DARKGRAY)

    # Draw the text above the circles
    pr.draw_text("FUNC: x += GetFrameTime()*speed", 10, 90, 20, pr.RED)
    pr.draw_text("FUNC: x += speed", 10, 240, 20, pr.BLUE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
