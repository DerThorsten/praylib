"""raylib [models] example - tesseract view

Ported from raylib/examples/models/models_tesseract_view.c
(original by Timothy van der Valk and Ramon Santamaria, zlib license).
"""
import itertools
import math

import praylib as pr
from praylib import raymath as rm

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - tesseract view")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(4.0, 4.0, 4.0),     # Camera position
    target=(0.0, 0.0, 0.0),       # Camera looking at point
    up=(0.0, 0.0, 1.0),           # Camera up vector (rotation towards target)
    fovy=50.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Find the coordinates by setting XYZW to +-1
tesseract = list(itertools.product((1, -1), repeat=4))

# Two points are connected if they differ by 1 coordinate (lower index first, no duplicates)
edges = [
    (i, j)
    for i, j in itertools.combinations(range(16), 2)
    if sum(a == b for a, b in zip(tesseract[i], tesseract[j])) == 3
]

pr.set_target_fps(60)


def frame(dt):
    # Update
    rotation = pr.DEG2RAD * 45.0 * pr.get_time()

    transformed = []
    w_values = []
    for x, y, z, w in tesseract:
        # Rotate the XW part of the vector
        x, w = rm.vector2_rotate((x, w), rotation)

        # Projection from XYZW to XYZ from perspective point (0, 0, 0, 3)
        # NOTE: Trace a ray from (0, 0, 0, 3) > p and continue until W = 0
        c = 3.0 / (3.0 - w)

        # Split XYZ coordinate and W values later for drawing
        transformed.append((c * x, c * y, c * z))
        w_values.append(w)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    # Draw spheres to indicate the W value
    for p, w in zip(transformed, w_values):
        pr.draw_sphere(p, math.fabs(w * 0.1), pr.RED)

    for i, j in edges:
        pr.draw_line_3d(transformed[i], transformed[j], pr.MAROON)
    pr.end_mode_3d()

    pr.end_drawing()


pr.set_main_loop_callback(frame)
