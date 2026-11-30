"""raylib [core] example - custom frame control

Ported from raylib/examples/core/core_custom_frame_control.c (original by Ramon Santamaria, zlib license).

The C example needs raylib built with SUPPORT_CUSTOM_FRAME_CONTROL and does
SwapScreenBuffer() / WaitTime() / PollInputEvents() itself. That cannot work with
set_main_loop_callback (in the browser, the browser paces the frames): here the
frame time is still measured by hand with get_time(), the target fps goes to
set_target_fps() (natively; the browser keeps its own pace).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - custom frame control")

# Custom timing variables
previous_time = pr.get_time()  # Previous time measure
delta_time = 0.0  # Frame time (Update + Draw + Wait time)

time_counter = 0.0  # Accumulative time counter (seconds)
position = 0.0  # Circle position
pause = False  # Pause control flag

target_fps = 60  # Our initial target fps
pr.set_target_fps(target_fps)


def frame(dt):
    global previous_time, delta_time, time_counter, position, pause, target_fps
    # Update
    if pr.is_key_pressed(pr.KEY_SPACE):
        pause = not pause

    if pr.is_key_pressed(pr.KEY_UP):
        target_fps += 20
        pr.set_target_fps(target_fps)
    elif pr.is_key_pressed(pr.KEY_DOWN):
        target_fps = max(target_fps - 20, 0)
        pr.set_target_fps(target_fps)

    if not pause:
        position += 200 * delta_time  # We move at 200 pixels per second
        if position >= pr.get_screen_width():
            position = 0
        time_counter += delta_time  # We count time (seconds)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    for i in range(pr.get_screen_width() // 200):
        pr.draw_rectangle(200 * i, 0, 1, pr.get_screen_height(), pr.SKYBLUE)

    pr.draw_circle(int(position), pr.get_screen_height() // 2 - 25, 50, pr.RED)

    pr.draw_text(f"{time_counter * 1000.0:03.0f} ms", int(position) - 40, pr.get_screen_height() // 2 - 100, 20, pr.MAROON)
    pr.draw_text(f"PosX: {position:03.0f}", int(position) - 50, pr.get_screen_height() // 2 + 40, 20, pr.BLACK)

    pr.draw_text("Circle is moving at a constant 200 pixels/sec,\nindependently of the frame rate.", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text("PRESS SPACE to PAUSE MOVEMENT", 10, pr.get_screen_height() - 60, 20, pr.GRAY)
    pr.draw_text("PRESS UP | DOWN to CHANGE TARGET FPS", 10, pr.get_screen_height() - 30, 20, pr.GRAY)
    pr.draw_text(f"TARGET FPS: {target_fps}", pr.get_screen_width() - 220, 10, 20, pr.LIME)
    if delta_time != 0:
        pr.draw_text(f"CURRENT FPS: {int(1.0 / delta_time)}", pr.get_screen_width() - 220, 40, 20, pr.GREEN)

    pr.end_drawing()

    # Frame time: Update + Draw + Wait time
    current_time = pr.get_time()
    delta_time = current_time - previous_time
    previous_time = current_time


pr.set_main_loop_callback(frame)
