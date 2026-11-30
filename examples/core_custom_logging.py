"""raylib [core] example - custom logging

Ported from raylib/examples/core/core_custom_logging.c (original by Pablo Marcos Oltra and
Ramon Santamaria, zlib license).
"""
import time

import praylib as pr

LEVELS = {pr.LOG_INFO: "[INFO] : ", pr.LOG_ERROR: "[ERROR]: ", pr.LOG_WARNING: "[WARN] : ", pr.LOG_DEBUG: "[DEBUG]: "}


# Custom logging function: raylib formats the message, python adds time and level
def custom_trace_log(msg_type, text):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {LEVELS.get(msg_type, '')}{text}")


# Set custom logger
pr.set_trace_log_callback(custom_trace_log)

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - custom logging")

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_text("Check out the console output to see the custom logger in action!", 60, 200, 20, pr.LIGHTGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
