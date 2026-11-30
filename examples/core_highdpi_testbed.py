"""raylib [core] example - highdpi testbed

Ported from raylib/examples/core/core_highdpi_testbed.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

flags = pr.FLAG_WINDOW_HIGHDPI
if not pr.is_web():
    flags |= pr.FLAG_WINDOW_RESIZABLE
pr.set_config_flags(flags)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - highdpi testbed")

GRID_SPACING = 40  # Grid spacing in pixels

pr.set_target_fps(60)


def frame(dt):
    # Update
    mouse_pos = pr.get_mouse_position()
    current_monitor = pr.get_current_monitor()
    scale_dpi = pr.get_window_scale_dpi()
    window_pos = pr.get_window_position()

    if pr.is_key_pressed(pr.KEY_SPACE):
        pr.toggle_borderless_windowed()
    if pr.is_key_pressed(pr.KEY_F):
        pr.toggle_fullscreen()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw grid
    for h in range(pr.get_screen_height() // GRID_SPACING + 1):
        pr.draw_text(f"{h * GRID_SPACING:02d}", 4, h * GRID_SPACING - 4, 10, pr.GRAY)
        pr.draw_line(24, h * GRID_SPACING, pr.get_screen_width(), h * GRID_SPACING, pr.LIGHTGRAY)
    for v in range(pr.get_screen_width() // GRID_SPACING + 1):
        pr.draw_text(f"{v * GRID_SPACING:02d}", v * GRID_SPACING - 10, 4, 10, pr.GRAY)
        pr.draw_line(v * GRID_SPACING, 20, v * GRID_SPACING, pr.get_screen_height(), pr.LIGHTGRAY)

    # Draw UI info
    pr.draw_text(f"CURRENT MONITOR: {current_monitor + 1}/{pr.get_monitor_count()} "
                 f"({pr.get_monitor_width(current_monitor)}x{pr.get_monitor_height(current_monitor)})", 50, 50, 20, pr.DARKGRAY)
    pr.draw_text(f"WINDOW POSITION: {int(window_pos.x)}x{int(window_pos.y)}", 50, 90, 20, pr.DARKGRAY)
    pr.draw_text(f"SCREEN SIZE: {pr.get_screen_width()}x{pr.get_screen_height()}", 50, 130, 20, pr.DARKGRAY)
    pr.draw_text(f"RENDER SIZE: {pr.get_render_width()}x{pr.get_render_height()}", 50, 170, 20, pr.DARKGRAY)
    pr.draw_text(f"SCALE FACTOR: {scale_dpi.x:.2f}x{scale_dpi.y:.2f}", 50, 210, 20, pr.GRAY)

    # Draw reference rectangles, top-left and bottom-right corners
    pr.draw_rectangle(0, 0, 30, 60, pr.RED)
    pr.draw_rectangle(pr.get_screen_width() - 30, pr.get_screen_height() - 60, 30, 60, pr.BLUE)

    # Draw mouse position
    pr.draw_circle_v(mouse_pos, 20, pr.MAROON)
    pr.draw_rectangle_rec((mouse_pos.x - 25, mouse_pos.y, 50, 2), pr.BLACK)
    pr.draw_rectangle_rec((mouse_pos.x, mouse_pos.y - 25, 2, 50), pr.BLACK)
    text_y = int(mouse_pos.y) - 46 if mouse_pos.y > pr.get_screen_height() - 60 else int(mouse_pos.y) + 30
    pr.draw_text(f"[{pr.get_mouse_x()},{pr.get_mouse_y()}]", int(mouse_pos.x) - 44, text_y, 20, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
