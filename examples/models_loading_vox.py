"""raylib [models] example - loading vox

Ported from raylib/examples/models/models_loading_vox.c
(original by Johann Nadalutti and Ramon Santamaria, zlib license).
"""
from dataclasses import dataclass
from pathlib import Path

import praylib as pr
from praylib import raymath

RESOURCES = Path(__file__).parent / "resources" / "models"
RESOURCES_OWN = Path(__file__).parent / "resources" / "models_loading_vox"
GLSL_VERSION = "300es" if pr.is_web() else "330"

VOX_FILE_NAMES = [
    RESOURCES / "models/vox/chr_knight.vox",
    RESOURCES / "models/vox/chr_sword.vox",
    RESOURCES / "models/vox/monu9.vox",
    RESOURCES_OWN / "models/vox/fez.vox",
]


# rlights.h (the needed parts)
MAX_LIGHTS = 4
LIGHT_DIRECTIONAL, LIGHT_POINT = 0, 1


@dataclass
class Light:
    type: int
    position: pr.Vector3
    target: pr.Vector3
    color: pr.Color
    enabled: bool = True
    locs: tuple = ()  # enabled, type, position, target, color shader locations


def create_light(index, type, position, target, color, shader):
    """Create a light and get shader locations"""
    light = Light(type, pr.Vector3(*position), pr.Vector3(*target), color)
    # NOTE: Lighting shader naming must be the provided ones
    light.locs = tuple(pr.get_shader_location(shader, f"lights[{index}].{name}")
                       for name in ("enabled", "type", "position", "target", "color"))
    update_light_values(shader, light)
    return light


def update_light_values(shader, light):
    """Send light properties to shader"""
    enabled_loc, type_loc, position_loc, target_loc, color_loc = light.locs
    pr.set_shader_value(shader, enabled_loc, int(light.enabled), pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, type_loc, light.type, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, position_loc, light.position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, target_loc, light.target, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, color_loc, [c / 255 for c in light.color], pr.SHADER_UNIFORM_VEC4)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - loading vox")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(10.0, 10.0, 10.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load MagicaVoxel files
models = []
for file_name in VOX_FILE_NAMES:
    # Load VOX file and measure time
    t0 = pr.get_time() * 1000.0
    model = pr.load_model(str(file_name))
    t1 = pr.get_time() * 1000.0

    pr.trace_log(pr.LOG_INFO, f"[{file_name}] Model file loaded in {t1 - t0:.3f} ms")

    # Compute model translation matrix to center model on draw position (0, 0, 0)
    bb = pr.get_model_bounding_box(model)
    center_x = bb.min.x + (bb.max.x - bb.min.x) / 2
    center_z = bb.min.z + (bb.max.z - bb.min.z) / 2

    model.transform = raymath.matrix_translate(-center_x, 0, -center_z)
    models.append(model)

current_model = 0
modelpos = pr.Vector3(0.0, 0.0, 0.0)
camerarot = pr.Vector3(0.0, 0.0, 0.0)

# Load voxel shader
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/voxel_lighting.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/voxel_lighting.fs"))

# Get some required shader locations
shader.locs[pr.SHADER_LOC_VECTOR_VIEW] = pr.get_shader_location(shader, "viewPos")
# NOTE: "matModel" location name is automatically assigned on shader loading,
# no need to get the location again if using that uniform name

# Ambient light level (some basic lighting)
ambient_loc = pr.get_shader_location(shader, "ambient")
pr.set_shader_value(shader, ambient_loc, (0.1, 0.1, 0.1, 1.0), pr.SHADER_UNIFORM_VEC4)

# Assign out lighting shader to model
for model in models:
    for material in model.materials:
        material.shader = shader

# Create lights
lights = [
    create_light(0, LIGHT_POINT, (-20, 20, -20), (0, 0, 0), pr.GRAY, shader),
    create_light(1, LIGHT_POINT, (20, -20, 20), (0, 0, 0), pr.GRAY, shader),
    create_light(2, LIGHT_POINT, (-20, 20, 20), (0, 0, 0), pr.GRAY, shader),
    create_light(3, LIGHT_POINT, (20, -20, -20), (0, 0, 0), pr.GRAY, shader),
]

pr.set_target_fps(60)


def frame(dt):
    global current_model

    # Update
    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_MIDDLE):
        mouse_delta = pr.get_mouse_delta()
        camerarot.x = mouse_delta.x * 0.05
        camerarot.y = mouse_delta.y * 0.05
    else:
        camerarot.x = 0
        camerarot.y = 0

    # Update camera movement, custom controls
    forward = (pr.is_key_down(pr.KEY_W) or pr.is_key_down(pr.KEY_UP)) * 0.1 \
        - (pr.is_key_down(pr.KEY_S) or pr.is_key_down(pr.KEY_DOWN)) * 0.1
    right = (pr.is_key_down(pr.KEY_D) or pr.is_key_down(pr.KEY_RIGHT)) * 0.1 \
        - (pr.is_key_down(pr.KEY_A) or pr.is_key_down(pr.KEY_LEFT)) * 0.1
    pr.update_camera_pro(camera,
                         (forward, right, 0.0),             # Move forward-backward, right-left, up-down
                         camerarot,                         # Camera rotation
                         pr.get_mouse_wheel_move() * -2.0)  # Move to target (zoom)

    # Cycle between models on mouse click
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        current_model = (current_model + 1) % len(models)

    # Update the shader with the camera view vector (points towards { 0.0f, 0.0f, 0.0f })
    pr.set_shader_value(shader, shader.locs[pr.SHADER_LOC_VECTOR_VIEW], camera.position, pr.SHADER_UNIFORM_VEC3)

    # Update light values (actually, only enable/disable them)
    for light in lights:
        update_light_values(shader, light)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw 3D model
    pr.begin_mode_3d(camera)
    pr.draw_model(models[current_model], modelpos, 1.0, pr.WHITE)
    pr.draw_grid(10, 1.0)

    # Draw spheres to show where the lights are
    for light in lights:
        if light.enabled:
            pr.draw_sphere_ex(light.position, 0.2, 8, 8, light.color)
        else:
            pr.draw_sphere_wires(light.position, 0.2, 8, 8, pr.color_alpha(light.color, 0.3))
    pr.end_mode_3d()

    # Display info
    pr.draw_rectangle(10, 40, 340, 70, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(10, 40, 340, 70, pr.fade(pr.DARKBLUE, 0.5))
    pr.draw_text("- MOUSE LEFT BUTTON: CYCLE VOX MODELS", 20, 50, 10, pr.BLUE)
    pr.draw_text("- MOUSE MIDDLE BUTTON: ZOOM OR ROTATE CAMERA", 20, 70, 10, pr.BLUE)
    pr.draw_text("- UP-DOWN-LEFT-RIGHT KEYS: MOVE CAMERA", 20, 90, 10, pr.BLUE)
    pr.draw_text(f"VOX model file: {VOX_FILE_NAMES[current_model].name}", 10, 10, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
