"""raylib [shaders] example - postprocessing

Ported from raylib/examples/shaders/shaders_postprocessing.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "shaders"
RESOURCES_OWN = Path(__file__).parent / "resources" / "shaders_postprocessing"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

# Postprocessing shaders: (name, fragment shader file)
POSTPRO_SHADERS = [
    ("GRAYSCALE", "grayscale.fs"),
    ("POSTERIZATION", "posterization.fs"),
    ("DREAM_VISION", "dream_vision.fs"),
    ("PIXELIZER", "pixelizer.fs"),
    ("CROSS_HATCHING", "cross_hatching.fs"),
    ("CROSS_STITCHING", "cross_stitching.fs"),
    ("PREDATOR_VIEW", "predator.fs"),
    ("SCANLINES", "scanlines.fs"),
    ("FISHEYE", "fisheye.fs"),
    ("SOBEL", "sobel.fs"),
    ("BLOOM", "bloom.fs"),
    ("BLUR", "blur.fs"),
]

pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)  # Enable Multi Sampling Anti Aliasing 4x (if available)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - postprocessing")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(2.0, 3.0, 2.0), target=(0.0, 1.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

model = pr.load_model(str(RESOURCES / "models/church.obj"))                    # Load OBJ model
texture = pr.load_texture(str(RESOURCES_OWN / "models/church_diffuse.png"))    # Load model texture (diffuse map)
model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture             # Set model diffuse texture

position = pr.Vector3(0.0, 0.0, 0.0)  # Set model position

# Load all postpro shaders
# NOTE: All postpro shaders use the base vertex shader (None: the internal default one)
shaders = [pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/{file}")) for _, file in POSTPRO_SHADERS]

current_shader = 0

# Create a RenderTexture2D to be used for render to texture
target = pr.load_render_texture(SCREEN_WIDTH, SCREEN_HEIGHT)

pr.set_target_fps(60)


def frame(dt):
    global current_shader
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    if pr.is_key_pressed(pr.KEY_RIGHT):
        current_shader += 1
    elif pr.is_key_pressed(pr.KEY_LEFT):
        current_shader -= 1
    current_shader %= len(shaders)

    pr.begin_texture_mode(target)  # Enable drawing to texture
    pr.clear_background(pr.RAYWHITE)  # Clear texture background

    pr.begin_mode_3d(camera)  # Begin 3d mode drawing
    pr.draw_model(model, position, 0.1, pr.WHITE)  # Draw 3d model with texture
    pr.draw_grid(10, 1.0)  # Draw a grid
    pr.end_mode_3d()  # End 3d mode drawing, returns to orthographic 2d mode
    pr.end_texture_mode()  # End drawing to texture (now we have a texture available for next passes)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)  # Clear screen background

    # Render generated texture using selected postprocessing shader
    pr.begin_shader_mode(shaders[current_shader])
    # NOTE: Render texture must be y-flipped due to default OpenGL coordinates (left-bottom)
    pr.draw_texture_rec(target.texture, (0, 0, target.texture.width, -target.texture.height), (0, 0), pr.WHITE)
    pr.end_shader_mode()

    # Draw 2d shapes and text over drawn texture
    pr.draw_rectangle(0, 9, 580, 30, pr.fade(pr.LIGHTGRAY, 0.7))

    pr.draw_text("(c) Church 3D model by Alberto Cano", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 20, 10, pr.GRAY)
    pr.draw_text("CURRENT POSTPRO SHADER:", 10, 15, 20, pr.BLACK)
    pr.draw_text(POSTPRO_SHADERS[current_shader][0], 330, 15, 20, pr.RED)
    pr.draw_text("< >", 540, 10, 30, pr.DARKBLUE)
    pr.draw_fps(700, 15)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
