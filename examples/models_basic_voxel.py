"""raylib [models] example - basic voxel

Ported from raylib/examples/models/models_basic_voxel.c (original by Tim Little, zlib license).
"""
import itertools

import praylib as pr

WORLD_SIZE = 8  # Size of our voxel world (8x8x8 cubes)

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - basic voxel")

pr.disable_cursor()  # Lock mouse to window center

# Define the camera to look into our 3d world (first person)
camera = pr.Camera3D(
    position=(-2.0, 0.0, -2.0),   # Camera position at ground level
    target=(0.0, 0.0, 0.0),       # Camera looking at point
    up=(0.0, 1.0, 0.0),           # Camera up vector
    fovy=45.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Create a cube model
cube_mesh = pr.gen_mesh_cube(1.0, 1.0, 1.0)     # Create a unit cube mesh
cube_model = pr.load_model_from_mesh(cube_mesh)  # Convert mesh to a model
cube_model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].color = pr.BEIGE

# Initialize voxel world - fill with voxels: the set of filled (x, y, z) positions
voxels = set(itertools.product(range(WORLD_SIZE), repeat=3))

pr.set_target_fps(60)


def frame(dt):
    # Update
    pr.update_camera(camera, pr.CAMERA_FIRST_PERSON)

    # Handle voxel removal with mouse click
    # This method is quite inefficient. Ray marching through the voxel grid using DDA would be faster, but more complex.
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        # Cast a ray from the screen center (where crosshair would be)
        screen_center = (pr.get_screen_width() / 2.0, pr.get_screen_height() / 2.0)
        ray = pr.get_screen_to_world_ray(screen_center, camera)

        # Check ray collision with all voxels
        closest_distance = 99999.0
        closest_voxel = None
        for x, y, z in voxels:
            # Build a bounding box for this voxel
            box = pr.BoundingBox(min=(x - 0.5, y - 0.5, z - 0.5), max=(x + 0.5, y + 0.5, z + 0.5))

            # Check ray-box collision
            collision = pr.get_ray_collision_box(ray, box)
            if collision.hit and collision.distance < closest_distance:
                closest_distance = collision.distance
                closest_voxel = (x, y, z)

        # Remove the closest voxel if one was hit
        if closest_voxel is not None:
            voxels.remove(closest_voxel)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_grid(10, 1.0)

    # Draw all voxels
    for position in voxels:
        pr.draw_model(cube_model, position, 1.0, pr.BEIGE)
        pr.draw_cube_wires(position, 1.0, 1.0, 1.0, pr.BLACK)

    pr.end_mode_3d()

    # Draw reference point for raycasting to delete blocks
    pr.draw_circle(pr.get_screen_width() // 2, pr.get_screen_height() // 2, 4, pr.RED)

    pr.draw_text("Left-click a voxel to remove it!", 10, 10, 20, pr.DARKGRAY)
    pr.draw_text("WASD to move, mouse to look around", 10, 35, 10, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
