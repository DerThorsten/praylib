"""raylib [shaders] example - basic lighting

Ported from raylib/examples/shaders/shaders_basic_lighting.c (original by Chris Camacho, zlib license).
"""
from dataclasses import dataclass
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# rlights.h (the part needed here)
MAX_LIGHTS = 4
LIGHT_DIRECTIONAL, LIGHT_POINT = 0, 1


@dataclass
class Light:
    type: int
    enabled: bool
    position: pr.Vector3
    target: pr.Vector3
    color: pr.Color
    enabled_loc: int = -1
    type_loc: int = -1
    position_loc: int = -1
    target_loc: int = -1
    color_loc: int = -1


lights_count = 0  # Current amount of created lights


def create_light(type, position, target, color, shader):
    """Create a light and get shader locations"""
    global lights_count
    i = lights_count
    light = Light(type, True, pr.Vector3(*position), pr.Vector3(*target), pr.Color(*color),
                  pr.get_shader_location(shader, f"lights[{i}].enabled"),
                  pr.get_shader_location(shader, f"lights[{i}].type"),
                  pr.get_shader_location(shader, f"lights[{i}].position"),
                  pr.get_shader_location(shader, f"lights[{i}].target"),
                  pr.get_shader_location(shader, f"lights[{i}].color"))
    update_light_values(shader, light)
    lights_count += 1
    return light


def update_light_values(shader, light):
    """Send light properties to shader"""
    pr.set_shader_value(shader, light.enabled_loc, int(light.enabled), pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, light.type_loc, light.type, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, light.position_loc, light.position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, light.target_loc, light.target, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, light.color_loc, [c / 255 for c in light.color], pr.SHADER_UNIFORM_VEC4)


pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)  # Enable Multi Sampling Anti Aliasing 4x (if available)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - basic lighting")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(2.0, 4.0, 6.0), target=(0.0, 0.5, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load basic lighting shader
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lighting.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lighting.fs"))
# Get some required shader locations
shader.locs[pr.SHADER_LOC_VECTOR_VIEW] = pr.get_shader_location(shader, "viewPos")
# NOTE: "matModel" location name is automatically assigned on shader loading

# Ambient light level (some basic lighting)
ambient_loc = pr.get_shader_location(shader, "ambient")
pr.set_shader_value(shader, ambient_loc, (0.1, 0.1, 0.1, 1.0), pr.SHADER_UNIFORM_VEC4)

# Create lights
lights = [
    create_light(LIGHT_POINT, (-2, 1, -2), (0, 0, 0), pr.YELLOW, shader),
    create_light(LIGHT_POINT, (2, 1, 2), (0, 0, 0), pr.RED, shader),
    create_light(LIGHT_POINT, (-2, 1, 2), (0, 0, 0), pr.GREEN, shader),
    create_light(LIGHT_POINT, (2, 1, -2), (0, 0, 0), pr.BLUE, shader),
]

pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Update the shader with the camera view vector (points towards { 0.0f, 0.0f, 0.0f })
    pr.set_shader_value(shader, shader.locs[pr.SHADER_LOC_VECTOR_VIEW], camera.position, pr.SHADER_UNIFORM_VEC3)

    # Check key inputs to enable/disable lights
    for light, key in zip(lights, (pr.KEY_Y, pr.KEY_R, pr.KEY_G, pr.KEY_B)):
        if pr.is_key_pressed(key):
            light.enabled = not light.enabled

    # Update light values (actually, only enable/disable them)
    for light in lights:
        update_light_values(shader, light)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    pr.begin_shader_mode(shader)
    pr.draw_plane((0, 0, 0), (10.0, 10.0), pr.WHITE)
    pr.draw_cube((0, 0, 0), 2.0, 4.0, 2.0, pr.WHITE)
    pr.end_shader_mode()

    # Draw spheres to show where the lights are
    for light in lights:
        if light.enabled:
            pr.draw_sphere_ex(light.position, 0.2, 8, 8, light.color)
        else:
            pr.draw_sphere_wires(light.position, 0.2, 8, 8, pr.color_alpha(light.color, 0.3))

    pr.draw_grid(10, 1.0)

    pr.end_mode_3d()

    pr.draw_fps(10, 10)
    pr.draw_text("Use keys [Y][R][G][B] to toggle lights", 10, 40, 20, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
