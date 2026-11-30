"""raylib [shaders] example - custom uniform

Ported from raylib/examples/shaders/shaders_custom_uniform.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
RESOURCES_OWN = Path(__file__).parent / "resources" / "shaders_custom_uniform"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)  # Enable Multi Sampling Anti Aliasing 4x (if available)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - custom uniform")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(8.0, 8.0, 8.0), target=(0.0, 1.5, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

model = pr.load_model(str(RESOURCES_OWN / "models/barracks.obj"))                # Load OBJ model
texture = pr.load_texture(str(RESOURCES_OWN / "models/barracks_diffuse.png"))    # Load model texture (diffuse map)
model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture               # Set model diffuse texture

position = pr.Vector3(0.0, 0.0, 0.0)  # Set model position

# Load postprocessing shader
# NOTE: None for the vertex shader forces usage of internal default vertex shader
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/swirl.fs"))

# Get variable (uniform) location on the shader to connect with the program
# NOTE: If uniform variable could not be found in the shader, function returns -1
swirl_center_loc = pr.get_shader_location(shader, "center")

# Create a RenderTexture2D to be used for render to texture
target = pr.load_render_texture(SCREEN_WIDTH, SCREEN_HEIGHT)

pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    mouse_position = pr.get_mouse_position()
    swirl_center = (mouse_position.x, SCREEN_HEIGHT - mouse_position.y)

    # Send new value to the shader to be used on drawing
    pr.set_shader_value(shader, swirl_center_loc, swirl_center, pr.SHADER_UNIFORM_VEC2)

    pr.begin_texture_mode(target)  # Enable drawing to texture
    pr.clear_background(pr.RAYWHITE)  # Clear texture background

    pr.begin_mode_3d(camera)  # Begin 3d mode drawing
    pr.draw_model(model, position, 0.5, pr.WHITE)  # Draw 3d model with texture
    pr.draw_grid(10, 1.0)  # Draw a grid
    pr.end_mode_3d()  # End 3d mode drawing, returns to orthographic 2d mode

    pr.draw_text("TEXT DRAWN IN RENDER TEXTURE", 200, 10, 30, pr.RED)
    pr.end_texture_mode()  # End drawing to texture (now we have a texture available for next passes)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)  # Clear screen background

    # Enable shader using the custom uniform
    pr.begin_shader_mode(shader)
    # NOTE: Render texture must be y-flipped due to default OpenGL coordinates (left-bottom)
    pr.draw_texture_rec(target.texture, (0, 0, target.texture.width, -target.texture.height), (0, 0), pr.WHITE)
    pr.end_shader_mode()

    # Draw some 2d text over drawn texture
    pr.draw_text("(c) Barracks 3D model by Alberto Cano", SCREEN_WIDTH - 220, SCREEN_HEIGHT - 20, 10, pr.GRAY)
    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
