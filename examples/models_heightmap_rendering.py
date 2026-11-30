"""raylib [models] example - heightmap rendering

Ported from raylib/examples/models/models_heightmap_rendering.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - heightmap rendering")

# Define our custom camera to look into our 3d world
camera = pr.Camera3D(position=(18.0, 21.0, 18.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

image = pr.load_image(str(RESOURCES / "heightmap.png"))  # Load heightmap image (RAM)
texture = pr.load_texture_from_image(image)              # Convert image to texture (VRAM)

mesh = pr.gen_mesh_heightmap(image, (16, 8, 16))  # Generate heightmap mesh (RAM and VRAM)
model = pr.load_model_from_mesh(mesh)             # Load model from generated mesh

model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture  # Set map diffuse texture
map_position = pr.Vector3(-8.0, 0.0, -8.0)                          # Define model position

pr.unload_image(image)  # Unload heightmap image from RAM, already uploaded to VRAM

pr.set_target_fps(60)


def frame(dt):
    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model, map_position, 1.0, pr.RED)
    pr.draw_grid(20, 1.0)
    pr.end_mode_3d()

    pr.draw_texture(texture, SCREEN_WIDTH - texture.width - 20, 20, pr.WHITE)
    pr.draw_rectangle_lines(SCREEN_WIDTH - texture.width - 20, 20, texture.width, texture.height, pr.GREEN)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
