"""raylib [models] example - rotating cube

Ported from raylib/examples/models/models_rotating_cube.c (original by Jopestpe, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - rotating cube")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(0.0, 3.0, 3.0),
    target=(0.0, 0.0, 0.0),
    up=(0.0, 1.0, 0.0),
    fovy=45.0,
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load image to create texture for the cube
model = pr.load_model_from_mesh(pr.gen_mesh_cube(1.0, 1.0, 1.0))
img = pr.load_image(str(RESOURCES / "cubicmap_atlas.png"))
crop = pr.image_from_image(img, (0, img.height / 2.0, img.width / 2.0, img.height / 2.0))
texture = pr.load_texture_from_image(crop)
pr.unload_image(img)
pr.unload_image(crop)

model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture

rotation = 0.0

pr.set_target_fps(60)


def frame(dt):
    global rotation

    # Update
    rotation += 1.0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    # Draw model defining: position, rotation-axis, rotation (degrees), size, and tint-color
    pr.draw_model_ex(model, (0.0, 0.0, 0.0), (0.5, 1.0, 0.0), rotation, (1.0, 1.0, 1.0), pr.WHITE)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
