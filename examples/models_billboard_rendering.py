"""raylib [models] example - billboard rendering

Ported from raylib/examples/models/models_billboard_rendering.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - billboard rendering")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(5.0, 4.0, 5.0),  # Camera position
    target=(0.0, 2.0, 0.0),    # Camera looking at point
    up=(0.0, 1.0, 0.0),        # Camera up vector (rotation towards target)
    fovy=45.0,                 # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

bill = pr.load_texture(str(RESOURCES / "billboard.png"))  # Our billboard texture
bill_position_static = pr.Vector3(0.0, 2.0, 0.0)            # Position of static billboard
bill_position_rotating = pr.Vector3(1.0, 2.0, 1.0)          # Position of rotating billboard

# Entire billboard texture, source is used to take a segment from a larger texture
source = pr.Rectangle(0.0, 0.0, float(bill.width), float(bill.height))

# NOTE: Billboard locked on axis-Y
bill_up = pr.Vector3(0.0, 1.0, 0.0)

# Set the height of the rotating billboard to 1.0 with the aspect ratio fixed
size = pr.Vector2(source.width / source.height, 1.0)

# Rotate around origin: here we choose to rotate around the image center
origin = size * 0.5

rotation = 0.0

pr.set_target_fps(60)


def frame(dt):
    global rotation

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    rotation += 0.4
    # Distance is needed for the correct billboard draw order:
    # larger distance (further away from the camera) should be drawn prior to smaller distance
    distance_static = (camera.position - bill_position_static).length()
    distance_rotating = (camera.position - bill_position_rotating).length()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    pr.draw_grid(10, 1.0)  # Draw a grid

    # Draw order matters!
    if distance_static > distance_rotating:
        pr.draw_billboard(camera, bill, bill_position_static, 2.0, pr.WHITE)
        pr.draw_billboard_pro(camera, bill, source, bill_position_rotating, bill_up, size, origin, rotation, pr.WHITE)
    else:
        pr.draw_billboard_pro(camera, bill, source, bill_position_rotating, bill_up, size, origin, rotation, pr.WHITE)
        pr.draw_billboard(camera, bill, bill_position_static, 2.0, pr.WHITE)

    pr.end_mode_3d()

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
