"""raylib [core] example - storage values

Ported from raylib/examples/core/core_storage_values.c (original by Ramon Santamaria, zlib license).
"""
import struct
from pathlib import Path

import praylib as pr

STORAGE_DATA_FILE = Path("storage.data")  # Storage file

# NOTE: Storage positions must start with 0, directly related to file memory layout
STORAGE_POSITION_SCORE = 0
STORAGE_POSITION_HISCORE = 1


def save_storage_value(position, value):
    """Save integer value to storage file (to defined position).
    NOTE: Storage positions is directly related to file memory layout (4 bytes each integer)"""
    data = bytearray(STORAGE_DATA_FILE.read_bytes()) if STORAGE_DATA_FILE.exists() else bytearray()
    if len(data) < (position + 1) * 4:
        data.extend(bytes((position + 1) * 4 - len(data)))  # increase data size up to position
    struct.pack_into("<i", data, position * 4, value)
    STORAGE_DATA_FILE.write_bytes(data)
    pr.trace_log(pr.LOG_INFO, f"FILEIO: [{STORAGE_DATA_FILE}] Saved storage value: {value}")


def load_storage_value(position):
    """Load integer value from storage file (from defined position).
    NOTE: If requested position could not be found, value 0 is returned"""
    if not STORAGE_DATA_FILE.exists():
        return 0
    data = STORAGE_DATA_FILE.read_bytes()
    if len(data) < (position + 1) * 4:
        pr.trace_log(pr.LOG_WARNING, f"FILEIO: [{STORAGE_DATA_FILE}] Failed to find storage position: {position}")
        return 0
    value = struct.unpack_from("<i", data, position * 4)[0]
    pr.trace_log(pr.LOG_INFO, f"FILEIO: [{STORAGE_DATA_FILE}] Loaded storage value: {value}")
    return value


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - storage values")

score = 0
hiscore = 0
frames_counter = 0

pr.set_target_fps(60)


def frame(dt):
    global score, hiscore, frames_counter
    # Update
    if pr.is_key_pressed(pr.KEY_R):
        score = pr.get_random_value(1000, 2000)
        hiscore = pr.get_random_value(2000, 4000)

    if pr.is_key_pressed(pr.KEY_ENTER):
        save_storage_value(STORAGE_POSITION_SCORE, score)
        save_storage_value(STORAGE_POSITION_HISCORE, hiscore)
    elif pr.is_key_pressed(pr.KEY_SPACE):
        score = load_storage_value(STORAGE_POSITION_SCORE)
        hiscore = load_storage_value(STORAGE_POSITION_HISCORE)

    frames_counter += 1

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text(f"SCORE: {score}", 280, 130, 40, pr.MAROON)
    pr.draw_text(f"HI-SCORE: {hiscore}", 210, 200, 50, pr.BLACK)
    pr.draw_text(f"frames: {frames_counter}", 10, 10, 20, pr.LIME)

    pr.draw_text("Press R to generate random numbers", 220, 40, 20, pr.LIGHTGRAY)
    pr.draw_text("Press ENTER to SAVE values", 250, 310, 20, pr.LIGHTGRAY)
    pr.draw_text("Press SPACE to LOAD values", 252, 350, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
