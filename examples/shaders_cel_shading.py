"""raylib [shaders] example - cel shading

Ported from raylib/examples/shaders/shaders_cel_shading.c (original by Gleb A, zlib license).
"""
import math
from dataclasses import dataclass
from pathlib import Path

import praylib as pr
from praylib import raymath as rm
from praylib import rlgl

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# ---- the needed part of rlights.h ----
MAX_LIGHTS = 4  # Max dynamic lights supported by shader
LIGHT_DIRECTIONAL, LIGHT_POINT = 0, 1


@dataclass
class Light:
    type: int
    enabled: bool
    position: tuple
    target: tuple
    color: pr.Color
    # Shader locations
    enabled_loc: int
    type_loc: int
    position_loc: int
    target_loc: int
    color_loc: int


lights_count = 0  # Current amount of created lights


def create_light(type, position, target, color, shader):
    """Create a light and get shader locations."""
    global lights_count
    i = lights_count
    light = Light(type, True, position, target, color,
                  # NOTE: Lighting shader naming must be the provided ones
                  pr.get_shader_location(shader, f"lights[{i}].enabled"),
                  pr.get_shader_location(shader, f"lights[{i}].type"),
                  pr.get_shader_location(shader, f"lights[{i}].position"),
                  pr.get_shader_location(shader, f"lights[{i}].target"),
                  pr.get_shader_location(shader, f"lights[{i}].color"))
    update_light_values(shader, light)
    lights_count += 1
    return light


def update_light_values(shader, light):
    """Send light properties to shader."""
    pr.set_shader_value(shader, light.enabled_loc, int(light.enabled), pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, light.type_loc, light.type, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, light.position_loc, light.position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, light.target_loc, light.target, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, light.color_loc, [c / 255.0 for c in light.color], pr.SHADER_UNIFORM_VEC4)
# ----


pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - cel shading")

camera = pr.Camera3D(position=(9.0, 6.0, 9.0), target=(0.0, 1.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load model
model = pr.load_model(str(RESOURCES / "models/old_car_new.glb"))

# Load cel shader
cel_shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/cel.vs"),
                            str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/cel.fs"))
cel_shader.locs[pr.SHADER_LOC_VECTOR_VIEW] = pr.get_shader_location(cel_shader, "viewPos")

# Apply cel shader to model, keep copy of default shader
# (model.materials[0].shader is a reference into the model: the model's default material
# has raylib's default shader, a default material gives a copy of it)
default_shader = pr.load_material_default().shader
model.materials[0].shader = cel_shader

# numBands: controls toon quantization steps (2 = hard binary, 20 = near-smooth)
num_bands = 10.0
num_bands_loc = pr.get_shader_location(cel_shader, "numBands")
pr.set_shader_value(cel_shader, num_bands_loc, num_bands, pr.SHADER_UNIFORM_FLOAT)

# Inverted-hull outline shader: draws back faces extruded along normals
outline_shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/outline_hull.vs"),
                                str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/outline_hull.fs"))
outline_thickness_loc = pr.get_shader_location(outline_shader, "outlineThickness")

# Single directional white light, angled so toon bands are visible on the model sides.
# Spins opposite to CAMERA_ORBITAL (0.5 rad/s) so lighting changes as you watch.
lights = [create_light(LIGHT_DIRECTIONAL, (50.0, 50.0, 50.0), (0.0, 0.0, 0.0), pr.WHITE, cel_shader)]

cel_enabled = True
outline_enabled = True

pr.set_target_fps(60)


def frame(dt):
    global cel_enabled, outline_enabled, num_bands
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    pr.set_shader_value(cel_shader, int(cel_shader.locs[pr.SHADER_LOC_VECTOR_VIEW]), camera.position,
                        pr.SHADER_UNIFORM_VEC3)

    # [Z] Toggle cel shading on/off
    if pr.is_key_pressed(pr.KEY_Z):
        cel_enabled = not cel_enabled
        model.materials[0].shader = cel_shader if cel_enabled else default_shader

    # [C] Toggle outline on/off
    if pr.is_key_pressed(pr.KEY_C):
        outline_enabled = not outline_enabled

    # [Q/E] Decrease/increase toon band count (press or hold to repeat)
    if pr.is_key_pressed(pr.KEY_E) or pr.is_key_pressed_repeat(pr.KEY_E):
        num_bands = rm.clamp(num_bands + 1.0, 2.0, 20.0)
    if pr.is_key_pressed(pr.KEY_Q) or pr.is_key_pressed_repeat(pr.KEY_Q):
        num_bands = rm.clamp(num_bands - 1.0, 2.0, 20.0)
    pr.set_shader_value(cel_shader, num_bands_loc, num_bands, pr.SHADER_UNIFORM_FLOAT)

    # Spin light opposite to CAMERA_ORBITAL (0.5 rad/s), angled 45 degrees off vertical
    t = pr.get_time()
    lights[0].position = (math.sin(-t * 0.3) * 5.0, 5.0, math.cos(-t * 0.3) * 5.0)

    for light in lights:
        update_light_values(cel_shader, light)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    if outline_enabled:
        # Outline pass: cull front faces, draw extruded back faces as silhouette
        thickness = 0.005
        pr.set_shader_value(outline_shader, outline_thickness_loc, thickness, pr.SHADER_UNIFORM_FLOAT)

        rlgl.set_cull_face(rlgl.RL_CULL_FACE_FRONT)

        model.materials[0].shader = outline_shader

        pr.draw_model(model, (0.0, 0.0, 0.0), 0.75, pr.WHITE)

        model.materials[0].shader = cel_shader if cel_enabled else default_shader

        rlgl.set_cull_face(rlgl.RL_CULL_FACE_BACK)

    pr.draw_model(model, (0.0, 0.0, 0.0), 0.75, pr.WHITE)
    pr.draw_sphere_ex(lights[0].position, 0.2, 50, 50, pr.YELLOW)  # Light position indicator
    pr.draw_grid(10, 10.0)

    pr.end_mode_3d()

    pr.draw_fps(10, 10)
    pr.draw_text(f"Cel: {'ON' if cel_enabled else 'OFF'}  [Z]", 10, 65, 20,
                 pr.DARKGREEN if cel_enabled else pr.DARKGRAY)
    pr.draw_text(f"Outline: {'ON' if outline_enabled else 'OFF'}  [C]", 10, 90, 20,
                 pr.DARKGREEN if outline_enabled else pr.DARKGRAY)
    pr.draw_text(f"Bands: {num_bands:.0f}  [Q/E]", 10, 115, 20, pr.DARKGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
