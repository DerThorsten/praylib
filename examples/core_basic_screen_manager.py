"""raylib [core] example - basic screen manager

Ported from raylib/examples/core/core_basic_screen_manager.c (original by Ramon Santamaria, zlib license).

NOTE: This example illustrates a very simple screen manager based on a states machines
"""
from enum import Enum

import praylib as pr


class GameScreen(Enum):
    LOGO = 0
    TITLE = 1
    GAMEPLAY = 2
    ENDING = 3


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - basic screen manager")

current_screen = GameScreen.LOGO
frames_counter = 0  # Useful to count frames

pr.set_target_fps(60)


def frame(dt):
    global current_screen, frames_counter
    # Update
    next_pressed = pr.is_key_pressed(pr.KEY_ENTER) or pr.is_gesture_detected(pr.GESTURE_TAP)
    if current_screen == GameScreen.LOGO:
        frames_counter += 1  # Count frames
        # Wait for 2 seconds (120 frames) before jumping to TITLE screen
        if frames_counter > 120:
            current_screen = GameScreen.TITLE
    elif current_screen == GameScreen.TITLE:
        # Press enter to change to GAMEPLAY screen
        if next_pressed:
            current_screen = GameScreen.GAMEPLAY
    elif current_screen == GameScreen.GAMEPLAY:
        # Press enter to change to ENDING screen
        if next_pressed:
            current_screen = GameScreen.ENDING
    elif current_screen == GameScreen.ENDING:
        # Press enter to return to TITLE screen
        if next_pressed:
            current_screen = GameScreen.TITLE

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    if current_screen == GameScreen.LOGO:
        pr.draw_text("LOGO SCREEN", 20, 20, 40, pr.LIGHTGRAY)
        pr.draw_text("WAIT for 2 SECONDS...", 290, 220, 20, pr.GRAY)
    elif current_screen == GameScreen.TITLE:
        pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, pr.GREEN)
        pr.draw_text("TITLE SCREEN", 20, 20, 40, pr.DARKGREEN)
        pr.draw_text("PRESS ENTER or TAP to JUMP to GAMEPLAY SCREEN", 120, 220, 20, pr.DARKGREEN)
    elif current_screen == GameScreen.GAMEPLAY:
        pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, pr.PURPLE)
        pr.draw_text("GAMEPLAY SCREEN", 20, 20, 40, pr.MAROON)
        pr.draw_text("PRESS ENTER or TAP to JUMP to ENDING SCREEN", 130, 220, 20, pr.MAROON)
    elif current_screen == GameScreen.ENDING:
        pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, pr.BLUE)
        pr.draw_text("ENDING SCREEN", 20, 20, 40, pr.DARKBLUE)
        pr.draw_text("PRESS ENTER or TAP to RETURN to TITLE SCREEN", 120, 220, 20, pr.DARKBLUE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
