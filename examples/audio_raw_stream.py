"""raylib [audio] example - raw stream

Ported from raylib/examples/audio/audio_raw_stream.c (original by Ramon Santamaria and James Hofmann, zlib license).
"""
import numpy as np

import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
BUFFER_SIZE = 4096
SAMPLE_RATE = 44100

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - raw stream")

pr.init_audio_device()

# Set the number of samples the stream will keep in memory at a time to BUFFER_SIZE
pr.set_audio_stream_buffer_size_default(BUFFER_SIZE)

# Init raw audio stream (sample rate: 44100, sample size: 32bit-float, channels: 1-mono)
stream = pr.load_audio_stream(SAMPLE_RATE, 32, 1)
pan = 0.0
pr.set_audio_stream_pan(stream, pan)
pr.play_audio_stream(stream)

sine_frequency = 440
new_sine_frequency = 440
sine_index = 0
sine_start_time = 0.0

pr.set_target_fps(30)


def fill_buffer():
    """The next BUFFER_SIZE samples: whole periods of the sine, the frequency changes
    only when a period is complete"""
    global sine_frequency, sine_index, sine_start_time

    wavelength = SAMPLE_RATE // sine_frequency
    first = min(wavelength - sine_index, BUFFER_SIZE)  # samples until the current period ends
    index = sine_index + np.arange(first)
    if first < BUFFER_SIZE:  # a period was completed: switch to the new frequency
        sine_frequency = new_sine_frequency
        sine_start_time = pr.get_time()
        wavelength_new = SAMPLE_RATE // sine_frequency
        rest = np.arange(BUFFER_SIZE - first) % wavelength_new
        buffer = np.concatenate([np.sin(2 * np.pi * index / wavelength),
                                 np.sin(2 * np.pi * rest / wavelength_new)])
        sine_index = (BUFFER_SIZE - first) % wavelength_new
    else:
        buffer = np.sin(2 * np.pi * index / wavelength)
        sine_index += BUFFER_SIZE
    return buffer.astype(np.float32)


def frame(dt):
    global new_sine_frequency, pan

    if pr.is_key_down(pr.KEY_UP):
        new_sine_frequency = min(new_sine_frequency + 10, 12500)

    if pr.is_key_down(pr.KEY_DOWN):
        new_sine_frequency = max(new_sine_frequency - 10, 20)

    if pr.is_key_down(pr.KEY_LEFT):
        pan = max(pan - 0.01, -1.0)
        pr.set_audio_stream_pan(stream, pan)

    if pr.is_key_down(pr.KEY_RIGHT):
        pan = min(pan + 0.01, 1.0)
        pr.set_audio_stream_pan(stream, pan)

    if pr.is_audio_stream_processed(stream):
        pr.update_audio_stream(stream, fill_buffer(), BUFFER_SIZE)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_text(f"sine frequency: {sine_frequency}", SCREEN_WIDTH - 220, 10, 20, pr.RED)
    pr.draw_text(f"pan: {pan:.2f}", SCREEN_WIDTH - 220, 30, 20, pr.RED)
    pr.draw_text("Up/down to change frequency", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text("Left/right to pan", 10, 30, 20, pr.DARKGRAY)

    window_start = int((pr.get_time() - sine_start_time) * SAMPLE_RATE)
    window_size = SAMPLE_RATE // 10
    wavelength = SAMPLE_RATE // sine_frequency

    # Draw a sine wave with the same frequency as the one being sent to the audio stream
    i = np.arange(SCREEN_WIDTH + 1)
    t = window_start + i * window_size // SCREEN_WIDTH
    points = np.stack([i, 250 + 50 * np.sin(2 * np.pi * t / wavelength)], axis=1).astype(np.float32)
    pr.draw_line_strip(points, pr.RED)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
