"""raylib [models] example - loading

NOTE: raylib supports multiple models file formats: OBJ, GLTF/GLB, IQM, VOX, M3D
(drop a model file or a .png texture on the window to load it)

Ported from raylib/examples/models/models_loading.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES_OWN = Path(__file__).parent / "resources" / "models_loading"
MODEL_EXTENSIONS = ".obj;.gltf;.glb;.vox;.iqm;.m3d"  # Model file formats supported

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - loading")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(50.0, 50.0, 50.0), target=(0.0, 12.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

model = pr.load_model(str(RESOURCES_OWN / "models/obj/castle.obj"))                 # Load model
texture = pr.load_texture(str(RESOURCES_OWN / "models/obj/castle_diffuse.png"))     # Load model texture
model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture                 # Set map diffuse texture

position = pr.Vector3(0.0, 0.0, 0.0)  # Set model position

bounds = pr.get_mesh_bounding_box(model.meshes[0])  # Set model bounds

# NOTE: bounds are calculated from the original size of the model,
# if model is scaled on drawing, bounds must be also scaled

selected = False  # Selected object flag

pr.set_target_fps(60)


def frame(dt):
    global model, texture, bounds, selected

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    # Load new models/textures on drag&drop
    if pr.is_file_dropped():
        dropped_files = pr.load_dropped_files()

        if len(dropped_files) == 1:  # Only support one file dropped
            if pr.is_file_extension(dropped_files[0], MODEL_EXTENSIONS):
                pr.unload_model(model)                    # Unload previous model
                model = pr.load_model(dropped_files[0])   # Load new model
                model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture  # Set current map diffuse texture

                bounds = pr.get_mesh_bounding_box(model.meshes[0])

                # Move camera position from target enough distance to visualize model properly
                camera.position = bounds.max + pr.Vector3(10.0, 10.0, 10.0)
            elif pr.is_file_extension(dropped_files[0], ".png"):  # Texture file formats supported
                # Unload current model texture and load new one
                pr.unload_texture(texture)
                texture = pr.load_texture(dropped_files[0])
                model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture

    # Select model on mouse click
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        # Check collision between ray and box
        if pr.get_ray_collision_box(pr.get_screen_to_world_ray(pr.get_mouse_position(), camera), bounds).hit:
            selected = not selected
        else:
            selected = False

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    pr.draw_model(model, position, 1.0, pr.WHITE)  # Draw 3d model with texture

    pr.draw_grid(20, 10.0)  # Draw a grid

    if selected:
        pr.draw_bounding_box(bounds, pr.GREEN)  # Draw selection box

    pr.end_mode_3d()

    pr.draw_text("Drag & drop model to load mesh/texture.", 10, pr.get_screen_height() - 20, 10, pr.DARKGRAY)
    if selected:
        pr.draw_text("MODEL SELECTED", pr.get_screen_width() - 110, 10, 10, pr.GREEN)

    pr.draw_text("(c) Castle 3D model by Alberto Cano", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
