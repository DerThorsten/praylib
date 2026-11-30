"""raylib [models] example - bone socket

Ported from raylib/examples/models/models_bone_socket.c (original by iP, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import raymath as rm

RESOURCES = Path(__file__).parent / "resources" / "models"
BONE_SOCKET_HAT, BONE_SOCKET_HAND_R, BONE_SOCKET_HAND_L = 0, 1, 2
SOCKET_BONE_NAMES = ["socket_hat", "socket_hand_R", "socket_hand_L"]

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - bone socket")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(5.0, 5.0, 5.0),     # Camera position
    target=(0.0, 2.0, 0.0),       # Camera looking at point
    up=(0.0, 1.0, 0.0),           # Camera up vector (rotation towards target)
    fovy=45.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load gltf model
character_model = pr.load_model(str(RESOURCES / "models/gltf/greenman.glb"))  # Load character model
equip_model = [
    pr.load_model(str(RESOURCES / "models/gltf/greenman_hat.glb")),     # Index for the hat model is the same as BONE_SOCKET_HAT
    pr.load_model(str(RESOURCES / "models/gltf/greenman_sword.glb")),   # Index for the sword model is the same as BONE_SOCKET_HAND_R
    pr.load_model(str(RESOURCES / "models/gltf/greenman_shield.glb")),  # Index for the shield model is the same as BONE_SOCKET_HAND_L
]

show_equip = [True, True, True]  # Toggle on/off equip

# Load gltf model animations
anim_index = 0
anim_current_frame = 0
model_animations = pr.load_model_animations(str(RESOURCES / "models/gltf/greenman.glb"))

# Indices of bones for sockets: search bones for sockets
bone_names = [bone.name for bone in character_model.skeleton.bones]
bone_socket_index = [bone_names.index(name) if name in bone_names else -1 for name in SOCKET_BONE_NAMES]

position = (0.0, 0.0, 0.0)  # Set model position
angle = 0                   # Set angle for rotate character

pr.disable_cursor()  # Limit cursor to relative movement inside the window

pr.set_target_fps(60)


def frame(dt):
    global angle, anim_index, anim_current_frame

    # Update
    pr.update_camera(camera, pr.CAMERA_THIRD_PERSON)

    # Rotate character
    if pr.is_key_down(pr.KEY_F):
        angle = (angle + 1) % 360
    elif pr.is_key_down(pr.KEY_H):
        angle = (360 + angle - 1) % 360

    # Select current animation
    if pr.is_key_pressed(pr.KEY_T):
        anim_index = (anim_index + 1) % len(model_animations)
    elif pr.is_key_pressed(pr.KEY_G):
        anim_index = (anim_index - 1) % len(model_animations)

    # Toggle shown of equip
    for i, key in enumerate([pr.KEY_ONE, pr.KEY_TWO, pr.KEY_THREE]):
        if pr.is_key_pressed(key):
            show_equip[i] = not show_equip[i]

    # Update model animation
    anim = model_animations[anim_index]
    anim_current_frame = (anim_current_frame + 1) % anim.keyframe_count
    pr.update_model_animation(character_model, anim, float(anim_current_frame))

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    # Draw character
    character_rotate = rm.quaternion_from_axis_angle((0.0, 1.0, 0.0), angle * pr.DEG2RAD)
    character_model.transform = rm.matrix_multiply(rm.quaternion_to_matrix(character_rotate),
                                                   rm.matrix_translate(*position))
    pr.update_model_animation(character_model, anim, float(anim_current_frame))
    pr.draw_mesh(character_model.meshes[0], character_model.materials[1], character_model.transform)

    # Draw equipments (hat, sword, shield)
    pose = anim.keyframe_poses[anim_current_frame]
    bind_pose = character_model.skeleton.bind_pose
    for i, model in enumerate(equip_model):
        if not show_equip[i]:
            continue

        transform = pose[bone_socket_index[i]]
        in_rotation = bind_pose[bone_socket_index[i]].rotation
        out_rotation = transform.rotation

        # Calculate socket rotation (angle between bone in initial pose and same bone in current animation frame)
        rotate = rm.quaternion_multiply(out_rotation, rm.quaternion_invert(in_rotation))
        matrix_transform = rm.quaternion_to_matrix(rotate)
        # Translate socket to its position in the current animation
        matrix_transform = rm.matrix_multiply(matrix_transform, rm.matrix_translate(*transform.translation))
        # Transform the socket using the transform of the character (angle and translate)
        matrix_transform = rm.matrix_multiply(matrix_transform, character_model.transform)

        # Draw mesh at socket position with socket angle rotation
        pr.draw_mesh(model.meshes[0], model.materials[1], matrix_transform)

    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_text("Use the T/G to switch animation", 10, 10, 20, pr.GRAY)
    pr.draw_text("Use the F/H to rotate character left/right", 10, 35, 20, pr.GRAY)
    pr.draw_text("Use the 1,2,3 to toggle shown of hat, sword and shield", 10, 60, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
