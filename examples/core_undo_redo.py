"""raylib [core] example - undo redo

Ported from raylib/examples/core/core_undo_redo.c (original by Ramon Santamaria, zlib license).
"""
from dataclasses import dataclass, replace

import praylib as pr

MAX_UNDO_STATES = 26  # Maximum undo states supported for the ring buffer

GRID_CELL_SIZE = 24
MAX_GRID_CELLS_X = 30
MAX_GRID_CELLS_Y = 13


@dataclass
class PlayerState:
    """Contains all player data that needs to be affected by undo/redo"""
    x: int
    y: int
    color: tuple  # (r, g, b, a)


def draw_undo_buffer(position, first_undo_index, last_undo_index, current_undo_index, slot_size):
    """Draw undo system visualization logic
    NOTE: Visualizing the ring buffer array, every square can store a player state"""
    px, py = int(position.x), int(position.y)

    def slots(indices, fill, line):
        for i in indices:
            pr.draw_rectangle(px + slot_size * i, py, slot_size, slot_size, fill)
            pr.draw_rectangle_lines(px + slot_size * i, py, slot_size, slot_size, line)

    # Draw index marks
    pr.draw_rectangle(px + 8 + slot_size * current_undo_index, py - 10, 8, 8, pr.RED)
    pr.draw_rectangle_lines(px + 2 + slot_size * first_undo_index, py + 27, 8, 8, pr.BLACK)
    pr.draw_rectangle(px + 14 + slot_size * last_undo_index, py + 27, 8, 8, pr.BLACK)

    # Draw background gray slots
    slots(range(MAX_UNDO_STATES), pr.LIGHTGRAY, pr.GRAY)

    # Draw occupied slots: firstUndoIndex --> lastUndoIndex
    if first_undo_index <= last_undo_index:
        slots(range(first_undo_index, last_undo_index + 1), pr.SKYBLUE, pr.BLUE)
    else:
        slots(range(first_undo_index, MAX_UNDO_STATES), pr.SKYBLUE, pr.BLUE)
        slots(range(0, last_undo_index + 1), pr.SKYBLUE, pr.BLUE)

    # Draw occupied slots: firstUndoIndex --> currentUndoIndex
    if first_undo_index < current_undo_index:
        slots(range(first_undo_index, current_undo_index), pr.GREEN, pr.LIME)
    elif current_undo_index < first_undo_index:
        slots(range(first_undo_index, MAX_UNDO_STATES), pr.GREEN, pr.LIME)
        slots(range(0, current_undo_index), pr.GREEN, pr.LIME)

    # Draw current selected UNDO slot
    slots([current_undo_index], pr.GOLD, pr.ORANGE)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# We have multiple options to implement an Undo/Redo system
# Probably the most professional one is using the Command pattern to
# define Actions and store those actions into an array as the events happen,
# raylib internal Automation System actually uses a similar approach,
# but in this example we are using another more simple solution,
# just record PlayerState changes when detected, checking for changes every certain frames
# This approach requires more memory and is more performance costly but it is quite simple to implement

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - undo redo")

# Undo/redo system variables
current_undo_index = 0
first_undo_index = 0
last_undo_index = 0
undo_frame_counter = 0
undo_info_pos = pr.Vector2(110, 400)

# Init current player state and undo/redo recorded states array
player = PlayerState(10, 10, tuple(pr.RED))

# Init undo buffer to store MAX_UNDO_STATES states, all set to the current state
states = [replace(player) for _ in range(MAX_UNDO_STATES)]

# Grid variables
grid_position = pr.Vector2(40, 60)

pr.set_target_fps(60)


def draw_cell(state, color, size=GRID_CELL_SIZE):
    pr.draw_rectangle(int(grid_position.x) + state.x * GRID_CELL_SIZE, int(grid_position.y) + state.y * GRID_CELL_SIZE,
                      size, size, color)


