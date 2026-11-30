"""raylib [core] example - monitor detector

Ported from raylib/examples/core/core_monitor_detector.c (original by Maicon Santana, zlib license).
"""
from dataclasses import dataclass

import praylib as pr


@dataclass
class MonitorInfo:
    position: pr.Vector2
    name: str
    width: int
    height: int
    physical_width: int
    physical_height: int
    refresh_rate: int


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - monitor detector")

current_monitor_index = pr.get_current_monitor()

pr.set_target_fps(60)


def frame(dt):
    global current_monitor_index

    # Update
    # Variables to find the max x and Y to calculate the scale
    max_width = 1
    max_height = 1

    # Monitor offset is to fix when monitor position x is negative
    monitor_offset_x = 0

    # Rebuild monitors list every frame
    monitor_count = pr.get_monitor_count()
    monitors = []
    for i in range(monitor_count):
        m = MonitorInfo(
            pr.get_monitor_position(i),
            pr.get_monitor_name(i),
            pr.get_monitor_width(i),
            pr.get_monitor_height(i),
            pr.get_monitor_physical_width(i),
            pr.get_monitor_physical_height(i),
            pr.get_monitor_refresh_rate(i),
        )
        monitors.append(m)

        if m.position.x < monitor_offset_x:
            monitor_offset_x = -int(m.position.x)

        max_width = max(max_width, int(m.position.x) + m.width)
        max_height = max(max_height, int(m.position.y) + m.height)

    if pr.is_key_pressed(pr.KEY_ENTER) and monitor_count > 1:
        current_monitor_index += 1

        # Set index to 0 if the last one
        if current_monitor_index == monitor_count:
            current_monitor_index = 0

        pr.set_window_monitor(current_monitor_index)  # Move window to current_monitor_index
    else:
        current_monitor_index = pr.get_current_monitor()  # Get current_monitor_index if manually moved

    monitor_scale = 0.6
    if max_height > max_width + monitor_offset_x:
        monitor_scale *= SCREEN_HEIGHT / max_height
    else:
        monitor_scale *= SCREEN_WIDTH / (max_width + monitor_offset_x)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("Press [Enter] to move window to next monitor available", 20, 20, 20, pr.DARKGRAY)

    pr.draw_rectangle_lines(20, 60, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 100, pr.DARKGRAY)

    # Draw Monitor Rectangles with information inside
    for i, m in enumerate(monitors):
        # Calculate rectangle position and size using monitor_scale
        rec = pr.Rectangle(
            (m.position.x + monitor_offset_x) * monitor_scale + 140,
            m.position.y * monitor_scale + 80,
            m.width * monitor_scale,
            m.height * monitor_scale,
        )

        # Draw monitor name and information inside the rectangle
        font_size = int(120 * monitor_scale)
        pr.draw_text(f"[{i}] {m.name}", int(rec.x) + 10, int(rec.y) + int(100 * monitor_scale), font_size, pr.BLUE)
        pr.draw_text(
            f"Resolution: [{m.width}px x {m.height}px]\n"
            f"RefreshRate: [{m.refresh_rate}hz]\n"
            f"Physical Size: [{m.physical_width}mm x {m.physical_height}mm]\n"
            f"Position: {m.position.x:3.0f} x {m.position.y:3.0f}",
            int(rec.x) + 10, int(rec.y) + int(200 * monitor_scale), font_size, pr.DARKGRAY)

        # Highlight current monitor
        if i == current_monitor_index:
            pr.draw_rectangle_lines_ex(rec, 5, pr.RED)
            window_position = pr.get_window_position()
            window_position = ((window_position.x + monitor_offset_x) * monitor_scale + 140,
                               window_position.y * monitor_scale + 80)

            # Draw window position based on monitors
            pr.draw_rectangle_v(window_position, (SCREEN_WIDTH * monitor_scale, SCREEN_HEIGHT * monitor_scale),
                                pr.fade(pr.GREEN, 0.5))
        else:
            pr.draw_rectangle_lines_ex(rec, 5, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
