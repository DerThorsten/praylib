"""raylib [shaders] example - texture tiling

Ported from raylib/examples/shaders/shaders_texture_tiling.c (original by Luis Almeida, zlib license).
"""
from pathlib import Path

import praylib as pr

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - texture tiling")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(4.0, 4.0, 4.0), target=(0.0, 0.5, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Load a cube model
cube = pr.gen_mesh_cube(1.0, 1.0, 1.0)
model = pr.load_model_from_mesh(cube)

# Load a texture and assign to cube model
texture = pr.load_texture(str(RESOURCES / "cubicmap_atlas.png"))
model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture

# Set the texture tiling using a shader
tiling = (3.0, 3.0)
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/tiling.fs"))
pr.set_texture_wrap(texture, pr.TEXTURE_WRAP_REPEAT)
pr.set_shader_value(shader, pr.get_shader_location(shader, "tiling"), tiling, pr.SHADER_UNIFORM_VEC2)
model.materials[0].shader = shader

pr.disable_cursor()  # Limit cursor to relative movement inside the window (browser: after a click)

pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_FREE)

    if pr.is_key_pressed(pr.KEY_Z):
        camera.target = (0.0, 0.5, 0.0)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.begin_shader_mode(shader)
    pr.draw_model(model, (0.0, 0.0, 0.0), 2.0, pr.WHITE)
    pr.end_shader_mode()

    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_text("Use mouse to rotate the camera", 10, 10, 20, pr.DARKGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
