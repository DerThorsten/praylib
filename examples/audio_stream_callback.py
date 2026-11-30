"""raylib [audio] example - stream callback

Ported from raylib/examples/audio/audio_stream_callback.c (original by Dan Hoang, zlib license).
"""
import numpy as np

import praylib as pr

BUFFER_SIZE = 4096
SAMPLE_RATE = 44100

wave_frequency = 440
new_wave_frequency = 440
wave_index = 0

# Buffer to keep the last second of uploaded audio, part of which will be drawn on the screen
history = np.zeros(SAMPLE_RATE, np.float32)


# the wave shapes: samples at the indices `i` of a period `wavelength` long
def sine(i, wavelength):
    return np.sin(2 * np.pi * i / wavelength)


def square(i, wavelength):
    return np.where(i < wavelength // 2, 1.0, -1.0)


def triangle(i, wavelength):
    half = wavelength // 2
    return np.where(i < half, -1 + 2.0 * i / half, 1 - 2.0 * (i - half) / half)


def sawtooth(i, wavelength):
    return -1 + 2.0 * i / wavelength


WAVES = [sine, square, triangle, sawtooth]
wave_type = 0


# Called whenever the stream is out of samples: fills the float32 array (frames, 1).
# The frequency changes at the end of a period (no click).
def wave_callback(buffer):
    global wave_frequency, wave_index, history
    frames = len(buffer)
    wave = WAVES[wave_type]
    wavelength = SAMPLE_RATE // wave_frequency

    # the rest of the current period, then periods of the new frequency
    first = min(wavelength - wave_index, frames)
    buffer[:first, 0] = wave(wave_index + np.arange(first), wavelength)
    wave_index += first
    if wave_index >= wavelength:
        wave_frequency = new_wave_frequency
        wavelength = SAMPLE_RATE // wave_frequency
        indices = np.arange(frames - first) % wavelength
        buffer[first:, 0] = wave(indices, wavelength)
        wave_index = (frames - first) % wavelength

    # Save the synthesized samples for later drawing
    history = np.concatenate((history[frames:], buffer[:, 0]))


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - stream callback")

pr.init_audio_device()

# Set the number of samples the stream will keep in memory at a time to BUFFER_SIZE
pr.set_audio_stream_buffer_size_default(BUFFER_SIZE)

# Init raw audio stream (sample rate: 44100, sample size: 32bit-float, channels: 1-mono)
stream = pr.load_audio_stream(SAMPLE_RATE, 32, 1)
pr.play_audio_stream(stream)

# wave_callback is called whenever stream is out of samples
pr.set_audio_stream_callback(stream, wave_callback)

pr.set_target_fps(30)


def frame(dt):
    global new_wave_frequency, wave_type

    if pr.is_key_down(pr.KEY_UP):
        new_wave_frequency = min(new_wave_frequency + 10, 12500)
    if pr.is_key_down(pr.KEY_DOWN):
        new_wave_frequency = max(new_wave_frequency - 10, 20)

    if pr.is_key_pressed(pr.KEY_LEFT):
        wave_type = (wave_type - 1) % len(WAVES)
    if pr.is_key_pressed(pr.KEY_RIGHT):
        wave_type = (wave_type + 1) % len(WAVES)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_text(f"frequency: {new_wave_frequency}", SCREEN_WIDTH - 220, 10, 20, pr.RED)
    pr.draw_text(f"wave type: {WAVES[wave_type].__name__}", SCREEN_WIDTH - 220, 30, 20, pr.RED)
    pr.draw_text("Up/down to change frequency", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text("Left/right to change wave type", 10, 30, 20, pr.DARKGRAY)

    # Draw the last 10 ms of uploaded audio
    start = SAMPLE_RATE - SAMPLE_RATE // 100
    samples = history[start + np.arange(SCREEN_WIDTH) * (SAMPLE_RATE // 100) // SCREEN_WIDTH]
    for i in range(SCREEN_WIDTH - 1):
        pr.draw_line_v((i, 250 - 50 * samples[i]), (i + 1, 250 - 50 * samples[i + 1]), pr.RED)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
