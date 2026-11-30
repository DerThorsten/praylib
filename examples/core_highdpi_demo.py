"""raylib [core] example - highdpi demo

Ported from raylib/examples/core/core_highdpi_demo.c (original by Jonathan Marler, zlib license).
"""
import praylib as pr


def draw_text_center(text, x, y, font_size, color):
    size = pr.measure_text_ex(pr.get_font_default(), text, font_size, 3)
    pos = (x - size.x / 2, y - size.y / 2)
    pr.draw_text_ex(pr.get_font_default(), text, pos, font_size, 3, color)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

flags = pr.FLAG_WINDOW_HIGHDPI
if not pr.is_web():
    flags |= pr.FLAG_WINDOW_RESIZABLE
pr.set_config_flags(flags)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - highdpi demo")
pr.set_window_min_size(450, 450)

LOGICAL_GRID_DESC_Y = 120
LOGICAL_GRID_LABEL_Y = LOGICAL_GRID_DESC_Y + 30
LOGICAL_GRID_TOP = LOGICAL_GRID_LABEL_Y + 30
LOGICAL_GRID_BOTTOM = LOGICAL_GRID_TOP + 80
PIXEL_GRID_TOP = LOGICAL_GRID_BOTTOM - 20
PIXEL_GRID_BOTTOM = PIXEL_GRID_TOP + 80
PIXEL_GRID_LABEL_Y = PIXEL_GRID_BOTTOM + 30
PIXEL_GRID_DESC_Y = PIXEL_GRID_LABEL_Y + 30
CELL_SIZE = 50
MIN_TEXT_SPACE = 30

pr.set_target_fps(60)


def frame(dt):
    # Update
    monitor_count = pr.get_monitor_count()

    if monitor_count > 1 and pr.is_key_pressed(pr.KEY_N):
        pr.set_window_monitor((pr.get_current_monitor() + 1) % monitor_count)

    current_monitor = pr.get_current_monitor()
    dpi_scale = pr.get_window_scale_dpi()
    cell_size_px = CELL_SIZE / dpi_scale.x

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    window_center = pr.get_screen_width() // 2
    draw_text_center(f"Dpi Scale: {dpi_scale.x:f}", window_center, 30, 40, pr.DARKGRAY)
    draw_text_center(f"Monitor: {current_monitor + 1}/{monitor_count} ([N] next monitor)", window_center, 70, 20, pr.LIGHTGRAY)
    draw_text_center(f'Window is {pr.get_screen_width()} "logical points" wide', window_center, LOGICAL_GRID_DESC_Y, 20, pr.ORANGE)

    for n, i in enumerate(range(CELL_SIZE, pr.get_screen_width(), CELL_SIZE)):
        if n % 2 == 0:
            pr.draw_rectangle(i, LOGICAL_GRID_TOP, CELL_SIZE, LOGICAL_GRID_BOTTOM - LOGICAL_GRID_TOP, pr.ORANGE)
        draw_text_center(f"{i}", i, LOGICAL_GRID_LABEL_Y, 10, pr.LIGHTGRAY)
        pr.draw_line(i, LOGICAL_GRID_LABEL_Y + 10, i, LOGICAL_GRID_BOTTOM, pr.GRAY)

    last_text_x = -MIN_TEXT_SPACE
    for n, i in enumerate(range(CELL_SIZE, pr.get_render_width(), CELL_SIZE)):
        x = int(i / dpi_scale.x)
        if n % 2 == 0:
            pr.draw_rectangle(x, PIXEL_GRID_TOP, int(cell_size_px), PIXEL_GRID_BOTTOM - PIXEL_GRID_TOP, (0, 121, 241, 100))

        pr.draw_line(x, PIXEL_GRID_TOP, x, PIXEL_GRID_LABEL_Y - 10, pr.GRAY)

        if x - last_text_x >= MIN_TEXT_SPACE:
            draw_text_center(f"{i}", x, PIXEL_GRID_LABEL_Y, 10, pr.LIGHTGRAY)
            last_text_x = x

    draw_text_center(f'Window is {pr.get_render_width()} "physical pixels" wide', window_center, PIXEL_GRID_DESC_Y, 20, pr.BLUE)

    text = "Can you see this?"
    size = pr.measure_text_ex(pr.get_font_default(), text, 20, 3)
    pos = (pr.get_screen_width() - size.x - 5, pr.get_screen_height() - size.y - 5)
    pr.draw_text_ex(pr.get_font_default(), text, pos, 20, 3, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
