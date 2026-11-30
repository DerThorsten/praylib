"""raylib [models] example - animation timing

Ported from raylib/examples/models/models_animation_timing.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import gui

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - animation timing")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(6.0, 6.0, 6.0),     # Camera position
    target=(0.0, 2.0, 0.0),       # Camera looking at point
    up=(0.0, 1.0, 0.0),           # Camera up vector (rotation towards target)
    fovy=45.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load model
model = pr.load_model(str(RESOURCES / "models/gltf/robot.glb"))
position = (0.0, 0.0, 0.0)  # Set model world position

# Load model animations
anims = pr.load_model_animations(str(RESOURCES / "models/gltf/robot.glb"))

# Animation playing variables
anim_index = 10            # Current animation playing
anim_current_frame = 0.0   # Current animation frame (supporting interpolated frames)
anim_frame_speed = 0.5     # Animation play speed
anim_pause = False         # Pause animation

# UI required variables
anim_names = ";".join(anim.name for anim in anims)

dropdown_edit_mode = False
anim_frame_progress = 0.0

pr.set_target_fps(60)


def frame(dt):
    global anim_index, anim_current_frame, anim_frame_speed, anim_pause
    global dropdown_edit_mode, anim_frame_progress

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    if pr.is_key_pressed(pr.KEY_P):
        anim_pause = not anim_pause

    if not anim_pause and anim_index < len(anims):
        # Update model animation
        anim_current_frame += anim_frame_speed
        if anim_current_frame >= anims[anim_index].keyframe_count:
            anim_current_frame = 0.0
        pr.update_model_animation(model, anims[anim_index], anim_current_frame)

    # NOTE: Animation and playing speed selected through UI

    # Update progressbar value with current frame
    anim_frame_progress = anim_current_frame

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model, position, 1.0, pr.WHITE)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    # Draw UI, select anim and playing speed
    gui.set_style(gui.DROPDOWNBOX, gui.DROPDOWN_ITEMS_SPACING, 1)
    result, anim_index = gui.dropdown_box((10, 10, 140, 24), anim_names, anim_index, dropdown_edit_mode)
    if result:
        dropdown_edit_mode = not dropdown_edit_mode

    _, anim_frame_speed = gui.slider((260, 10, 500, 24), "FRAME SPEED: ", f"x{anim_frame_speed:.1f}",
                                     anim_frame_speed, 0.1, 2.0)

    # Draw playing timeline with keyframes
    keyframe_count = anims[anim_index].keyframe_count
    width, height = pr.get_screen_width(), pr.get_screen_height()
    gui.label((10, height - 64.0, width - 20.0, 24),
              f"CURRENT FRAME: {anim_frame_progress:.2f} / {keyframe_count}")
    gui.progress_bar((10, height - 40.0, width - 20.0, 24), None, None, anim_frame_progress, 0.0, float(keyframe_count))
    for i in range(keyframe_count):
        pr.draw_rectangle(10 + int((width - 20) / keyframe_count * i), height - 40, 1, 24, pr.BLUE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
