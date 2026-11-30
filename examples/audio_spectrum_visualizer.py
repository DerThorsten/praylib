"""raylib [audio] example - spectrum visualizer

Ported from raylib/examples/audio/audio_spectrum_visualizer.c (original by IANN, zlib license).
Inspired by Inigo Quilez's https://www.shadertoy.com/
"""
import math
from pathlib import Path

import numpy as np

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "audio"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

MONO = 1
SAMPLE_RATE = 44100
FFT_WINDOW_SIZE = 1024
BUFFER_SIZE = 512
PER_SAMPLE_BIT_DEPTH = 16
AUDIO_STREAM_RING_BUFFER_SIZE = FFT_WINDOW_SIZE * 2
EFFECTIVE_SAMPLE_RATE = SAMPLE_RATE * 0.5
WINDOW_TIME = FFT_WINDOW_SIZE / EFFECTIVE_SAMPLE_RATE
FFT_HISTORICAL_SMOOTHING_DUR = 2.0
MIN_DECIBELS = -100.0  # https://developer.mozilla.org/en-US/docs/Web/API/AnalyserNode/minDecibels
MAX_DECIBELS = -30.0  # https://developer.mozilla.org/en-US/docs/Web/API/AnalyserNode/maxDecibels
INVERSE_DECIBEL_RANGE = 1.0 / (MAX_DECIBELS - MIN_DECIBELS)
DB_TO_LINEAR_SCALE = 20.0 / 2.302585092994046
SMOOTHING_TIME_CONSTANT = 0.8  # https://developer.mozilla.org/en-US/docs/Web/API/AnalyserNode/smoothingTimeConstant
TEXTURE_HEIGHT = 1

# Blackman window https://en.wikipedia.org/wiki/Window_function#Blackman_window
_x = 2.0 * np.pi * np.arange(FFT_WINDOW_SIZE) / (FFT_WINDOW_SIZE - 1.0)
BLACKMAN = 0.42 - 0.5 * np.cos(_x) + 0.08 * np.cos(2.0 * _x)


class FFTData:
    def __init__(self, history_len):
        self.prev_magnitudes = np.zeros(BUFFER_SIZE, dtype=np.float32)
        self.fft_history = np.zeros((history_len, BUFFER_SIZE), dtype=np.float32)
        self.fft_history_len = history_len
        self.history_pos = 0
        self.last_fft_time = 0.0
        self.tapback_pos = 0.01


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - spectrum visualizer")

fft_image = pr.gen_image_color(BUFFER_SIZE, TEXTURE_HEIGHT, pr.WHITE)
fft_texture = pr.load_texture_from_image(fft_image)
buffer_a = pr.load_render_texture(SCREEN_WIDTH, SCREEN_HEIGHT)

shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/fft.fs"))

i_resolution_location = pr.get_shader_location(shader, "iResolution")
i_channel0_location = pr.get_shader_location(shader, "iChannel0")
pr.set_shader_value(shader, i_resolution_location, (SCREEN_WIDTH, SCREEN_HEIGHT), pr.SHADER_UNIFORM_VEC2)
pr.set_shader_value_texture(shader, i_channel0_location, fft_texture)

pr.init_audio_device()
pr.set_audio_stream_buffer_size_default(AUDIO_STREAM_RING_BUFFER_SIZE)

wav = pr.load_wave(str(RESOURCES / "country.mp3"))
pr.wave_format(wav, SAMPLE_RATE, PER_SAMPLE_BIT_DEPTH, MONO)
# The samples as 16 bit pcm (load_wave_samples gives floats in [-1, 1])
wav_pcm16 = (pr.load_wave_samples(wav).mean(axis=1) * 32767).astype(np.int16)

audio_stream = pr.load_audio_stream(SAMPLE_RATE, PER_SAMPLE_BIT_DEPTH, MONO)
pr.play_audio_stream(audio_stream)

fft = FFTData(math.ceil(FFT_HISTORICAL_SMOOTHING_DUR / WINDOW_TIME) + 1)

wav_cursor = 0
audio_samples = np.zeros(FFT_WINDOW_SIZE, dtype=np.float32)
fft_pixels = np.zeros((TEXTURE_HEIGHT, BUFFER_SIZE, 4), dtype=np.uint8)  # only the red channel is used

pr.set_target_fps(60)


def capture_frame(fft_data, audio_samples):
    spectrum = np.fft.fft(audio_samples * BLACKMAN)[:BUFFER_SIZE]
    linear_magnitude = np.abs(spectrum) / FFT_WINDOW_SIZE

    smoothed_magnitude = (SMOOTHING_TIME_CONSTANT * fft_data.prev_magnitudes
                          + (1.0 - SMOOTHING_TIME_CONSTANT) * linear_magnitude)
    fft_data.prev_magnitudes = smoothed_magnitude

    db = np.log(np.maximum(smoothed_magnitude, 1e-40)) * DB_TO_LINEAR_SCALE
    normalized = (db - MIN_DECIBELS) * INVERSE_DECIBEL_RANGE

    fft_data.last_fft_time = pr.get_time()
    fft_data.fft_history[fft_data.history_pos] = np.clip(normalized, 0.0, 1.0)
    fft_data.history_pos = (fft_data.history_pos + 1) % fft_data.fft_history_len


def render_frame(fft_data, pixels):
    frames_since_tapback = math.floor(fft_data.tapback_pos / WINDOW_TIME)
    frames_since_tapback = min(max(frames_since_tapback, 0), fft_data.fft_history_len - 1)

    history_position = (fft_data.history_pos - 1 - frames_since_tapback) % fft_data.fft_history_len

    amplitude = fft_data.fft_history[history_position]
    pixels[0, :, 0] = (amplitude * 255).astype(np.uint8)


def frame(dt):
    global wav_cursor, audio_samples

    while pr.is_audio_stream_processed(audio_stream):
        idx = (wav_cursor + np.arange(AUDIO_STREAM_RING_BUFFER_SIZE)) % len(wav_pcm16)
        chunk_samples = wav_pcm16[idx]
        wav_cursor = (wav_cursor + AUDIO_STREAM_RING_BUFFER_SIZE) % len(wav_pcm16)

        pr.update_audio_stream(audio_stream, chunk_samples, AUDIO_STREAM_RING_BUFFER_SIZE)

        pairs = chunk_samples.astype(np.float32).reshape(FFT_WINDOW_SIZE, 2)
        audio_samples = pairs.sum(axis=1) * 0.5 / 32767.0

    capture_frame(fft, audio_samples)
    render_frame(fft, fft_pixels)
    pr.update_texture(fft_texture, fft_pixels)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_shader_mode(shader)
    pr.set_shader_value_texture(shader, i_channel0_location, fft_texture)
    pr.draw_texture_rec(buffer_a.texture, (0, 0, SCREEN_WIDTH, -SCREEN_HEIGHT), (0, 0), pr.WHITE)
    pr.end_shader_mode()

    pr.end_drawing()


pr.set_main_loop_callback(frame)
