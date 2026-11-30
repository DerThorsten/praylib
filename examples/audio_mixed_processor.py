"""raylib [audio] example - mixed processor

Ported from raylib/examples/audio/audio_mixed_processor.c (original by hkc, zlib license).
"""
from pathlib import Path

import numpy as np

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "audio"

exponent = 1.0                     # Audio exponentiation value
average_volume = np.zeros(400)     # Average volume history


# Audio processing function: a float32 array (frames, 2), changed in place
# (natively it runs on the audio thread)
def process_audio(buffer):
    buffer[:] = np.sign(buffer) * np.abs(buffer) ** exponent
    average = np.abs(buffer).sum() / len(buffer)  # Temporary average volume

    # Moving history to the left, adding last average value
    average_volume[:-1] = average_volume[1:]
    average_volume[-1] = average


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - mixed processor")

pr.init_audio_device()  # Initialize audio device

pr.attach_audio_mixed_processor(process_audio)

music = pr.load_music_stream(str(RESOURCES / "country.mp3"))
sound = pr.load_sound(str(RESOURCES / "coin.wav"))

pr.play_music_stream(music)

pr.set_target_fps(60)


def frame(dt):
    global exponent

    pr.update_music_stream(music)  # Update music buffer with new stream data

    # Modify processing variables
    if pr.is_key_pressed(pr.KEY_LEFT):
        exponent -= 0.05
    if pr.is_key_pressed(pr.KEY_RIGHT):
        exponent += 0.05
    exponent = min(max(exponent, 0.5), 3.0)

    if pr.is_key_pressed(pr.KEY_SPACE):
        pr.play_sound(sound)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("MUSIC SHOULD BE PLAYING!", 255, 150, 20, pr.LIGHTGRAY)
    pr.draw_text(f"EXPONENT = {exponent:.2f}", 215, 180, 20, pr.LIGHTGRAY)

    pr.draw_rectangle(199, 199, 402, 34, pr.LIGHTGRAY)
    for i, volume in enumerate(average_volume):
        pr.draw_line(201 + i, 232 - int(volume * 32), 201 + i, 232, pr.MAROON)
    pr.draw_rectangle_lines(199, 199, 402, 34, pr.GRAY)

    pr.draw_text("PRESS SPACE TO PLAY OTHER SOUND", 200, 250, 20, pr.LIGHTGRAY)
    pr.draw_text("USE LEFT AND RIGHT ARROWS TO ALTER DISTORTION", 140, 280, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
