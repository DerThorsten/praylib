"""raylib [audio] example - sound loading

Ported from raylib/examples/audio/audio_sound_loading.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "audio"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - sound loading")

pr.init_audio_device()  # Initialize audio device

fx_wav = pr.load_sound(str(RESOURCES / "sound.wav"))  # Load WAV audio file
fx_ogg = pr.load_sound(str(RESOURCES / "target.ogg"))  # Load OGG audio file

pr.set_target_fps(60)


def frame(dt):
    if pr.is_key_pressed(pr.KEY_SPACE):
        pr.play_sound(fx_wav)  # Play WAV sound
    if pr.is_key_pressed(pr.KEY_ENTER):
        pr.play_sound(fx_ogg)  # Play OGG sound

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("Press SPACE to PLAY the WAV sound!", 200, 180, 20, pr.LIGHTGRAY)
    pr.draw_text("Press ENTER to PLAY the OGG sound!", 200, 220, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
