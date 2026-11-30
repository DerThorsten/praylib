"""raylib [audio] example - music stream

Ported from raylib/examples/audio/audio_music_stream.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "audio"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - music stream")

pr.init_audio_device()  # Initialize audio device

music = pr.load_music_stream(str(RESOURCES / "country.mp3"))

pr.play_music_stream(music)

time_played = 0.0  # Time played normalized [0.0..1.0]
pause = False  # Music playing paused

pan = 0.0  # Default audio pan center [-1.0..1.0]
pr.set_music_pan(music, pan)

volume = 0.8  # Default audio volume [0.0..1.0]
pr.set_music_volume(music, volume)

pr.set_target_fps(30)  # Set our game to run at 30 frames-per-second


def frame(dt):
    global time_played, pause, pan, volume

    pr.update_music_stream(music)  # Update music buffer with new stream data

    # Restart music playing (stop and play)
    if pr.is_key_pressed(pr.KEY_SPACE):
        pr.stop_music_stream(music)
        pr.play_music_stream(music)

    # Pause/Resume music playing
    if pr.is_key_pressed(pr.KEY_P):
        pause = not pause
        if pause:
            pr.pause_music_stream(music)
        else:
            pr.resume_music_stream(music)

    # Set audio pan
    if pr.is_key_down(pr.KEY_LEFT):
        pan = max(pan - 0.05, -1.0)
        pr.set_music_pan(music, pan)
    elif pr.is_key_down(pr.KEY_RIGHT):
        pan = min(pan + 0.05, 1.0)
        pr.set_music_pan(music, pan)

    # Set audio volume
    if pr.is_key_down(pr.KEY_DOWN):
        volume = max(volume - 0.05, 0.0)
        pr.set_music_volume(music, volume)
    elif pr.is_key_down(pr.KEY_UP):
        volume = min(volume + 0.05, 1.0)
        pr.set_music_volume(music, volume)

    # Get normalized time played for current music stream (no longer than the music)
    time_played = min(pr.get_music_time_played(music) / pr.get_music_time_length(music), 1.0)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("MUSIC SHOULD BE PLAYING!", 255, 150, 20, pr.LIGHTGRAY)

    pr.draw_text("LEFT-RIGHT for PAN CONTROL", 320, 74, 10, pr.DARKBLUE)
    pr.draw_rectangle(300, 100, 200, 12, pr.LIGHTGRAY)
    pr.draw_rectangle_lines(300, 100, 200, 12, pr.GRAY)
    pr.draw_rectangle(int(300 + (pan + 1.0) / 2.0 * 200 - 5), 92, 10, 28, pr.DARKGRAY)

    pr.draw_rectangle(200, 200, 400, 12, pr.LIGHTGRAY)
    pr.draw_rectangle(200, 200, int(time_played * 400.0), 12, pr.MAROON)
    pr.draw_rectangle_lines(200, 200, 400, 12, pr.GRAY)

    pr.draw_text("PRESS SPACE TO RESTART MUSIC", 215, 250, 20, pr.LIGHTGRAY)
    pr.draw_text("PRESS P TO PAUSE/RESUME MUSIC", 208, 280, 20, pr.LIGHTGRAY)

    pr.draw_text("UP-DOWN for VOLUME CONTROL", 320, 334, 10, pr.DARKGREEN)
    pr.draw_rectangle(300, 360, 200, 12, pr.LIGHTGRAY)
    pr.draw_rectangle_lines(300, 360, 200, 12, pr.GRAY)
    pr.draw_rectangle(int(300 + volume * 200 - 5), 352, 10, 28, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
