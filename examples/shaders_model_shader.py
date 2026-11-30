"""raylib [shaders] example - model shader

Ported from raylib/examples/shaders/shaders_model_shader.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
RESOURCES_OWN = Path(__file__).parent / "resources" / "shaders_model_shader"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)  # Enable Multi Sampling Anti Aliasing 4x (if available)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - model shader")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(4.0, 4.0, 4.0), target=(0.0, 1.0, -1.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

model = pr.load_model(str(RESOURCES / "models/watermill.obj"))                    # Load OBJ model
texture = pr.load_texture(str(RESOURCES_OWN / "models/watermill_diffuse.png"))    # Load model texture

# Load shader for model
# NOTE: None for the vertex shader forces usage of internal default vertex shader
shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/grayscale.fs"))

model.materials[0].shader = shader                                   # Set shader effect to 3d model
model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture   # Bind texture to model

position = pr.Vector3(0.0, 0.0, 0.0)  # Set model position

pr.disable_cursor()  # Limit cursor to relative movement inside the window (browser: after a click)
pr.set_target_fps(60)


def frame(dt):
    pr.update_camera(camera, pr.CAMERA_FREE)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model, position, 0.2, pr.WHITE)  # Draw 3d model with texture
    pr.draw_grid(10, 1.0)  # Draw a grid
    pr.end_mode_3d()

    pr.draw_text("(c) Watermill 3D model by Alberto Cano", SCREEN_WIDTH - 210, SCREEN_HEIGHT - 20, 10, pr.GRAY)
    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
