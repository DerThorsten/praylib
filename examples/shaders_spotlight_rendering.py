"""raylib [shaders] example - spotlight rendering

Ported from raylib/examples/shaders/shaders_spotlight_rendering.c (original by Chris Camacho, zlib license).

The right hand side of the screen there is just enough light to see whats going on
without the spot light, great for a stealth type game where you have to avoid the
spotlights. The left hand side of the screen is in pitch dark except for where the
spotlights are.
"""
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

import praylib as pr

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

MAX_SPOTS = 3  # NOTE: It must be the same as define in shader
MAX_STARS = 400


@dataclass
class Spot:
    position: list
    speed: list
    inner: float
    radius: float
    # Shader locations
    position_loc: int
    inner_loc: int
    radius_loc: int


# Stars in the star field have a position and velocity (numpy arrays, one row per star)
star_position = np.zeros((MAX_STARS, 2), dtype=np.float32)
star_speed = np.zeros((MAX_STARS, 2), dtype=np.float32)


def reset_stars(mask):
    """Reset the stars selected by the boolean mask to the screen centre, with a new random speed."""
    n = int(mask.sum())
    speed = np.random.randint(-1000, 1001, (n, 2)) / 100.0
    while True:  # (a speed of exactly 0 in x and at most 1 in y is not allowed)
        bad = (speed[:, 0] == 0) & (np.abs(speed[:, 1]) <= 1)
        if not bad.any():
            break
        speed[bad] = np.random.randint(-1000, 1001, (int(bad.sum()), 2)) / 100.0
    star_speed[mask] = speed
    star_position[mask] = np.array([pr.get_screen_width() / 2.0, pr.get_screen_height() / 2.0]) + speed * 8.0


def update_stars():
    """Move the stars, resetting them if they go offscreen."""
    star_position[:] += star_speed
    x, y = star_position[:, 0], star_position[:, 1]
    reset_stars((x < 0) | (x > pr.get_screen_width()) | (y < 0) | (y > pr.get_screen_height()))


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - spotlight rendering")
pr.hide_cursor()

tex_ray = pr.load_texture(str(RESOURCES / "raysan.png"))

reset_stars(np.ones(MAX_STARS, dtype=bool))

# Progress all the stars on, so they don't all start in the centre
for _ in range(SCREEN_WIDTH // 2):
    update_stars()

frame_counter = 0

# Use default vert shader
shdr_spot = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/spotlight.fs"))

# Tell the shader how wide the screen is so we can have
# a pitch black half and a dimly lit half
w_loc = pr.get_shader_location(shdr_spot, "screenWidth")
pr.set_shader_value(shdr_spot, w_loc, float(pr.get_screen_width()), pr.SHADER_UNIFORM_FLOAT)

# Randomize the locations and velocities of the spotlights
# and initialize the shader locations
spots = []
for i in range(MAX_SPOTS):
    speed = [0.0, 0.0]
    while abs(speed[0]) + abs(speed[1]) < 2:
        speed = [pr.get_random_value(-400, 40) / 25.0, pr.get_random_value(-400, 40) / 25.0]

    spot = Spot(
        position=[float(pr.get_random_value(64, SCREEN_WIDTH - 64)), float(pr.get_random_value(64, SCREEN_HEIGHT - 64))],
        speed=speed,
        inner=28.0 * (i + 1),
        radius=48.0 * (i + 1),
        position_loc=pr.get_shader_location(shdr_spot, f"spots[{i}].pos"),
        inner_loc=pr.get_shader_location(shdr_spot, f"spots[{i}].inner"),
        radius_loc=pr.get_shader_location(shdr_spot, f"spots[{i}].radius"),
    )
    pr.set_shader_value(shdr_spot, spot.position_loc, spot.position, pr.SHADER_UNIFORM_VEC2)
    pr.set_shader_value(shdr_spot, spot.inner_loc, spot.inner, pr.SHADER_UNIFORM_FLOAT)
    pr.set_shader_value(shdr_spot, spot.radius_loc, spot.radius, pr.SHADER_UNIFORM_FLOAT)
    spots.append(spot)

pr.set_target_fps(60)


def frame(dt):
    global frame_counter
    frame_counter += 1

    # Move the stars, resetting them if the go offscreen
    update_stars()

    # Update the spots, send them to the shader
    for i, spot in enumerate(spots):
        if i == 0:
            mp = pr.get_mouse_position()
            spot.position = [mp.x, SCREEN_HEIGHT - mp.y]
        else:
            spot.position[0] += spot.speed[0]
            spot.position[1] += spot.speed[1]

            if spot.position[0] < 64:
                spot.speed[0] = -spot.speed[0]
            if spot.position[0] > SCREEN_WIDTH - 64:
                spot.speed[0] = -spot.speed[0]
            if spot.position[1] < 64:
                spot.speed[1] = -spot.speed[1]
            if spot.position[1] > SCREEN_HEIGHT - 64:
                spot.speed[1] = -spot.speed[1]

        pr.set_shader_value(shdr_spot, spot.position_loc, spot.position, pr.SHADER_UNIFORM_VEC2)

    pr.begin_drawing()
    pr.clear_background(pr.DARKBLUE)

    # Draw stars and bobs
    for x, y in star_position.astype(int).tolist():
        pr.draw_rectangle(x, y, 2, 2, pr.WHITE)  # Single pixel is just too small these days!

    for i in range(16):
        pr.draw_texture(tex_ray,
                        int(SCREEN_WIDTH / 2.0 + math.cos((frame_counter + i * 8) / 51.45) * (SCREEN_WIDTH / 2.2) - 32),
                        int(SCREEN_HEIGHT / 2.0 + math.sin((frame_counter + i * 8) / 17.87) * (SCREEN_HEIGHT / 4.2)),
                        pr.WHITE)

    # Draw spot lights
    pr.begin_shader_mode(shdr_spot)
    # Instead of a blank rectangle you could render here
    # a render texture of the full screen used to do screen
    # scaling (slight adjustment to shader would be required
    # to actually pay attention to the colour!)
    pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, pr.WHITE)
    pr.end_shader_mode()

    pr.draw_fps(10, 10)

    pr.draw_text("Move the mouse!", 10, 30, 20, pr.GREEN)
    pr.draw_text("Pitch Black", int(SCREEN_WIDTH * 0.2), SCREEN_HEIGHT // 2, 20, pr.GREEN)
    pr.draw_text("Dark", int(SCREEN_WIDTH * 0.66), SCREEN_HEIGHT // 2, 20, pr.GREEN)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
