"""raylib [models] example - loading gltf

LIMITATIONS:
  - Only supports 1 armature per file, and skips loading it if there are multiple armatures
  - Only supports linear interpolation (default method in Blender when checked
    "Always Sample Animations" when exporting a GLTF file)
  - Only supports translation/rotation/scale animation channel.path,
    weights not considered (i.e. morph targets)

Ported from raylib/examples/models/models_loading_gltf.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - loading gltf")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(6.0, 6.0, 6.0), target=(0.0, 2.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load model
model = pr.load_model(str(RESOURCES / "models/gltf/robot.glb"))
position = pr.Vector3(0.0, 0.0, 0.0)  # Set model world position

# Load model animations
anims = pr.load_model_animations(str(RESOURCES / "models/gltf/robot.glb"))

# Animation playing variables
anim_index = 0          # Current animation playing
anim_current_frame = 0  # Current animation frame

pr.set_target_fps(60)


def frame(dt):
    global anim_index, anim_current_frame

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Select current animation
    if pr.is_key_pressed(pr.KEY_RIGHT):
        anim_index = (anim_index + 1) % len(anims)
    elif pr.is_key_pressed(pr.KEY_LEFT):
        anim_index = (anim_index - 1) % len(anims)

    # Update model animation
    anim_current_frame = (anim_current_frame + 1) % anims[anim_index].keyframe_count
    pr.update_model_animation(model, anims[anim_index], float(anim_current_frame))

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model, position, 1.0, pr.WHITE)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_text(f"Current animation: {anims[anim_index].name}", 10, 40, 20, pr.MAROON)
    pr.draw_text("Use the LEFT/RIGHT keys to switch animation", 10, 10, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
