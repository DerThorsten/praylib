"""raylib [models] example - loading m3d

NOTES:
  - Model3D (M3D) fileformat specs: https://gitlab.com/bztsrc/model3d
  - Bender M3D exported: https://gitlab.com/bztsrc/model3d/-/tree/master/blender

Ported from raylib/examples/models/models_loading_m3d.c (original by bzt, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - loading m3d")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(1.5, 1.5, 1.5), target=(0.0, 0.4, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load model
model = pr.load_model(str(RESOURCES / "models/m3d/cesium_man.m3d"))  # Load the animated model mesh and basic data
position = pr.Vector3(0.0, 0.0, 0.0)  # Set model position

# Load animation data
anims = pr.load_model_animations(str(RESOURCES / "models/m3d/cesium_man.m3d"))
anim_poses = [anim.keyframe_poses for anim in anims]  # [anim][frame][bone] (built once)
bones = model.skeleton.bones


def draw_model_skeleton(bones, pose, scale, color):
    """Draw model skeleton"""
    # Loop to (bone_count - 1) because the last one is a special "no bone" bone,
    # needed to workaround buggy models without a -1, a cube is always drawn at the origin
    for i in range(len(bones) - 1):
        # Display the frame-pose skeleton
        pr.draw_cube(pose[i].translation, scale * 0.05, scale * 0.05, scale * 0.05, color)

        if bones[i].parent >= 0:
            pr.draw_line_3d(pose[i].translation, pose[bones[i].parent].translation, color)


# Animation playing variables
anim_index = 0            # Current animation playing
anim_current_frame = 0.0  # Current animation frame (supporting interpolated frames)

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
    anim_current_frame += 1.0
    if anim_current_frame >= anims[anim_index].keyframe_count:
        anim_current_frame = 0.0
    pr.update_model_animation(model, anims[anim_index], anim_current_frame)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    if not pr.is_key_down(pr.KEY_SPACE):
        pr.draw_model(model, position, 1.0, pr.WHITE)  # Draw 3d model with texture
    else:
        # Draw the animated skeleton
        draw_model_skeleton(bones, anim_poses[anim_index][int(anim_current_frame)], 1.0, pr.RED)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_text(f"Current animation: {anims[anim_index].name}", 10, 10, 20, pr.LIGHTGRAY)
    pr.draw_text("Press SPACE to draw skeleton", 10, 40, 20, pr.MAROON)
    pr.draw_text("(c) CesiumMan model by KhronosGroup", pr.get_screen_width() - 210, pr.get_screen_height() - 20, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
