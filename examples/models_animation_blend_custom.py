"""raylib [models] example - animation blend custom

Ported from raylib/examples/models/models_animation_blend_custom.c
(original by dmitrii-brand, zlib license).

Per-bone animation blending, allowing smooth transitions between two animations by
interpolating bone transforms. This is useful for:
 - Blending movement animations (walk/run) with action animations (jump/attack)
 - Creating smooth animation transitions
 - Layering animations (e.g., upper body attack while lower body walks)
"""
from pathlib import Path

import numpy as np

import praylib as pr
from praylib import raymath as rm

RESOURCES = Path(__file__).parent / "resources" / "models"
GLSL_VERSION = "300es" if pr.is_web() else "330"

UPPER_BODY_BONES = {
    "spine", "spine1", "spine2", "chest", "upperChest", "neck", "head",
    "shoulder", "shoulder_L", "shoulder_R", "upperArm", "upperArm_L", "upperArm_R",
    "lowerArm", "lowerArm_L", "lowerArm_R", "hand", "hand_L", "hand_R",
    "clavicle", "clavicle_L", "clavicle_R",
}
UPPER_BODY_KEYWORDS = ["spine", "chest", "neck", "head", "shoulder", "arm", "hand", "clavicle"]


def is_upper_body_bone(bone_name):
    """Check if a bone is part of upper body (for selective blending)"""
    # Common upper body bone names (adjust based on your model), or upper body keywords in the name
    return bone_name in UPPER_BODY_BONES or any(keyword in bone_name for keyword in UPPER_BODY_KEYWORDS)


def transform_matrix(transform):
    """Scale, then rotation, then translation of a Transform as a Matrix"""
    return rm.matrix_multiply(rm.matrix_multiply(rm.matrix_scale(*transform.scale),
                                                 rm.quaternion_to_matrix(transform.rotation)),
                              rm.matrix_translate(*transform.translation))


def update_model_animation_bone_custom(model, anim0, frame0, anim1, frame1, blend, upper_body_blend):
    """Blend two animations per-bone with selective upper/lower body blending"""
    # Validate inputs
    bind_pose = model.skeleton.bind_pose
    if anim0.bone_count == 0 or anim1.bone_count == 0 or model.skeleton.bone_count == 0 or bind_pose is None:
        return

    # Clamp blend factor to [0, 1]
    blend = min(1.0, max(0.0, blend))

    # Ensure frame indices are valid
    frame0 = min(max(frame0, 0), anim0.keyframe_count - 1)
    frame1 = min(max(frame1, 0), anim1.keyframe_count - 1)

    # Get bone count (use minimum of all to be safe)
    bone_count = min(model.skeleton.bone_count, anim0.bone_count, anim1.bone_count)

    pose0 = anim0.keyframe_poses[frame0]
    pose1 = anim1.keyframe_poses[frame1]
    bones = model.skeleton.bones
    bone_matrices = model.bone_matrices

    # Blend each bone
    for bone_index in range(bone_count):
        # Determine blend factor for this bone
        bone_blend_factor = blend

        # If upper body blending is enabled, use different blend factors for upper vs lower body
        # Upper body: use anim1 (attack), Lower body: use anim0 (walk)
        # blend = 0.0 means full anim0 (walk), 1.0 means full anim1 (attack)
        if upper_body_blend and not is_upper_body_bone(bones[bone_index].name):
            bone_blend_factor = 1.0 - blend  # Lower body: blend towards anim0 (walk) - invert the blend

        # Get transforms from both animations
        anim_transform0 = pose0[bone_index]
        anim_transform1 = pose1[bone_index]

        # Blend the transforms
        blended = pr.Transform(
            translation=rm.vector3_lerp(anim_transform0.translation, anim_transform1.translation, bone_blend_factor),
            rotation=rm.quaternion_slerp(anim_transform0.rotation, anim_transform1.rotation, bone_blend_factor),
            scale=rm.vector3_lerp(anim_transform0.scale, anim_transform1.scale, bone_blend_factor),
        )

        # Bind pose and blended transform as matrices
        bind_matrix = transform_matrix(bind_pose[bone_index])
        blended_matrix = transform_matrix(blended)

        # Calculate final bone matrix (similar to UpdateModelAnimationBones)
        bone_matrices[bone_index] = list(rm.matrix_multiply(rm.matrix_invert(bind_matrix), blended_matrix))

    # CPU skinning, updates CPU buffers and uploads them to GPU (if available)
    # NOTE: Fallback in case GPU skinning is not supported or enabled (numpy: all vertices at once)
    matrices = bone_matrices.reshape(-1, 4, 4)                        # (rows, columns)
    normal_matrices = np.linalg.inv(matrices).transpose(0, 2, 1)      # MatrixTranspose(MatrixInvert(m))
    for mesh in model.meshes:
        # Skip if missing bone data or missing anim buffers initialization
        if mesh.bone_weights is None or mesh.bone_indices is None or mesh.anim_vertices is None or mesh.anim_normals is None:
            continue

        weights = mesh.bone_weights[:, :, None]                         # (n, 4, 1)
        m = matrices[mesh.bone_indices]                                 # (n, 4, 4, 4)
        vertices = np.einsum("nbij,nj->nbi", m[:, :, :3, :3], mesh.vertices) + m[:, :, :3, 3]
        mesh.anim_vertices[:] = (weights * vertices).sum(axis=1)

        # Update GPU vertex buffers with updated data (position + normals)
        pr.update_mesh_buffer(mesh, 0, mesh.anim_vertices)
        if mesh.normals is not None:
            n = normal_matrices[mesh.bone_indices]
            normals = np.einsum("nbij,nj->nbi", n[:, :, :3, :3], mesh.normals) + n[:, :, :3, 3]
            mesh.anim_normals[:] = (weights * normals).sum(axis=1)
            pr.update_mesh_buffer(mesh, 2, mesh.anim_normals)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - animation blend custom")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(4.0, 4.0, 4.0),     # Camera position
    target=(0.0, 1.0, 0.0),       # Camera looking at point
    up=(0.0, 1.0, 0.0),           # Camera up vector (rotation towards target)
    fovy=45.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load gltf model
