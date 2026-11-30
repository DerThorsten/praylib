"""raylib [shaders] example - fog rendering

Ported from raylib/examples/shaders/shaders_fog_rendering.c (original by Chris Camacho, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import raymath as rm

RESOURCES = Path(__file__).parent / "resources" / "shaders"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

LIGHT_POINT = 1  # rlights.h light type


def create_light(index, type, position, target, color, shader):
    """rlights.h CreateLight(): set the shader uniforms of light `index` (enabled)"""
    def loc(field):
        return pr.get_shader_location(shader, f"lights[{index}].{field}")

    pr.set_shader_value(shader, loc("enabled"), 1, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, loc("type"), type, pr.SHADER_UNIFORM_INT)
    pr.set_shader_value(shader, loc("position"), position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, loc("target"), target, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, loc("color"), [c / 255 for c in color], pr.SHADER_UNIFORM_VEC4)


pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)  # Enable Multi Sampling Anti Aliasing 4x (if available)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - fog rendering")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(2.0, 2.0, 6.0), target=(0.0, 0.5, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load models and texture
model_a = pr.load_model_from_mesh(pr.gen_mesh_torus(0.4, 1.0, 16, 32))
model_b = pr.load_model_from_mesh(pr.gen_mesh_cube(1.0, 1.0, 1.0))
model_c = pr.load_model_from_mesh(pr.gen_mesh_sphere(0.5, 32, 32))
texture = pr.load_texture(str(RESOURCES / "texel_checker.png"))

# Assign texture to default model material
for model in (model_a, model_b, model_c):
    model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture

# Load shader and set up some uniforms
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lighting.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/fog.fs"))
shader.locs[pr.SHADER_LOC_MATRIX_MODEL] = pr.get_shader_location(shader, "matModel")
shader.locs[pr.SHADER_LOC_VECTOR_VIEW] = pr.get_shader_location(shader, "viewPos")

# Ambient light level
ambient_loc = pr.get_shader_location(shader, "ambient")
pr.set_shader_value(shader, ambient_loc, (0.2, 0.2, 0.2, 1.0), pr.SHADER_UNIFORM_VEC4)

fog_color_loc = pr.get_shader_location(shader, "fogColor")
pr.set_shader_value(shader, fog_color_loc, pr.color_normalize(pr.GRAY), pr.SHADER_UNIFORM_VEC4)

fog_density = 0.15
fog_density_loc = pr.get_shader_location(shader, "fogDensity")
pr.set_shader_value(shader, fog_density_loc, fog_density, pr.SHADER_UNIFORM_FLOAT)

# NOTE: All models share the same shader
for model in (model_a, model_b, model_c):
    model.materials[0].shader = shader

# Using just 1 point lights
create_light(0, LIGHT_POINT, (0, 2, 6), (0, 0, 0), pr.WHITE, shader)

pr.set_target_fps(60)


def frame(dt):
    global fog_density
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    if pr.is_key_down(pr.KEY_UP):
        fog_density = min(fog_density + 0.001, 1.0)
    if pr.is_key_down(pr.KEY_DOWN):
        fog_density = max(fog_density - 0.001, 0.0)

    pr.set_shader_value(shader, fog_density_loc, fog_density, pr.SHADER_UNIFORM_FLOAT)

    # Rotate the torus
    model_a.transform = rm.matrix_multiply(model_a.transform, rm.matrix_rotate_x(-0.025))
    model_a.transform = rm.matrix_multiply(model_a.transform, rm.matrix_rotate_z(0.012))

    # Update the light shader with the camera view position
    pr.set_shader_value(shader, shader.locs[pr.SHADER_LOC_VECTOR_VIEW], camera.position, pr.SHADER_UNIFORM_VEC3)

    pr.begin_drawing()
    pr.clear_background(pr.GRAY)

    pr.begin_mode_3d(camera)

    # Draw the three models
    pr.draw_model(model_a, (0, 0, 0), 1.0, pr.WHITE)
    pr.draw_model(model_b, (-2.6, 0, 0), 1.0, pr.WHITE)
    pr.draw_model(model_c, (2.6, 0, 0), 1.0, pr.WHITE)

    for i in range(-20, 20, 2):
        pr.draw_model(model_a, (i, 0, 2), 1.0, pr.WHITE)

    pr.end_mode_3d()

    pr.draw_text(f"Use KEY_UP/KEY_DOWN to change fog density [{fog_density:.2f}]", 10, 10, 20, pr.RAYWHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