def frame(dt):
    global player, current_undo_index, first_undo_index, last_undo_index, undo_frame_counter
    # Update
    # Player movement logic
    if pr.is_key_pressed(pr.KEY_RIGHT):
        player.x += 1
    elif pr.is_key_pressed(pr.KEY_LEFT):
        player.x -= 1
    elif pr.is_key_pressed(pr.KEY_UP):
        player.y -= 1
    elif pr.is_key_pressed(pr.KEY_DOWN):
        player.y += 1

    # Make sure player does not go out of bounds
    player.x = min(max(player.x, 0), MAX_GRID_CELLS_X - 1)
    player.y = min(max(player.y, 0), MAX_GRID_CELLS_Y - 1)

    # Player color change logic
    if pr.is_key_pressed(pr.KEY_SPACE):
        player.color = (pr.get_random_value(20, 255), pr.get_random_value(20, 220), pr.get_random_value(20, 240), 255)

    # Undo state change logic
    undo_frame_counter += 1

    # Waiting a number of frames before checking if we should store a new state snapshot
    if undo_frame_counter >= 2:  # Checking every 2 frames
        if states[current_undo_index] != player:
            # Move cursor to next available position of the undo ring buffer to record state
            current_undo_index = (current_undo_index + 1) % MAX_UNDO_STATES
            if current_undo_index == first_undo_index:
                first_undo_index = (first_undo_index + 1) % MAX_UNDO_STATES

            states[current_undo_index] = replace(player)
            last_undo_index = current_undo_index

        undo_frame_counter = 0

    # Recover previous state from buffer: CTRL+Z
    if pr.is_key_down(pr.KEY_LEFT_CONTROL) and pr.is_key_pressed(pr.KEY_Z):
        if current_undo_index != first_undo_index:
            current_undo_index = (current_undo_index - 1) % MAX_UNDO_STATES
            player = replace(states[current_undo_index])

    # Recover next state from buffer: CTRL+Y
    if pr.is_key_down(pr.KEY_LEFT_CONTROL) and pr.is_key_pressed(pr.KEY_Y):
        if current_undo_index != last_undo_index:
            next_undo_index = (current_undo_index + 1) % MAX_UNDO_STATES
            if next_undo_index != first_undo_index:
                current_undo_index = next_undo_index
                player = replace(states[current_undo_index])

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw controls info
    pr.draw_text("[ARROWS] MOVE PLAYER - [SPACE] CHANGE PLAYER COLOR", 40, 20, 20, pr.DARKGRAY)

    # Draw player visited cells recorded by undo
    # NOTE: Remember we are using a ring buffer approach so,
    # some cells info could start at the end of the array and end at the beginning
    if last_undo_index > first_undo_index:
        visited = range(first_undo_index, current_undo_index)
    elif first_undo_index > last_undo_index:
        if last_undo_index < current_undo_index < MAX_UNDO_STATES:
            visited = range(first_undo_index, current_undo_index)
        else:
            visited = [*range(first_undo_index, MAX_UNDO_STATES), *range(0, current_undo_index)]
    else:
        visited = []
    for i in visited:
        draw_cell(states[i], pr.LIGHTGRAY)

    # Draw game grid
    gx, gy = int(grid_position.x), int(grid_position.y)
    for y in range(MAX_GRID_CELLS_Y + 1):
        pr.draw_line(gx, gy + y * GRID_CELL_SIZE, gx + MAX_GRID_CELLS_X * GRID_CELL_SIZE, gy + y * GRID_CELL_SIZE, pr.GRAY)
    for x in range(MAX_GRID_CELLS_X + 1):
        pr.draw_line(gx + x * GRID_CELL_SIZE, gy, gx + x * GRID_CELL_SIZE, gy + MAX_GRID_CELLS_Y * GRID_CELL_SIZE, pr.GRAY)

    # Draw player
    draw_cell(player, player.color, GRID_CELL_SIZE + 1)

    # Draw undo system buffer info
    pr.draw_text("UNDO STATES:", int(undo_info_pos.x) - 85, int(undo_info_pos.y) + 9, 10, pr.DARKGRAY)
    draw_undo_buffer(undo_info_pos, first_undo_index, last_undo_index, current_undo_index, 24)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
