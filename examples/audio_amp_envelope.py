"""raylib [audio] example - amp envelope

Ported from raylib/examples/audio/audio_amp_envelope.c (original by Arbinda Rizki Muhammad, zlib license).
"""
import math
from dataclasses import dataclass
from enum import Enum

import numpy as np

import praylib as pr
from praylib import gui

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
BUFFER_SIZE = 4096
SAMPLE_RATE = 44100
FREQUENCY = 440


class ADSRState(Enum):  # Wave state
    IDLE = 0
    ATTACK = 1
    DECAY = 2
    SUSTAIN = 3
    RELEASE = 4


@dataclass
class Envelope:  # Grouping all ADSR parameters and state
    attack_time: float = 1.0
    decay_time: float = 1.0
    sustain_level: float = 0.5
    release_time: float = 1.0
    current_value: float = 0.0
    state: ADSRState = ADSRState.IDLE


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - amp envelope")

pr.init_audio_device()

# Set the number of samples the stream will keep in memory at a time to BUFFER_SIZE
pr.set_audio_stream_buffer_size_default(BUFFER_SIZE)
buffer = np.zeros(BUFFER_SIZE, dtype=np.float32)

# Init raw audio stream (sample rate: 44100, sample size: 32bit-float, channels: 1-mono)
stream = pr.load_audio_stream(SAMPLE_RATE, 32, 1)

audio_time = 0.0  # Init phase

env = Envelope()

pr.set_target_fps(60)


def update_envelope(env, n):
    """The envelope value of the next n samples (raylib updates it once per sample;
    here each stage is one linear ramp)"""
    values = np.empty(n, dtype=np.float32)
    sample_time = 1.0 / SAMPLE_RATE  # The time delta for ONE sample (1/44100)
    i = 0
    while i < n:
        if env.state == ADSRState.ATTACK:
            rate, target, final, next_state = 1.0 / env.attack_time * sample_time, 1.0, 1.0, ADSRState.DECAY
        elif env.state == ADSRState.DECAY:
            rate = -(1.0 - env.sustain_level) / env.decay_time * sample_time
            target, final, next_state = env.sustain_level, env.sustain_level, ADSRState.SUSTAIN
        elif env.state == ADSRState.RELEASE:
            # Use a small threshold to avoid infinite tail
            rate, target, final, next_state = -env.sustain_level / env.release_time * sample_time, 0.001, 0.0, ADSRState.IDLE
        else:  # SUSTAIN holds the sustain level, IDLE the current value
            if env.state == ADSRState.SUSTAIN:
                env.current_value = env.sustain_level
            values[i:] = env.current_value
            break

        # Samples until the target is reached (at least one)
        steps = max(1, math.ceil((target - env.current_value) / rate)) if rate != 0.0 else 1
        k = min(steps, n - i)
        values[i:i + k] = env.current_value + rate * np.arange(1, k + 1)
        if k == steps:  # stage done
            values[i + k - 1] = final
            env.state = next_state
        env.current_value = float(values[i + k - 1])
        i += k
    return values


def draw_adsr_graph(env, bounds):
    pr.draw_rectangle_rec(bounds, pr.fade(pr.LIGHTGRAY, 0.3))
    pr.draw_rectangle_lines_ex(bounds, 1, pr.GRAY)

    # Fixed visual width for sustain stage since it's an amplitude not a time value
    sustain_width = 1.0

    # Total time to visualize (sum of A, D, R + a padding for Sustain)
    total_time = env.attack_time + env.decay_time + sustain_width + env.release_time

    scale_x = bounds.width / total_time
    scale_y = bounds.height

    start = (bounds.x, bounds.y + bounds.height)
    peak = (start[0] + env.attack_time * scale_x, bounds.y)
    sustain = (peak[0] + env.decay_time * scale_x, bounds.y + (1.0 - env.sustain_level) * scale_y)
    rel = (sustain[0] + sustain_width * scale_x, sustain[1])
    end = (rel[0] + env.release_time * scale_x, bounds.y + bounds.height)

    pr.draw_line_v(start, peak, pr.SKYBLUE)
    pr.draw_line_v(peak, sustain, pr.BLUE)
    pr.draw_line_v(sustain, rel, pr.DARKBLUE)
    pr.draw_line_v(rel, end, pr.ORANGE)

    pr.draw_text("ADSR Visualizer", int(bounds.x), int(bounds.y - 20), 10, pr.DARKGRAY)


def frame(dt):
    global buffer, audio_time

    if pr.is_key_pressed(pr.KEY_SPACE):
        env.state = ADSRState.ATTACK

    if pr.is_key_released(pr.KEY_SPACE) and env.state != ADSRState.IDLE:
        env.state = ADSRState.RELEASE

    if pr.is_audio_stream_processed(stream):
        if env.state != ADSRState.IDLE or env.current_value > 0.0:
            t = audio_time + np.arange(BUFFER_SIZE) / SAMPLE_RATE
            buffer = (update_envelope(env, BUFFER_SIZE) * np.sin(2.0 * np.pi * FREQUENCY * t)).astype(np.float32)
            audio_time += BUFFER_SIZE / SAMPLE_RATE
        else:
            # Clear buffer if silent to avoid looping noise
            buffer[:] = 0.0
            audio_time = 0.0

        pr.update_audio_stream(stream, buffer, BUFFER_SIZE)

    if not pr.is_audio_stream_playing(stream):
        pr.play_audio_stream(stream)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    _, env.attack_time = gui.slider_bar((100, 60, 400, 30), "Attack (s)", f"{env.attack_time:2.2f}s", env.attack_time, 0.1, 3.0)
    _, env.decay_time = gui.slider_bar((100, 100, 400, 30), "Decay (s)", f"{env.decay_time:2.2f}s", env.decay_time, 0.1, 3.0)
    _, env.sustain_level = gui.slider_bar((100, 140, 400, 30), "Sustain", f"{env.sustain_level:2.2f}", env.sustain_level, 0.0, 1.0)
    _, env.release_time = gui.slider_bar((100, 180, 400, 30), "Release (s)", f"{env.release_time:2.2f}s", env.release_time, 0.1, 3.0)

    draw_adsr_graph(env, pr.Rectangle(100, 250, 400, 100))

    pr.draw_circle_v((520, 350 - env.current_value * 100), 5, pr.MAROON)
    pr.draw_text(f"Current Gain: {env.current_value:2.2f}", 535, int(345 - env.current_value * 100), 10, pr.MAROON)

    pr.draw_text("Press SPACE to PLAY the sound!", 200, 400, 20, pr.LIGHTGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
