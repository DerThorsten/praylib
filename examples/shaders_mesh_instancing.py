"""raylib [shaders] example - mesh instancing

Ported from raylib/examples/shaders/shaders_mesh_instancing.c (original by seanpringle, Max and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import numpy as np

import praylib as pr
from praylib import raymath as rm

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
MAX_INSTANCES = 10000

LIGHT_DIRECTIONAL = 0  # rlights.h light type


def create_light(index, type, position, target, color, shader):
    """rlights.h CreateLight(): set the shader uniforms of light `index` (enabled)"""
    def loc(field):
        return pr.get_shader_location(shader, f"lights[{index}].{field}")

    pr.set_shader_value(shader, loc("enabled"), 1, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, loc("type"), type, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, loc("position"), position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, loc("target"), target, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, loc("color"), [c / 255 for c in color], pr.SHADER_UNIFORM_VEC4)


def random_transforms(count):
    """`count` random rotations (axis, angle) followed by translations, as raylib Matrix
    rows (count, 16): MatrixMultiply(rotation, translation) for each, in numpy"""
    rng = np.random.default_rng()
    translation = rng.integers(-50, 51, (count, 3)).astype(np.float32)
    axis = rng.integers(0, 361, (count, 3)).astype(np.float32)
    axis /= np.maximum(np.linalg.norm(axis, axis=1, keepdims=True), 1e-6)
    angle = rng.integers(0, 181, count) * pr.DEG2RAD

    # Rotation around an axis (Rodrigues' formula, as MatrixRotate())
    x, y, z = axis.T
    c, s = np.cos(angle), np.sin(angle)
    t = 1.0 - c
    m = np.zeros((count, 4, 4), dtype=np.float32)  # m[i, row, col]
    m[:, 0, 0], m[:, 0, 1], m[:, 0, 2] = x * x * t + c, x * y * t - z * s, x * z * t + y * s
    m[:, 1, 0], m[:, 1, 1], m[:, 1, 2] = y * x * t + z * s, y * y * t + c, y * z * t - x * s
    m[:, 2, 0], m[:, 2, 1], m[:, 2, 2] = z * x * t - y * s, z * y * t + x * s, z * z * t + c
    m[:, :3, 3] = translation  # then the translation
    m[:, 3, 3] = 1.0
    return m.reshape(count, 16)  # Matrix memory layout: m0, m4, m8, m12 (the first row), ...


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - mesh instancing")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(-125.0, 125.0, -125.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Define mesh to be instanced
cube = pr.gen_mesh_cube(1.0, 1.0, 1.0)

# Define transforms to be uploaded to GPU for instances: translate and rotate cubes randomly
transforms = random_transforms(MAX_INSTANCES)

# Load lighting shader
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lighting_instancing.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lighting.fs"))
# Get shader locations
shader.locs[pr.SHADER_LOC_MATRIX_MVP] = pr.get_shader_location(shader, "mvp")
shader.locs[pr.SHADER_LOC_VECTOR_VIEW] = pr.get_shader_location(shader, "viewPos")

# Set shader value: ambient light level
ambient_loc = pr.get_shader_location(shader, "ambient")
pr.set_shader_value(shader, ambient_loc, (0.2, 0.2, 0.2, 1.0), pr.SHADER_UNIFORM_VEC4)

# Create one light
create_light(0, LIGHT_DIRECTIONAL, (50.0, 50.0, 0.0), (0, 0, 0), pr.WHITE, shader)

# NOTE: We are assigning the intancing shader to material.shader
# to be used on mesh drawing with draw_mesh_instanced()
mat_instances = pr.load_material_default()
mat_instances.shader = shader
mat_instances.maps[pr.MATERIAL_MAP_DIFFUSE].color = pr.RED

# Load default material (using raylib internal default shader) for non-instanced mesh drawing
mat_default = pr.load_material_default()
mat_default.maps[pr.MATERIAL_MAP_DIFFUSE].color = pr.BLUE

pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Update the light shader with the camera view position
    pr.set_shader_value(shader, shader.locs[pr.SHADER_LOC_VECTOR_VIEW], camera.position, pr.SHADER_UNIFORM_VEC3)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    # Draw cube mesh with default material (BLUE)
    pr.draw_mesh(cube, mat_default, rm.matrix_translate(-10.0, 0.0, 0.0))

    # Draw meshes instanced using material containing instancing shader (RED + lighting),
    # transforms for the instances should be provided, they are dynamically
    # updated in GPU every frame, so we can animate the different mesh instances
    pr.draw_mesh_instanced(cube, mat_instances, transforms)

    # Draw cube mesh with default material (BLUE)
    pr.draw_mesh(cube, mat_default, rm.matrix_translate(10.0, 0.0, 0.0))

    pr.end_mode_3d()

    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
