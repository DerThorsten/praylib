"""raylib [audio] example - sound multi

Ported from raylib/examples/audio/audio_sound_multi.c (original by Jeffery Myers, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "audio"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
MAX_SOUNDS = 10
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - sound multi")

pr.init_audio_device()  # Initialize audio device

# Load audio file into the first slot as the 'source' sound,
# this sound owns the sample data
source = pr.load_sound(str(RESOURCES / "sound.wav"))

# Load an alias of the sound into slots 1-9. These do not own the sound data, but can be played
sound_array = [source] + [pr.load_sound_alias(source) for _ in range(1, MAX_SOUNDS)]

current_sound = 0  # Set the sound list to the start

pr.set_target_fps(60)


def frame(dt):
    global current_sound

    if pr.is_key_pressed(pr.KEY_SPACE):
        pr.play_sound(sound_array[current_sound])  # Play the next open sound slot
        # Increment the sound slot, if it is out of bounds, go back to 0
        current_sound = (current_sound + 1) % MAX_SOUNDS

        # NOTE: Another approach would be to look at the list for the first sound
        # that is not playing and use that slot

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("Press SPACE to PLAY a WAV sound!", 200, 180, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
