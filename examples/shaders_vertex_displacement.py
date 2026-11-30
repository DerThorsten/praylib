"""raylib [shaders] example - vertex displacement

Ported from raylib/examples/shaders/shaders_vertex_displacement.c (original by Alex ZH, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import rlgl

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - vertex displacement")

# Set up camera
camera = pr.Camera3D(position=(20.0, 5.0, -20.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=60.0, projection=pr.CAMERA_PERSPECTIVE)

# Load vertex and fragment shaders
shader = pr.load_shader(str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/vertex_displacement.vs"),
                        str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/vertex_displacement.fs"))

# Load perlin noise texture
perlin_noise_image = pr.gen_image_perlin_noise(512, 512, 0, 0, 1.0)
perlin_noise_map = pr.load_texture_from_image(perlin_noise_image)
pr.unload_image(perlin_noise_image)

# Set shader uniform location
perlin_noise_map_loc = pr.get_shader_location(shader, "perlinNoiseMap")
rlgl.enable_shader(shader.id)
rlgl.active_texture_slot(1)
rlgl.enable_texture(perlin_noise_map.id)
rlgl.set_uniform_sampler(perlin_noise_map_loc, 1)

# Create a plane mesh and model
plane_mesh = pr.gen_mesh_plane(50, 50, 50, 50)
plane_model = pr.load_model_from_mesh(plane_mesh)
# Set plane model material
plane_model.materials[0].shader = shader

time = 0.0

pr.set_target_fps(60)


def frame(dt):
    global time
    pr.update_camera(camera, pr.CAMERA_FREE)  # Update camera

    time += pr.get_frame_time()  # Update time variable
    pr.set_shader_value(shader, pr.get_shader_location(shader, "time"), time, pr.SHADER_UNIFORM_FLOAT)  # Send time value to shader

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.begin_shader_mode(shader)
    # Draw plane model
    pr.draw_model(plane_model, (0.0, 0.0, 0.0), 1.0, (255, 255, 255, 255))
    pr.end_shader_mode()
    pr.end_mode_3d()

    pr.draw_text("Vertex displacement", 10, 10, 20, pr.DARKGRAY)
    pr.draw_fps(10, 40)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
