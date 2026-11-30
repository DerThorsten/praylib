"""raylib [shaders] example - lights bloom

Ported from raylib/examples/shaders/shaders_lights_bloom.c (original by PanicTitan, zlib license).
"""
import math
from pathlib import Path

import praylib as pr

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

MAX_LIGHTS = 8

pr.set_config_flags(pr.FLAG_MSAA_4X_HINT | pr.FLAG_VSYNC_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - lights bloom")

camera = pr.Camera3D(position=(0.0, 5.0, 9.0), target=(0.0, 0.5, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

target = pr.load_render_texture(SCREEN_WIDTH, SCREEN_HEIGHT)

# Forward multi-light shader and bloom post-process shader
light_shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lights_bloom.vs"),
                              str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lights_bloom.fs"))
bloom_shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/lights_bloom_post.fs"))

# Load models from generated cube mesh and plane
# NOTE: Meshes are automatically unloaded on unload_model()
cube = pr.load_model_from_mesh(pr.gen_mesh_cube(2.0, 2.0, 2.0))
floor = pr.load_model_from_mesh(pr.gen_mesh_plane(14.0, 14.0, 1, 1))
cube.materials[0].shader = light_shader
floor.materials[0].shader = light_shader

light_pos_loc = pr.get_shader_location(light_shader, "lightPositions")
light_col_loc = pr.get_shader_location(light_shader, "lightColors")
view_pos_loc = pr.get_shader_location(light_shader, "viewPos")

light_positions = [(0.0, 0.0, 0.0)] * MAX_LIGHTS
light_colors = [
    (1.0, 0.2, 0.2),  # Red
    (0.2, 1.0, 0.3),  # Green
    (0.2, 0.5, 1.0),  # Blue
    (1.0, 0.8, 0.1),  # Yellow
    (1.0, 0.1, 0.8),  # Magenta
    (0.1, 1.0, 1.0),  # Cyan
    (1.0, 0.4, 0.1),  # Orange
    (0.7, 0.2, 1.0),  # Purple
]

pr.set_shader_value_v(light_shader, light_col_loc, light_colors, pr.SHADER_UNIFORM_VEC3, MAX_LIGHTS)

# Glowing bulbs mark each light's position
bulb_colors = [(int(r * 255), int(g * 255), int(b * 255), 255) for r, g, b in light_colors]

pr.set_target_fps(60)


def frame(dt):
    global light_positions
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    time = pr.get_time()

    # Orbital path for each point light, its own radius/height offset by index
    light_positions = []
    for i in range(MAX_LIGHTS):
        angle = (i / MAX_LIGHTS) * 2.0 * math.pi + time * 0.6
        radius = 4.2 + math.sin(time * 1.2 + i) * 0.4
        height = 1.0 + math.sin(time * 1.8 + i) * 0.6
        light_positions.append((math.sin(angle) * radius, height, math.cos(angle) * radius))

    pr.set_shader_value_v(light_shader, light_pos_loc, light_positions, pr.SHADER_UNIFORM_VEC3, MAX_LIGHTS)
    pr.set_shader_value(light_shader, view_pos_loc, camera.position, pr.SHADER_UNIFORM_VEC3)

    # Render the lit scene to an offscreen texture
    pr.begin_texture_mode(target)
    pr.clear_background((12, 12, 18, 255))

    pr.begin_mode_3d(camera)
    pr.draw_model(cube, (0.0, 1.0, 0.0), 1.0, pr.GRAY)
    pr.draw_model(floor, (0.0, 0.0, 0.0), 1.0, pr.DARKGRAY)
    pr.draw_grid(10, 1.0)

    for position, color in zip(light_positions, bulb_colors):
        pr.draw_sphere(position, 0.15, color)
    pr.end_mode_3d()
    pr.end_texture_mode()

    # Present the offscreen texture through the bloom + tone mapping shader
    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    src_rec = (0, 0, target.texture.width, -target.texture.height)

    pr.begin_shader_mode(bloom_shader)
    # NOTE: Render texture must be y-flipped due to default OpenGL coordinates (left-bottom)
    pr.draw_texture_rec(target.texture, src_rec, (0, 0), pr.WHITE)
    pr.end_shader_mode()

    pr.draw_text("BALANCED MULTI-LIGHT + REINHARD TONE MAPPED BLOOM", 20, 20, 20, pr.GREEN)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
