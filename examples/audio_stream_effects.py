"""raylib [audio] example - stream effects

Ported from raylib/examples/audio/audio_stream_effects.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import numpy as np

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "audio"

# Audio effect: lowpass filter (one pole RC filter, 70 Hz)
low = np.zeros(2)
CUTOFF = 70.0 / 44100.0
K = CUTOFF / (CUTOFF + 0.1591549431)  # RC filter formula


def audio_process_effect_lpf(buffer):
    # low += K*(x - low) per frame, without a python loop: in closed form,
    # low[n] = a^n*low[-1] + K*sum(a^(n-j)*x[j]), a = 1 - K (in chunks: a^-n stays small)
    a = 1.0 - K
    for start in range(0, len(buffer), 512):
        x = buffer[start:start + 512].astype(np.float64)
        powers = a ** np.arange(1, len(x) + 1)[:, None]
        y = powers * (low + K * np.cumsum(x / powers, axis=0))
        buffer[start:start + 512] = y
        low[:] = y[-1]


# Audio effect: delay (1 second: device sample rate frames)
delay_buffer = np.zeros((48000, 2), np.float32)
delay_index = 0


def audio_process_effect_delay(buffer):
    global delay_index
    index = (delay_index + np.arange(len(buffer))) % len(delay_buffer)
    buffer[:] = 0.5 * buffer + 0.5 * delay_buffer[index]
    delay_buffer[index] = buffer
    delay_index = (delay_index + len(buffer)) % len(delay_buffer)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - stream effects")

pr.init_audio_device()  # Initialize audio device

music = pr.load_music_stream(str(RESOURCES / "country.mp3"))

pr.play_music_stream(music)

time_played = 0.0            # Time played normalized [0.0f..1.0f]
pause = False                # Music playing paused
enable_effect_lpf = False    # Enable effect low-pass-filter
enable_effect_delay = False  # Enable effect delay (1 second)

pr.set_target_fps(60)


def frame(dt):
    global time_played, pause, enable_effect_lpf, enable_effect_delay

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

    # Add/Remove effect: lowpass filter
    if pr.is_key_pressed(pr.KEY_F):
        enable_effect_lpf = not enable_effect_lpf
        if enable_effect_lpf:
            pr.attach_audio_stream_processor(music.stream, audio_process_effect_lpf)
        else:
            pr.detach_audio_stream_processor(music.stream, audio_process_effect_lpf)

    # Add/Remove effect: delay
    if pr.is_key_pressed(pr.KEY_D):
        enable_effect_delay = not enable_effect_delay
        if enable_effect_delay:
            pr.attach_audio_stream_processor(music.stream, audio_process_effect_delay)
        else:
            pr.detach_audio_stream_processor(music.stream, audio_process_effect_delay)

    # Get normalized time played for current music stream
    time_played = min(pr.get_music_time_played(music) / pr.get_music_time_length(music), 1.0)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text("MUSIC SHOULD BE PLAYING!", 245, 150, 20, pr.LIGHTGRAY)

    pr.draw_rectangle(200, 180, 400, 12, pr.LIGHTGRAY)
    pr.draw_rectangle(200, 180, int(time_played * 400.0), 12, pr.MAROON)
    pr.draw_rectangle_lines(200, 180, 400, 12, pr.GRAY)

    pr.draw_text("PRESS SPACE TO RESTART MUSIC", 215, 230, 20, pr.LIGHTGRAY)
    pr.draw_text("PRESS P TO PAUSE/RESUME MUSIC", 208, 260, 20, pr.LIGHTGRAY)

    pr.draw_text(f"PRESS F TO TOGGLE LPF EFFECT: {'ON' if enable_effect_lpf else 'OFF'}", 200, 320, 20, pr.GRAY)
    pr.draw_text(f"PRESS D TO TOGGLE DELAY EFFECT: {'ON' if enable_effect_delay else 'OFF'}", 180, 350, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
