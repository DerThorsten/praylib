"""raylib [models] example - loading iqm

NOTE: To export an IQM model from blender, make sure it is not posed, the vertices need
to be in the same position as they would be in edit mode and the scale of the models is
set to 0; scaling can be set from the export menu

Ported from raylib/examples/models/models_loading_iqm.c
(original by Culacant and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - loading iqm")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(10.0, 10.0, 10.0), target=(0.0, 4.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

model = pr.load_model(str(RESOURCES / "models/iqm/guy.iqm"))              # Load the animated model mesh and basic data
texture = pr.load_texture(str(RESOURCES / "models/iqm/guytex.png"))       # Load model texture and set material
pr.set_material_texture(model.materials[0], pr.MATERIAL_MAP_DIFFUSE, texture)  # Set model material map texture
position = pr.Vector3(0.0, 0.0, 0.0)  # Set model position

# Load animation data
anims = pr.load_model_animations(str(RESOURCES / "models/iqm/guyanim.iqm"))

# Animation playing variables
anim_index = 0            # Current animation playing
anim_current_frame = 0.0  # Current animation frame (supporting interpolated frames)
anim_speed = 1.0          # How fast the animation plays

pr.set_target_fps(60)


def frame(dt):
    global anim_index, anim_current_frame, anim_speed

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    if pr.is_key_pressed(pr.KEY_RIGHT):
        anim_index = (anim_index + 1) % len(anims)
        anim_current_frame = 0.0
    if pr.is_key_pressed(pr.KEY_LEFT):
        anim_index = (anim_index - 1) % len(anims)
        anim_current_frame = 0.0

    if pr.is_key_pressed(pr.KEY_UP):
        anim_speed = min(5.0, anim_speed + 0.1)
    if pr.is_key_pressed(pr.KEY_DOWN):
        anim_speed = max(0.0, anim_speed - 0.1)

    anim_current_frame += anim_speed
    pr.update_model_animation(model, anims[anim_index], anim_current_frame)
    if anim_current_frame >= anims[anim_index].keyframe_count:
        anim_current_frame = 0.0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model_ex(model, position, (1.0, 0.0, 0.0), -90.0, (1.0, 1.0, 1.0), pr.WHITE)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_text(f"Current animation: {anims[anim_index].name}", 10, 10, 20, pr.MAROON)
    pr.draw_text(f"Animation speed: {anim_speed:.2f}", 10, 40, 20, pr.MAROON)
    pr.draw_text("Use left and right arrow keys to change current animation", 10, SCREEN_HEIGHT - 34, 10, pr.BLACK)
    pr.draw_text("Use up and down arrow keys to change animation speed", 10, SCREEN_HEIGHT - 20, 10, pr.BLACK)
    pr.draw_text("(c) Guy IQM 3D model by @culacant", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
