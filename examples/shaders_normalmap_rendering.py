"""raylib [shaders] example - normalmap rendering

Ported from raylib/examples/shaders/shaders_normalmap_rendering.c (original by Jeremy Montgomery, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import raymath as rm

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
RESOURCES_OWN = Path(__file__).parent / "resources" / "shaders_normalmap_rendering"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - normalmap rendering")

camera = pr.Camera3D(position=(0.0, 2.0, -4.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load basic normal map lighting shader
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/normalmap.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/normalmap.fs"))

# Get some required shader locations
shader.locs[pr.SHADER_LOC_MAP_NORMAL] = pr.get_shader_location(shader, "normalMap")
shader.locs[pr.SHADER_LOC_VECTOR_VIEW] = pr.get_shader_location(shader, "viewPos")

# NOTE: "matModel" location name is automatically assigned on shader loading,
# no need to get the location again if using that uniform name

# This example uses just 1 point light
light_position = pr.Vector3(0.0, 1.0, 0.0)
light_pos_loc = pr.get_shader_location(shader, "lightPos")

# Load a plane model that has proper normals and tangents
plane = pr.load_model(str(RESOURCES / "models/plane.glb"))

# Set the plane model's shader and texture maps
diffuse = pr.load_texture(str(RESOURCES_OWN / "tiles_diffuse.png"))
normal = pr.load_texture(str(RESOURCES_OWN / "tiles_normal.png"))

# Generate Mipmaps and use TRILINEAR filtering to help with texture aliasing
pr.gen_texture_mipmaps(diffuse)
pr.gen_texture_mipmaps(normal)

pr.set_texture_filter(diffuse, pr.TEXTURE_FILTER_TRILINEAR)
pr.set_texture_filter(normal, pr.TEXTURE_FILTER_TRILINEAR)

plane.materials[0].shader = shader
plane.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = diffuse
plane.materials[0].maps[pr.MATERIAL_MAP_NORMAL].texture = normal

# Specular exponent AKA shininess of the material
specular_exponent = 8.0
specular_exponent_loc = pr.get_shader_location(shader, "specularExponent")

# Allow toggling the normal map on and off for comparison purposes
use_normal_map = 1
use_normal_map_loc = pr.get_shader_location(shader, "useNormalMap")

pr.set_target_fps(60)


def frame(dt):
    global light_position, specular_exponent, use_normal_map
    # Move the light around on the X and Z axis using WASD keys
    direction = pr.Vector3(0.0, 0.0, 0.0)
    if pr.is_key_down(pr.KEY_W):
        direction = direction + pr.Vector3(0.0, 0.0, 1.0)
    if pr.is_key_down(pr.KEY_S):
        direction = direction + pr.Vector3(0.0, 0.0, -1.0)
    if pr.is_key_down(pr.KEY_D):
        direction = direction + pr.Vector3(-1.0, 0.0, 0.0)
    if pr.is_key_down(pr.KEY_A):
        direction = direction + pr.Vector3(1.0, 0.0, 0.0)

    direction = rm.vector3_normalize(direction)
    light_position = light_position + direction * (pr.get_frame_time() * 3.0)

    # Increase/Decrease the specular exponent(shininess)
    if pr.is_key_down(pr.KEY_UP):
        specular_exponent = rm.clamp(specular_exponent + 40.0 * pr.get_frame_time(), 2.0, 128.0)
    if pr.is_key_down(pr.KEY_DOWN):
        specular_exponent = rm.clamp(specular_exponent - 40.0 * pr.get_frame_time(), 2.0, 128.0)

    # Toggle normal map on and off
    if pr.is_key_pressed(pr.KEY_N):
        use_normal_map = 1 - use_normal_map

    # Spin plane model at a constant rate
    plane.transform = rm.matrix_rotate_y(pr.get_time() * 0.5)

    # Update shader values
    pr.set_shader_value(shader, light_pos_loc, light_position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, int(shader.locs[pr.SHADER_LOC_VECTOR_VIEW]), camera.position, pr.SHADER_UNIFORM_VEC3)
    pr.set_shader_value(shader, specular_exponent_loc, specular_exponent, pr.SHADER_UNIFORM_FLOAT)
    pr.set_shader_value(shader, use_normal_map_loc, use_normal_map, pr.SHADER_UNIFORM_INT)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.begin_shader_mode(shader)
    pr.draw_model(plane, (0.0, 0.0, 0.0), 2.0, pr.WHITE)
    pr.end_shader_mode()

    # Draw sphere to show light position
    pr.draw_sphere_wires(light_position, 0.2, 8, 8, pr.ORANGE)
    pr.end_mode_3d()

    text_color = pr.DARKGREEN if use_normal_map else pr.RED
    toggle_str = "On" if use_normal_map else "Off"
    pr.draw_text(f"Use key [N] to toggle normal map: {toggle_str}", 10, 10, 10, text_color)

    y_offset = 24
    pr.draw_text("Use keys [W][A][S][D] to move the light", 10, 10 + y_offset * 1, 10, pr.BLACK)
    pr.draw_text("Use keys [Up][Down] to change specular exponent", 10, 10 + y_offset * 2, 10, pr.BLACK)
    pr.draw_text(f"Specular Exponent: {specular_exponent:.2f}", 10, 10 + y_offset * 3, 10, pr.BLUE)

    pr.draw_fps(SCREEN_WIDTH - 90, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
