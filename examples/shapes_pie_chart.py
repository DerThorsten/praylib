"""raylib [shapes] example - pie chart

Ported from raylib/examples/shapes/shapes_pie_chart.c (original by Gideon Serfontein (@GideonSerf), zlib license).
"""
import math

import praylib as pr
from praylib import gui

MAX_PIE_SLICES = 10  # Max pie slices

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - pie chart")

slice_count = 7
donut_inner_radius = 25.0
values = [300.0, 100.0, 450.0, 350.0, 600.0, 380.0, 750.0, 0.0, 0.0, 0.0]  # Initial slice values
editing_label = [False] * MAX_PIE_SLICES

show_values = True
show_percentages = False
show_donut = False
scroll_content_offset = pr.Vector2(0, 0)
view = pr.Rectangle(0, 0, 0, 0)

# UI layout parameters
PANEL_WIDTH = 270
PANEL_MARGIN = 5

# UI Panel top-left anchor
panel_pos = pr.Vector2(SCREEN_WIDTH - PANEL_MARGIN - PANEL_WIDTH, PANEL_MARGIN)

# UI Panel rectangle
panel_rect = pr.Rectangle(panel_pos.x, panel_pos.y, PANEL_WIDTH, SCREEN_HEIGHT - 2.0 * PANEL_MARGIN)

# Pie chart geometry
canvas = pr.Rectangle(0, 0, panel_pos.x, SCREEN_HEIGHT)
center = pr.Vector2(canvas.width / 2.0, canvas.height / 2.0)
radius = 205.0

pr.set_target_fps(60)


def frame(dt):
    global slice_count, donut_inner_radius, show_values, show_percentages, show_donut

    # Update
    # Calculate total value for percentage calculations
    total_value = sum(values[:slice_count])

    # Check for mouse hover over slices
    hovered_slice = -1
    mouse_pos = pr.get_mouse_position()

    if pr.check_collision_point_rec(mouse_pos, canvas):  # Only check if mouse is inside the canvas
        dx = mouse_pos.x - center.x
        dy = mouse_pos.y - center.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance <= radius:  # Inside the pie radius
            angle = math.atan2(dy, dx) * pr.RAD2DEG
            if angle < 0:
                angle += 360

            current_angle = 0.0
            for i in range(slice_count):
                sweep = (values[i] / total_value) * 360.0 if total_value > 0 else 0.0
                if current_angle <= angle < current_angle + sweep:
                    hovered_slice = i
                    break
                current_angle += sweep

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw the pie chart on the canvas
    start_angle = 0.0
    for i in range(slice_count):
        sweep_angle = (values[i] / total_value) * 360.0 if total_value > 0 else 0.0
        mid_angle = start_angle + sweep_angle / 2.0  # Middle angle for label positioning

        color = pr.color_from_hsv(i / slice_count * 360.0, 0.75, 0.9)
        current_radius = radius

        # Make the hovered slice pop out
        if i == hovered_slice:
            current_radius += 20.0

        pr.draw_circle_sector(center, current_radius, start_angle, start_angle + sweep_angle, 120, color)

        # Draw the label for the current slice
        if values[i] > 0:
            percent = values[i] / total_value * 100.0
            if show_values and show_percentages:
                label_text = f"{values[i]:.1f} ({percent:.0f}%)"
            elif show_values:
                label_text = f"{values[i]:.1f}"
            elif show_percentages:
                label_text = f"{percent:.0f}%"
            else:
                label_text = ""

            text_size = pr.measure_text_ex(pr.get_font_default(), label_text, 20, 1)
            label_radius = radius * 0.7
            label_x = center.x + math.cos(mid_angle * pr.DEG2RAD) * label_radius - text_size.x / 2.0
            label_y = center.y + math.sin(mid_angle * pr.DEG2RAD) * label_radius - text_size.y / 2.0
            pr.draw_text(label_text, int(label_x), int(label_y), 20, pr.WHITE)

        # Draw inner circle to create donut effect
        # TODO: This is a hacky solution, better use DrawRing()
        if show_donut:
            pr.draw_circle_v(center, donut_inner_radius, pr.RAYWHITE)

        start_angle += sweep_angle

    # UI control panel
    pr.draw_rectangle_rec(panel_rect, pr.fade(pr.LIGHTGRAY, 0.5))
    pr.draw_rectangle_lines_ex(panel_rect, 1.0, pr.GRAY)

    px, py = panel_pos.x, panel_pos.y
    _, slice_count = gui.spinner((px + 95, py + 12, 125, 25), "Slices ", slice_count, 1, MAX_PIE_SLICES, False)
    _, show_values = gui.check_box((px + 20, py + 12 + 40, 20, 20), "Show Values", show_values)
    _, show_percentages = gui.check_box((px + 20, py + 12 + 70, 20, 20), "Show Percentages", show_percentages)
    _, show_donut = gui.check_box((px + 20, py + 12 + 100, 20, 20), "Make Donut", show_donut)

    if show_donut:
        gui.disable()
    _, donut_inner_radius = gui.slider_bar((px + 80, py + 12 + 130, panel_rect.width - 100, 30),
                                           "Inner Radius", None, donut_inner_radius, 5.0, radius - 10.0)
    gui.enable()

    gui.line((px + 10, py + 12 + 170, panel_rect.width - 20, 1), None)

    # Scrollable area for slice editors
    scroll_panel_bounds = pr.Rectangle(
        px + PANEL_MARGIN,
        py + 12 + 190,
        panel_rect.width - PANEL_MARGIN * 2,
        panel_rect.y + panel_rect.height - py + 12 + 190 - PANEL_MARGIN,
    )
    content_height = slice_count * 35

    gui.scroll_panel(scroll_panel_bounds, None, (0, 0, panel_rect.width - 25, content_height),
                     scroll_content_offset, view)

    content_x = view.x + scroll_content_offset.x  # Left of content
    content_y = view.y + scroll_content_offset.y  # Top of content

    pr.begin_scissor_mode(int(view.x), int(view.y), int(view.width), int(view.height))

    for i in range(slice_count):
        row_y = int(content_y + 5 + i * 35)

        # Color indicator
        color = pr.color_from_hsv(i / slice_count * 360.0, 0.75, 0.9)
        pr.draw_rectangle(int(content_x + 15), row_y + 5, 20, 20, color)

        # Label textbox
        result, _ = gui.text_box((content_x + 45, row_y, 75, 30), f"Slice {i + 1:02d}", 32, editing_label[i])
        if result:
            editing_label[i] = not editing_label[i]

        _, values[i] = gui.slider_bar((content_x + 130, row_y, 110, 30), None, None, values[i], 0.0, 1000.0)

    pr.end_scissor_mode()

    pr.end_drawing()


pr.set_main_loop_callback(frame)
