"""raylib [models] example - directional billboard

Ported from raylib/examples/models/models_directional_billboard.c (original by Robin, zlib license).
Killbot art by patvanmackelberg https://opengameart.org/content/killbot-8-directional under CC0
"""
import math
from pathlib import Path

import praylib as pr
from praylib import raymath as rm

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - directional billboard")

# Set up the camera
camera = pr.Camera3D(
    position=(2.0, 1.0, 2.0),     # Starting position
    target=(0.0, 0.5, 0.0),       # Target position
    up=(0.0, 1.0, 0.0),           # Up vector
    fovy=45.0,                    # FOV
    projection=pr.CAMERA_PERSPECTIVE,  # Projection type (Standard 3D perspective)
)

# Load billboard texture
skillbot = pr.load_texture(str(RESOURCES / "skillbot.png"))

anim_timer = 0.0  # Timer to update animation
anim = 0          # Animation frame

pr.set_target_fps(60)


def frame(dt):
    global anim_timer, anim

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Update timer with delta time
    anim_timer += pr.get_frame_time()

    # Update frame index after a certain amount of time (half a second)
    if anim_timer > 0.5:
        anim_timer = 0.0
        anim += 1

    # Reset frame index to zero on overflow
    if anim >= 4:
        anim = 0

    # Find the current direction frame based on the camera position to the billboard object
    angle = rm.vector2_angle((2.0, 0.0), (camera.position.x, camera.position.z))
    direction = math.floor((angle / math.pi) * 4.0 + 0.25)

    # Correct frame index if angle is negative
    if direction < 0:
        direction = 8 - abs(direction)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_grid(10, 1.0)

    # Draw billboard pointing straight up to the sky, rotated relative to the camera and offset from the bottom
    pr.draw_billboard_pro(camera, skillbot, (anim * 24.0, direction * 24.0, 24.0, 24.0), (0.0, 0.0, 0.0),
                          (0.0, 1.0, 0.0), (1.0, 1.0), (0.5, 0.0), 0, pr.WHITE)
    pr.end_mode_3d()

    # Render various variables for reference
    pr.draw_text(f"animation: {anim}", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text(f"direction frame: {direction}", 10, 40, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
