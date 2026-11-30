"""raylib [models] example - waving cubes

Ported from raylib/examples/models/models_waving_cubes.c
(original by Codecat and Ramon Santamaria, zlib license).
"""
import math

import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - waving cubes")

# Initialize the camera
camera = pr.Camera3D(
    position=(30.0, 20.0, 30.0),
    target=(0.0, 0.0, 0.0),
    up=(0.0, 1.0, 0.0),
    fovy=70.0,
    projection=pr.CAMERA_PERSPECTIVE,
)

# Specify the amount of blocks in each direction
NUM_BLOCKS = 15

# Pick a color with a hue depending on cube position for the rainbow color effect
# (pre-computed: ColorFromHSV is costly to be done per cube and frame)
colors = [pr.color_from_hsv(float((s * 18) % 360), 0.75, 0.9) for s in range(3 * NUM_BLOCKS)]

pr.set_target_fps(60)


def frame(dt):
    # Update
    time = pr.get_time()

    # Calculate time scale for cube position and size
    scale = (2.0 + math.sin(time)) * 0.7

    # Move camera around the scene
    camera_time = time * 0.3
    camera.position = (math.cos(camera_time) * 40.0, camera.position.y, math.sin(camera_time) * 40.0)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_grid(10, 5.0)

    half = NUM_BLOCKS / 2
    for x in range(NUM_BLOCKS):
        for y in range(NUM_BLOCKS):
            for z in range(NUM_BLOCKS):
                # Scale of the blocks depends on x/y/z positions
                block_scale = (x + y + z) / 30.0

                # Scatter makes the waving effect by adding block_scale over time
                scatter = math.sin(block_scale * 20.0 + time * 4.0)

                # Calculate the cube position
                cube_pos = (
                    (x - half) * (scale * 3.0) + scatter,
                    (y - half) * (scale * 2.0) + scatter,
                    (z - half) * (scale * 3.0) + scatter,
                )

                # Calculate cube size
                cube_size = (2.4 - scale) * block_scale

                # And finally, draw the cube!
                pr.draw_cube(cube_pos, cube_size, cube_size, cube_size, colors[x + y + z])

    pr.end_mode_3d()

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