model = pr.load_model(str(RESOURCES / "models/gltf/greenman.glb"))
position = (0.0, 0.0, 0.0)  # Set model position

# Load skinning shader
skinning_shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/skinning.vs"),
                                 str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/skinning.fs"))
model.materials[1].shader = skinning_shader

# Load gltf model animations
anims = pr.load_model_animations(str(RESOURCES / "models/gltf/greenman.glb"))

# Use specific animation indices: 2-walk/move, 3-attack
anim_index0 = 2  # Walk/Move animation (index 2)
anim_index1 = 3  # Attack animation (index 3)
anim_current_frame0 = 0
anim_current_frame1 = 0

# Validate indices
if anim_index0 >= len(anims):
    anim_index0 = 0
if anim_index1 >= len(anims):
    anim_index1 = 1 if len(anims) > 1 else 0

upper_body_blend = True  # Toggle: True = upper/lower body blending, False = uniform blending (50/50)

pr.set_target_fps(60)


def frame(dt):
    global upper_body_blend, anim_current_frame0, anim_current_frame1

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Toggle upper/lower body blending mode (SPACE key)
    if pr.is_key_pressed(pr.KEY_SPACE):
        upper_body_blend = not upper_body_blend

    # Update animation frames
    anim0 = anims[anim_index0]
    anim1 = anims[anim_index1]

    anim_current_frame0 = (anim_current_frame0 + 1) % anim0.keyframe_count
    anim_current_frame1 = (anim_current_frame1 + 1) % anim1.keyframe_count

    # Blend the two animations
    # When upper_body_blend is ON: upper body = attack (1.0), lower body = walk (0.0)
    # When upper_body_blend is OFF: uniform blend at 0.5 (50% walk, 50% attack)
    blend_factor = 1.0 if upper_body_blend else 0.5
    update_model_animation_bone_custom(model, anim0, anim_current_frame0, anim1, anim_current_frame1,
                                       blend_factor, upper_body_blend)

    # raylib provided animation blending function
    # pr.update_model_animation_ex(model, anim0, float(anim_current_frame0),
    #                              anim1, float(anim_current_frame1), blend_factor)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model, position, 1.0, pr.WHITE)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    # Draw UI
    pr.draw_text(f"ANIM 0: {anim0.name}", 10, 10, 20, pr.GRAY)
    pr.draw_text(f"ANIM 1: {anim1.name}", 10, 40, 20, pr.GRAY)
    mode = "Upper/Lower Body Blending" if upper_body_blend else "Uniform Blending"
    pr.draw_text(f"[SPACE] Toggle blending mode: {mode}", 10, pr.get_screen_height() - 30, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
