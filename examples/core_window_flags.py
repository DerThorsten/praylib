"""raylib [core] example - window flags

Ported from raylib/examples/core/core_window_flags.c (original by Ramon Santamaria, zlib license).

In the browser most window flags have no effect; FLAG_WINDOW_RESIZABLE (and
maximize, which needs it) is only toggled natively.
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# Possible window flags
# FLAG_VSYNC_HINT
# FLAG_FULLSCREEN_MODE    -> not working properly -> wrong scaling!
# FLAG_WINDOW_RESIZABLE
# FLAG_WINDOW_UNDECORATED
# FLAG_WINDOW_TRANSPARENT
# FLAG_WINDOW_HIDDEN
# FLAG_WINDOW_MINIMIZED   -> Not supported on window creation
# FLAG_WINDOW_MAXIMIZED   -> Not supported on window creation
# FLAG_WINDOW_UNFOCUSED
# FLAG_WINDOW_TOPMOST
# FLAG_WINDOW_HIGHDPI     -> errors after minimize-resize, fb size is recalculated
# FLAG_WINDOW_ALWAYS_RUN
# FLAG_MSAA_4X_HINT

# Set configuration flags for window creation
# pr.set_config_flags(pr.FLAG_VSYNC_HINT | pr.FLAG_MSAA_4X_HINT | pr.FLAG_WINDOW_HIGHDPI)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - window flags")

ball_position = pr.Vector2(pr.get_screen_width() / 2.0, pr.get_screen_height() / 2.0)
ball_speed = pr.Vector2(5.0, 4.0)
BALL_RADIUS = 20

frames_counter = 0

pr.set_target_fps(60)


def toggle_state(flag):
    if pr.is_window_state(flag):
        pr.clear_window_state(flag)
    else:
        pr.set_window_state(flag)


# (flag, text when on, text when off, y) of the state info lines
STATE_LINES = [
    (pr.FLAG_FULLSCREEN_MODE, "[F] FLAG_FULLSCREEN_MODE: on", "[F] FLAG_FULLSCREEN_MODE: off", 80),
    (pr.FLAG_WINDOW_RESIZABLE, "[R] FLAG_WINDOW_RESIZABLE: on", "[R] FLAG_WINDOW_RESIZABLE: off", 100),
    (pr.FLAG_WINDOW_UNDECORATED, "[D] FLAG_WINDOW_UNDECORATED: on", "[D] FLAG_WINDOW_UNDECORATED: off", 120),
    (pr.FLAG_WINDOW_HIDDEN, "[H] FLAG_WINDOW_HIDDEN: on", "[H] FLAG_WINDOW_HIDDEN: off (hides for 3 seconds)", 140),
    (pr.FLAG_WINDOW_MINIMIZED, "[N] FLAG_WINDOW_MINIMIZED: on",
     "[N] FLAG_WINDOW_MINIMIZED: off (restores after 3 seconds)", 160),
    (pr.FLAG_WINDOW_MAXIMIZED, "[M] FLAG_WINDOW_MAXIMIZED: on", "[M] FLAG_WINDOW_MAXIMIZED: off", 180),
    (pr.FLAG_WINDOW_UNFOCUSED, "[G] FLAG_WINDOW_UNFOCUSED: on", "[U] FLAG_WINDOW_UNFOCUSED: off", 200),
    (pr.FLAG_WINDOW_TOPMOST, "[T] FLAG_WINDOW_TOPMOST: on", "[T] FLAG_WINDOW_TOPMOST: off", 220),
    (pr.FLAG_WINDOW_ALWAYS_RUN, "[A] FLAG_WINDOW_ALWAYS_RUN: on", "[A] FLAG_WINDOW_ALWAYS_RUN: off", 240),
    (pr.FLAG_VSYNC_HINT, "[V] FLAG_VSYNC_HINT: on", "[V] FLAG_VSYNC_HINT: off", 260),
    (pr.FLAG_BORDERLESS_WINDOWED_MODE, "[B] FLAG_BORDERLESS_WINDOWED_MODE: on",
     "[B] FLAG_BORDERLESS_WINDOWED_MODE: off", 280),
]
CREATION_LINES = [
    (pr.FLAG_WINDOW_HIGHDPI, "FLAG_WINDOW_HIGHDPI", 340),
    (pr.FLAG_WINDOW_TRANSPARENT, "FLAG_WINDOW_TRANSPARENT", 360),
    (pr.FLAG_MSAA_4X_HINT, "FLAG_MSAA_4X_HINT", 380),
]


def frame(dt):
    global frames_counter

    # Update
    if pr.is_key_pressed(pr.KEY_F):
        pr.toggle_fullscreen()  # modifies window size when scaling!

    if pr.is_key_pressed(pr.KEY_R) and not pr.is_web():
        toggle_state(pr.FLAG_WINDOW_RESIZABLE)

    if pr.is_key_pressed(pr.KEY_D):
        toggle_state(pr.FLAG_WINDOW_UNDECORATED)

    if pr.is_key_pressed(pr.KEY_H):
        if not pr.is_window_state(pr.FLAG_WINDOW_HIDDEN):
            pr.set_window_state(pr.FLAG_WINDOW_HIDDEN)
        frames_counter = 0

    if pr.is_window_state(pr.FLAG_WINDOW_HIDDEN):
        frames_counter += 1
        if frames_counter >= 240:
            pr.clear_window_state(pr.FLAG_WINDOW_HIDDEN)  # Show window after 3 seconds

    if pr.is_key_pressed(pr.KEY_N):
        if not pr.is_window_state(pr.FLAG_WINDOW_MINIMIZED):
            pr.minimize_window()
        frames_counter = 0

    if pr.is_window_state(pr.FLAG_WINDOW_MINIMIZED):
        frames_counter += 1
        if frames_counter >= 240:
            pr.restore_window()  # Restore window after 3 seconds
            frames_counter = 0

    if pr.is_key_pressed(pr.KEY_M) and not pr.is_web():
        # NOTE: Requires FLAG_WINDOW_RESIZABLE enabled!
        if pr.is_window_state(pr.FLAG_WINDOW_MAXIMIZED):
            pr.restore_window()
        else:
            pr.maximize_window()

    if pr.is_key_pressed(pr.KEY_U):
        toggle_state(pr.FLAG_WINDOW_UNFOCUSED)

    if pr.is_key_pressed(pr.KEY_T):
        toggle_state(pr.FLAG_WINDOW_TOPMOST)

    if pr.is_key_pressed(pr.KEY_A):
        toggle_state(pr.FLAG_WINDOW_ALWAYS_RUN)

    if pr.is_key_pressed(pr.KEY_V):
        toggle_state(pr.FLAG_VSYNC_HINT)

    if pr.is_key_pressed(pr.KEY_B):
        pr.toggle_borderless_windowed()

    # Bouncing ball logic
    ball_position.x += ball_speed.x
    ball_position.y += ball_speed.y
    if ball_position.x >= pr.get_screen_width() - BALL_RADIUS or ball_position.x <= BALL_RADIUS:
        ball_speed.x *= -1.0
    if ball_position.y >= pr.get_screen_height() - BALL_RADIUS or ball_position.y <= BALL_RADIUS:
        ball_speed.y *= -1.0

    # Draw
    pr.begin_drawing()

    if pr.is_window_state(pr.FLAG_WINDOW_TRANSPARENT):
        pr.clear_background(pr.BLANK)
    else:
        pr.clear_background(pr.RAYWHITE)

    pr.draw_circle_v(ball_position, BALL_RADIUS, pr.MAROON)
    pr.draw_rectangle_lines_ex((0, 0, pr.get_screen_width(), pr.get_screen_height()), 4, pr.RAYWHITE)

    pr.draw_circle_v(pr.get_mouse_position(), 10, pr.DARKBLUE)

    pr.draw_fps(10, 10)

    pr.draw_text(f"Screen Size: [{pr.get_screen_width()}, {pr.get_screen_height()}]", 10, 40, 10, pr.GREEN)

    # Draw window state info
    pr.draw_text("Following flags can be set after window creation:", 10, 60, 10, pr.GRAY)
    for flag, on_text, off_text, y in STATE_LINES:
        if pr.is_window_state(flag):
            pr.draw_text(on_text, 10, y, 10, pr.LIME)
        else:
            pr.draw_text(off_text, 10, y, 10, pr.MAROON)

    pr.draw_text("Following flags can only be set before window creation:", 10, 320, 10, pr.GRAY)
    for flag, name, y in CREATION_LINES:
        if pr.is_window_state(flag):
            pr.draw_text(f"{name}: on", 10, y, 10, pr.LIME)
        else:
            pr.draw_text(f"{name}: off", 10, y, 10, pr.MAROON)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
