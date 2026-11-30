"""raylib [models] example - cubicmap rendering

Ported from raylib/examples/models/models_cubicmap_rendering.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - cubicmap rendering")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(16.0, 14.0, 16.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

image = pr.load_image(str(RESOURCES / "cubicmap.png"))  # Load cubicmap image (RAM)
cubicmap = pr.load_texture_from_image(image)            # Convert image to texture to display (VRAM)

mesh = pr.gen_mesh_cubicmap(image, (1.0, 1.0, 1.0))
model = pr.load_model_from_mesh(mesh)

# NOTE: By default each cube is mapped to one part of texture atlas
texture = pr.load_texture(str(RESOURCES / "cubicmap_atlas.png"))      # Load map texture
model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture  # Set map diffuse texture

map_position = pr.Vector3(-16.0, 0.0, -8.0)  # Set model position

pr.unload_image(image)  # Unload cubesmap image from RAM, already uploaded to VRAM

pause = False  # Pause camera orbital rotation (and zoom)

pr.set_target_fps(60)


def frame(dt):
    global pause

    # Update
    if pr.is_key_pressed(pr.KEY_P):
        pause = not pause

    if not pause:
        pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model, map_position, 1.0, pr.WHITE)
    pr.end_mode_3d()

    pr.draw_texture_ex(cubicmap, (SCREEN_WIDTH - cubicmap.width * 4.0 - 20, 20.0), 0.0, 4.0, pr.WHITE)
    pr.draw_rectangle_lines(SCREEN_WIDTH - cubicmap.width * 4 - 20, 20, cubicmap.width * 4, cubicmap.height * 4, pr.GREEN)

    pr.draw_text("cubicmap image used to", 658, 90, 10, pr.GRAY)
    pr.draw_text("generate map 3d model", 658, 104, 10, pr.GRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
