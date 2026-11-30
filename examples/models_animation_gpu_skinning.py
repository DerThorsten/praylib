"""raylib [models] example - animation gpu skinning

Ported from raylib/examples/models/models_animation_gpu_skinning.c
(original by Daniel Holden, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "models"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - animation gpu skinning")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(5.0, 5.0, 5.0),     # Camera position
    target=(0.0, 1.0, 0.0),       # Camera looking at point
    up=(0.0, 1.0, 0.0),           # Camera up vector (rotation towards target)
    fovy=45.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load gltf model
model = pr.load_model(str(RESOURCES / "models/gltf/greenman.glb"))  # Load character model
position = (0.0, 0.0, 0.0)  # Set model position

# Load skinning shader
# NOTE: It must be a valid shader, following raylib attribs/uniform conventions for GPU skinning
skinning_shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/skinning.vs"),
                                 str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/skinning.fs"))

# Skinning shader could be required to be assigned to all materials shaders, just to make
# sure required uniforms are being updated for the mesh using that material (and shader)
model.materials[1].shader = skinning_shader  # Just assigning to materials[1] for this model

# Load gltf model animations
anims = pr.load_model_animations(str(RESOURCES / "models/gltf/greenman.glb"))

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
    anim = anims[anim_index]
    anim_current_frame = (anim_current_frame + 1) % anim.keyframe_count
    pr.update_model_animation(model, anim, float(anim_current_frame))

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model, position, 1.0, pr.WHITE)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_text(f"Current animation: {anim.name}", 10, 40, 20, pr.MAROON)
    pr.draw_text("Use the LEFT/RIGHT keys to switch animation", 10, 10, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
