"""raylib [core] example - window should close

Ported from raylib/examples/core/core_window_should_close.c (original by Ramon Santamaria, zlib license).

Natively this runs its own loop (like the C code), so the close button asks
for confirmation too. In the browser the page cannot be closed: ESC asks, and
[Y] only stops the example.
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - window should close")

pr.set_exit_key(pr.KEY_NULL)  # Disable KEY_ESCAPE to close window, X-button still works

exit_window_requested = False  # Flag to request window to exit
exit_window = False  # Flag to set window to exit

pr.set_target_fps(60)


def frame(dt):
    global exit_window_requested, exit_window

    # Update
    # Detect if X-button or KEY_ESCAPE have been pressed to close window
    if pr.window_should_close() or pr.is_key_pressed(pr.KEY_ESCAPE):
        exit_window_requested = True

    if exit_window_requested:
        # A request for close window has been issued, we can save data before closing
        # or just show a message asking for confirmation
        if pr.is_key_pressed(pr.KEY_Y):
            exit_window = True
        elif pr.is_key_pressed(pr.KEY_N):
            exit_window_requested = False

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if exit_window:
        # Only reached in the browser
        pr.draw_text("Bye!", 360, 200, 40, pr.LIGHTGRAY)
    elif exit_window_requested:
        pr.draw_rectangle(0, 100, SCREEN_WIDTH, 200, pr.BLACK)
        pr.draw_text("Are you sure you want to exit program? [Y/N]", 40, 180, 30, pr.WHITE)
    else:
        pr.draw_text("Try to close the window to get confirmation message!", 120, 200, 20, pr.LIGHTGRAY)

    pr.end_drawing()


if pr.is_web():
    pr.set_main_loop_callback(frame)
else:
    # Main game loop: window_should_close() is checked inside the frame
    while not exit_window:
        frame(pr.get_frame_time())
    pr.close_window()
