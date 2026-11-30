"""raylib [audio] example - sound positioning

Ported from raylib/examples/audio/audio_sound_positioning.c (original by Le Juez Victor, zlib license).
"""
import math
from pathlib import Path

import praylib as pr
from praylib import raymath as rm

RESOURCES = Path(__file__).parent / "resources" / "audio"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [audio] example - sound positioning")

pr.init_audio_device()

sound = pr.load_sound(str(RESOURCES / "coin.wav"))

camera = pr.Camera3D(position=(0, 5, 5), target=(0, 0, 0), up=(0, 1, 0), fovy=60,
                     projection=pr.CAMERA_PERSPECTIVE)

pr.disable_cursor()

pr.set_target_fps(60)


def set_sound_position(listener, sound, position, max_dist):
    """Set sound 3d position"""
    # Calculate direction vector and distance between listener and sound source
    direction = rm.vector3_subtract(position, listener.position)
    distance = rm.vector3_length(direction)

    # Apply logarithmic distance attenuation and clamp between 0-1
    attenuation = rm.clamp(1.0 / (1.0 + distance / max_dist), 0.0, 1.0)

    # Calculate normalized vectors for spatial positioning
    normalized_direction = rm.vector3_normalize(direction)
    forward = rm.vector3_normalize(rm.vector3_subtract(listener.target, listener.position))
    right = rm.vector3_normalize(rm.vector3_cross_product(forward, listener.up))

    # Reduce volume for sounds behind the listener
    dot_product = rm.vector3_dot_product(forward, normalized_direction)
    if dot_product < 0.0:
        attenuation *= 1.0 + dot_product * 0.5

    # Set stereo panning based on sound position relative to listener
    pan = rm.vector3_dot_product(normalized_direction, right)

    # Apply final sound properties
    pr.set_sound_volume(sound, attenuation)
    pr.set_sound_pan(sound, pan)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_FREE)

    th = pr.get_time()
    sphere_pos = pr.Vector3(5.0 * math.cos(th), 0.0, 5.0 * math.sin(th))

    set_sound_position(camera, sound, sphere_pos, 1.0)

    if not pr.is_sound_playing(sound):
        pr.play_sound(sound)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_grid(10, 2)
    pr.draw_sphere(sphere_pos, 0.5, pr.RED)
    pr.end_mode_3d()

    pr.end_drawing()


pr.set_main_loop_callback(frame)
