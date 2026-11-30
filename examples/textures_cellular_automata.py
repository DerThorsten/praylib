"""raylib [textures] example - cellular automata

Ported from raylib/examples/textures/textures_cellular_automata.c (original by Jordi Santonja, zlib license).
"""
import numpy as np

import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
IMAGE_WIDTH, IMAGE_HEIGHT = 800, 800 // 2

# Rule button sizes and positions
DRAW_RULE_START_X = 585
DRAW_RULE_START_Y = 10
DRAW_RULE_SPACING = 15
DRAW_RULE_GROUP_SPACING = 50
DRAW_RULE_SIZE = 14
DRAW_RULE_INNER_SIZE = 10

# Preset button sizes
PRESETS_SIZE_X = 42
PRESETS_SIZE_Y = 22

LINES_UPDATED_PER_FRAME = 4

# Some interesting rules
PRESET_VALUES = [18, 30, 60, 86, 102, 124, 126, 150, 182, 225]

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - cellular automata")

# The cellular automaton: True is a black cell. Kept in numpy, uploaded as RGBA pixels
cells = np.zeros((IMAGE_HEIGHT, IMAGE_WIDTH), dtype=bool)
cells[0, IMAGE_WIDTH // 2] = True  # The top central pixel set as black

image = pr.gen_image_color(IMAGE_WIDTH, IMAGE_HEIGHT, pr.RAYWHITE)
texture = pr.load_texture_from_image(image)
pr.unload_image(image)

BLACK = np.array(tuple(pr.BLACK), dtype=np.uint8)
RAYWHITE = np.array(tuple(pr.RAYWHITE), dtype=np.uint8)

rule = 30  # Starting rule
line = 1  # Line to compute, starting from line 1. One point in line 0 is already set

pr.set_target_fps(60)


def compute_line(line, rule):
    """Compute the next line from the previous one. Boundaries are not computed, always 0."""
    prev = cells[line - 1].astype(np.int32)
    value = 4 * prev[:-2] + 2 * prev[1:-1] + prev[2:]  # left, center, right pixel as binary value
    cells[line, 1:-1] = (rule >> value) & 1


def frame(dt):
    global rule, line

    # Handle mouse
    mouse = pr.get_mouse_position()
    mouse_in_cell = -1  # -1: outside any button; 0-7: rule cells; 8+: preset cells

    # Check mouse on rule cells
    for i in range(8):
        cell_x = DRAW_RULE_START_X - DRAW_RULE_GROUP_SPACING * i + DRAW_RULE_SPACING
        cell_y = DRAW_RULE_START_Y + DRAW_RULE_SPACING
        if cell_x <= mouse.x <= cell_x + DRAW_RULE_SIZE and cell_y <= mouse.y <= cell_y + DRAW_RULE_SIZE:
            mouse_in_cell = i
            break

    # Check mouse on preset cells
    if mouse_in_cell < 0:
        for i in range(len(PRESET_VALUES)):
            cell_x = 4 + (PRESETS_SIZE_X + 2) * (i // 2)
            cell_y = 2 + (PRESETS_SIZE_Y + 2) * (i % 2)
            if cell_x <= mouse.x <= cell_x + PRESETS_SIZE_X and cell_y <= mouse.y <= cell_y + PRESETS_SIZE_Y:
                mouse_in_cell = i + 8
                break

    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and mouse_in_cell >= 0:
        # Rule changed both by selecting a preset or toggling a bit
        if mouse_in_cell < 8:
            rule ^= 1 << mouse_in_cell
        else:
            rule = PRESET_VALUES[mouse_in_cell - 8]

        # Reset image
        cells[:] = False
        cells[0, IMAGE_WIDTH // 2] = True
        line = 1

    # Compute next lines
    if line < IMAGE_HEIGHT:
        for i in range(LINES_UPDATED_PER_FRAME):
            if line + i >= IMAGE_HEIGHT:
                break
            compute_line(line + i, rule)
        line += LINES_UPDATED_PER_FRAME

        pixels = np.where(cells[:, :, None], BLACK, RAYWHITE)
        pr.update_texture(texture, pixels)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw cellular automaton texture
    pr.draw_texture(texture, 0, SCREEN_HEIGHT - IMAGE_HEIGHT, pr.WHITE)

    # Draw preset values
    for i, value in enumerate(PRESET_VALUES):
        pr.draw_text(f"{value}", 8 + (PRESETS_SIZE_X + 2) * (i // 2), 4 + (PRESETS_SIZE_Y + 2) * (i % 2), 20, pr.GRAY)
        pr.draw_rectangle_lines(4 + (PRESETS_SIZE_X + 2) * (i // 2), 2 + (PRESETS_SIZE_Y + 2) * (i % 2),
                                PRESETS_SIZE_X, PRESETS_SIZE_Y, pr.BLUE)

        # If the mouse is on this preset, highlight it
        if mouse_in_cell == i + 8:
            pr.draw_rectangle_lines_ex((2 + (PRESETS_SIZE_X + 2.0) * (i // 2), (PRESETS_SIZE_Y + 2.0) * (i % 2),
                                        PRESETS_SIZE_X + 4.0, PRESETS_SIZE_Y + 4.0), 3, pr.RED)

    # Draw rule bits
    for i in range(8):
        group_x = DRAW_RULE_START_X - DRAW_RULE_GROUP_SPACING * i
        # The three input bits
        for j in range(3):
            pr.draw_rectangle_lines(group_x + DRAW_RULE_SPACING * j, DRAW_RULE_START_Y,
                                    DRAW_RULE_SIZE, DRAW_RULE_SIZE, pr.GRAY)
            if i & (4 >> j):
                pr.draw_rectangle(group_x + 2 + DRAW_RULE_SPACING * j, DRAW_RULE_START_Y + 2,
                                  DRAW_RULE_INNER_SIZE, DRAW_RULE_INNER_SIZE, pr.BLACK)

        # The output bit
        pr.draw_rectangle_lines(group_x + DRAW_RULE_SPACING, DRAW_RULE_START_Y + DRAW_RULE_SPACING,
                                DRAW_RULE_SIZE, DRAW_RULE_SIZE, pr.BLUE)
        if rule & (1 << i):
            pr.draw_rectangle(group_x + 2 + DRAW_RULE_SPACING, DRAW_RULE_START_Y + 2 + DRAW_RULE_SPACING,
                              DRAW_RULE_INNER_SIZE, DRAW_RULE_INNER_SIZE, pr.BLACK)

        # If the mouse is on this rule bit, highlight it
        if mouse_in_cell == i:
            pr.draw_rectangle_lines_ex((group_x + DRAW_RULE_SPACING - 2.0, DRAW_RULE_START_Y + DRAW_RULE_SPACING - 2.0,
                                        DRAW_RULE_SIZE + 4.0, DRAW_RULE_SIZE + 4.0), 3, pr.RED)

    pr.draw_text(f"RULE: {rule}", DRAW_RULE_START_X + DRAW_RULE_SPACING * 4, DRAW_RULE_START_Y + 1, 30, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
