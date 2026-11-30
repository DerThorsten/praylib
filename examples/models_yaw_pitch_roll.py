"""raylib [models] example - yaw pitch roll

Ported from raylib/examples/models/models_yaw_pitch_roll.c
(original by Berni and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import raymath

RESOURCES_OWN = Path(__file__).parent / "resources" / "models_yaw_pitch_roll"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - yaw pitch roll")

camera = pr.Camera3D(
    position=(0.0, 50.0, -120.0),  # Camera position perspective
    target=(0.0, 0.0, 0.0),        # Camera looking at point
    up=(0.0, 1.0, 0.0),            # Camera up vector (rotation towards target)
    fovy=30.0,                     # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

model = pr.load_model(str(RESOURCES_OWN / "models/obj/plane.obj"))                  # Load model
texture = pr.load_texture(str(RESOURCES_OWN / "models/obj/plane_diffuse.png"))      # Load model texture

pr.set_texture_wrap(texture, pr.TEXTURE_WRAP_REPEAT)  # Force Repeat to avoid issue on Web version

model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture  # Set map diffuse texture

pitch = 0.0
roll = 0.0
yaw = 0.0

pr.set_target_fps(60)


def frame(dt):
    global pitch, roll, yaw

    # Update
    # Plane pitch (x-axis) controls
    if pr.is_key_down(pr.KEY_DOWN):
        pitch += 0.6
    elif pr.is_key_down(pr.KEY_UP):
        pitch -= 0.6
    else:
        if pitch > 0.3:
            pitch -= 0.3
        elif pitch < -0.3:
            pitch += 0.3

    # Plane yaw (y-axis) controls
    if pr.is_key_down(pr.KEY_S):
        yaw -= 1.0
    elif pr.is_key_down(pr.KEY_A):
        yaw += 1.0
    else:
        if yaw > 0.0:
            yaw -= 0.5
        elif yaw < 0.0:
            yaw += 0.5

    # Plane roll (z-axis) controls
    if pr.is_key_down(pr.KEY_LEFT):
        roll -= 1.0
    elif pr.is_key_down(pr.KEY_RIGHT):
        roll += 1.0
    else:
        if roll > 0.0:
            roll -= 0.5
        elif roll < 0.0:
            roll += 0.5

    # Tranformation matrix for rotations
    model.transform = raymath.matrix_rotate_xyz((pr.DEG2RAD * pitch, pr.DEG2RAD * yaw, pr.DEG2RAD * roll))

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw 3D model (recomended to draw 3D always before 2D)
    pr.begin_mode_3d(camera)
    pr.draw_model(model, (0.0, -8.0, 0.0), 1.0, pr.WHITE)  # Draw 3d model with texture
    pr.draw_grid(10, 10.0)
    pr.end_mode_3d()

    # Draw controls info
    pr.draw_rectangle(30, 370, 260, 70, pr.fade(pr.GREEN, 0.5))
    pr.draw_rectangle_lines(30, 370, 260, 70, pr.fade(pr.DARKGREEN, 0.5))
    pr.draw_text("Pitch controlled with: KEY_UP / KEY_DOWN", 40, 380, 10, pr.DARKGRAY)
    pr.draw_text("Roll controlled with: KEY_LEFT / KEY_RIGHT", 40, 400, 10, pr.DARKGRAY)
    pr.draw_text("Yaw controlled with: KEY_A / KEY_S", 40, 420, 10, pr.DARKGRAY)

    pr.draw_text("(c) WWI Plane Model created by GiaHanLam", SCREEN_WIDTH - 240, SCREEN_HEIGHT - 20, 10, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
