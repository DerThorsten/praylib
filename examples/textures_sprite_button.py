"""raylib [textures] example - sprite button

Ported from raylib/examples/textures/textures_sprite_button.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
NUM_FRAMES = 3  # Number of frames (rectangles) for the button sprite texture

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - sprite button")

pr.init_audio_device()  # Initialize audio device
fx_button = pr.load_sound(str(RESOURCES / "buttonfx.wav"))  # Load button sound

button = pr.load_texture(str(RESOURCES / "button.png"))  # Load button texture

# Define frame rectangle for drawing
frame_height = button.height / NUM_FRAMES
source_rec = pr.Rectangle(0, 0, button.width, frame_height)

# Define button bounds on screen
btn_bounds = pr.Rectangle(SCREEN_WIDTH / 2 - button.width / 2, SCREEN_HEIGHT / 2 - frame_height / 2,
                          button.width, frame_height)

pr.set_target_fps(60)


def frame(dt):
    mouse_point = pr.get_mouse_position()
    btn_action = False  # Button action should be activated

    # Check button state: 0-NORMAL, 1-MOUSE_HOVER, 2-PRESSED
    if pr.check_collision_point_rec(mouse_point, btn_bounds):
        btn_state = 2 if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT) else 1
        if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
            btn_action = True
    else:
        btn_state = 0

    if btn_action:
        pr.play_sound(fx_button)
        # TODO: Any desired action

    # Calculate button frame rectangle to draw depending on button state
    source_rec.y = btn_state * frame_height

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_texture_rec(button, source_rec, (btn_bounds.x, btn_bounds.y), pr.WHITE)  # Draw button frame

    pr.end_drawing()


pr.set_main_loop_callback(frame)
