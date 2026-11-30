"""raylib [models] example - first person maze

Ported from raylib/examples/models/models_first_person_maze.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "models"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - first person maze")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(0.2, 0.4, 0.2), target=(0.185, 0.4, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

im_map = pr.load_image(str(RESOURCES / "cubicmap.png"))  # Load cubicmap image (RAM)
cubicmap = pr.load_texture_from_image(im_map)            # Convert image to texture to display (VRAM)
mesh = pr.gen_mesh_cubicmap(im_map, (1.0, 1.0, 1.0))
model = pr.load_model_from_mesh(mesh)

# NOTE: By default each cube is mapped to one part of texture atlas
texture = pr.load_texture(str(RESOURCES / "cubicmap_atlas.png"))      # Load map texture
model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture  # Set map diffuse texture

# Get map image data to be used for collision detection: (height, width, 4) RGBA
map_pixels = pr.load_image_colors(im_map)
pr.unload_image(im_map)  # Unload image from RAM

map_position = pr.Vector3(-16.0, 0.0, -8.0)  # Set model position

pr.disable_cursor()  # Limit cursor to relative movement inside the window

pr.set_target_fps(60)


def frame(dt):
    # Update
    old_cam_pos = pr.Vector3(*camera.position)  # Store old camera position (a copy)

    pr.update_camera(camera, pr.CAMERA_FIRST_PERSON)

    # Check player collision (we simplify to 2D collision detection)
    player_pos = pr.Vector2(camera.position.x, camera.position.z)
    player_radius = 0.1  # Collision radius (player is modelled as a cilinder for collision)

    # Out-of-limits security check
    player_cell_x = min(max(int(player_pos.x - map_position.x + 0.5), 0), cubicmap.width - 1)
    player_cell_y = min(max(int(player_pos.y - map_position.z + 0.5), 0), cubicmap.height - 1)

    # Check map collisions using image data and player position against surrounding cells only
    for y in range(max(player_cell_y - 1, 0), min(player_cell_y + 2, cubicmap.height)):
        for x in range(max(player_cell_x - 1, 0), min(player_cell_x + 2, cubicmap.width)):
            # NOTE: Collision: Only checking R channel for white pixel
            if map_pixels[y, x, 0] == 255 and pr.check_collision_circle_rec(
                    player_pos, player_radius,
                    (map_position.x - 0.5 + x * 1.0, map_position.z - 0.5 + y * 1.0, 1.0, 1.0)):
                # Collision detected, reset camera position
                camera.position = old_cam_pos

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(model, map_position, 1.0, pr.WHITE)  # Draw maze map
    pr.end_mode_3d()

    map_x = pr.get_screen_width() - cubicmap.width * 4 - 20
    pr.draw_texture_ex(cubicmap, (map_x, 20.0), 0.0, 4.0, pr.WHITE)
    pr.draw_rectangle_lines(map_x, 20, cubicmap.width * 4, cubicmap.height * 4, pr.GREEN)

    # Draw player position radar
    pr.draw_rectangle(map_x + player_cell_x * 4, 20 + player_cell_y * 4, 4, 4, pr.RED)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
