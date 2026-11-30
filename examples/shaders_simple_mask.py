"""raylib [shaders] example - simple mask

Ported from raylib/examples/shaders/shaders_simple_mask.c (original by Chris Camacho, zlib license).

The shader uses a texture as a mask: MATERIAL_MAP_EMISSION is used as a spare slot
for the 2nd texture (don't use MATERIAL_MAP_IRRADIANCE, MATERIAL_MAP_PREFILTER or
MATERIAL_MAP_CUBEMAP: they are bound as cube maps).
"""
from pathlib import Path

import praylib as pr
from praylib import raymath as rm

RESOURCES = Path(__file__).parent / "resources" / "shaders"
RESOURCES_OWN = Path(__file__).parent / "resources" / "shaders_simple_mask"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - simple mask")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(0.0, 1.0, 2.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# Define our three models to show the shader on
model1 = pr.load_model_from_mesh(pr.gen_mesh_torus(0.3, 1, 16, 32))
model2 = pr.load_model_from_mesh(pr.gen_mesh_cube(0.8, 0.8, 0.8))
# Generate model to be shaded just to see the gaps in the other two
model3 = pr.load_model_from_mesh(pr.gen_mesh_sphere(1, 16, 16))

# Load the shader
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/mask.fs"))

# Load and apply the diffuse texture (colour map)
tex_diffuse = pr.load_texture(str(RESOURCES_OWN / "plasma.png"))
# Using MATERIAL_MAP_EMISSION as a spare slot to use for 2nd texture
tex_mask = pr.load_texture(str(RESOURCES / "mask.png"))
for model in (model1, model2):
    model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = tex_diffuse
    model.materials[0].maps[pr.MATERIAL_MAP_EMISSION].texture = tex_mask
shader.locs[pr.SHADER_LOC_MAP_EMISSION] = pr.get_shader_location(shader, "mask")

# Frame is incremented each frame to animate the shader
shader_frame = pr.get_shader_location(shader, "frame")

# Apply the shader to the two models
model1.materials[0].shader = shader
model2.materials[0].shader = shader

frames_counter = 0
rotation = pr.Vector3(0, 0, 0)  # Model rotation angles

pr.disable_cursor()  # Limit cursor to relative movement inside the window (browser: after a click)
pr.set_target_fps(60)


def frame(dt):
    global frames_counter
    pr.update_camera(camera, pr.CAMERA_FIRST_PERSON)

    frames_counter += 1
    rotation.x += 0.01
    rotation.y += 0.005
    rotation.z -= 0.0025

    # Send frames counter to shader for animation
    pr.set_shader_value(shader, shader_frame, frames_counter, pr.SHADER_UNIFORM_INT)

    # Rotate one of the models
    model1.transform = rm.matrix_rotate_xyz(rotation)

    pr.begin_drawing()
    pr.clear_background(pr.DARKBLUE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model1, (0.5, 0.0, 0.0), 1, pr.WHITE)
    pr.draw_model_ex(model2, (-0.5, 0.0, 0.0), (1.0, 1.0, 0.0), 50, (1.0, 1.0, 1.0), pr.WHITE)
    pr.draw_model(model3, (0.0, 0.0, -1.5), 1, pr.WHITE)
    pr.draw_grid(10, 1.0)  # Draw a grid
    pr.end_mode_3d()

    # (y = 698: below the 450 px window, as in the C original)
    text = f"Frame: {frames_counter}"
    pr.draw_rectangle(16, 698, pr.measure_text(text, 20) + 8, 42, pr.BLUE)
    pr.draw_text(text, 20, 700, 20, pr.WHITE)

    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
