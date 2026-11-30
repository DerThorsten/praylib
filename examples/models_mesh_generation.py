"""raylib [models] example - mesh generation

Ported from raylib/examples/models/models_mesh_generation.c (original by Ramon Santamaria, zlib license).
"""
import numpy as np

import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450


def gen_mesh_custom():
    """Generate a simple triangle mesh from code"""
    mesh = pr.Mesh()
    # 1 triangle: 3 vertices at (0, 0, 0), (1, 0, 2), (2, 0, 0) (sets vertex_count and triangle_count)
    mesh.vertices = np.array([(0, 0, 0), (1, 0, 2), (2, 0, 0)], np.float32)
    mesh.normals = np.array([(0, 1, 0), (0, 1, 0), (0, 1, 0)], np.float32)
    mesh.texcoords = np.array([(0, 0), (0.5, 1.0), (1, 0)], np.float32)

    # Upload mesh data from CPU (RAM) to GPU (VRAM) memory
    pr.upload_mesh(mesh, False)
    return mesh


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - mesh generation")

# We generate a checked image for texturing
checked = pr.gen_image_checked(2, 2, 1, 1, pr.RED, pr.GREEN)
texture = pr.load_texture_from_image(checked)
pr.unload_image(checked)

models = [
    pr.load_model_from_mesh(pr.gen_mesh_plane(2, 2, 4, 3)),
    pr.load_model_from_mesh(pr.gen_mesh_cube(2.0, 1.0, 2.0)),
    pr.load_model_from_mesh(pr.gen_mesh_sphere(2, 32, 32)),
    pr.load_model_from_mesh(pr.gen_mesh_hemi_sphere(2, 16, 16)),
    pr.load_model_from_mesh(pr.gen_mesh_cylinder(1, 2, 16)),
    pr.load_model_from_mesh(pr.gen_mesh_torus(0.25, 4.0, 16, 32)),
    pr.load_model_from_mesh(pr.gen_mesh_knot(1.0, 2.0, 16, 128)),
    pr.load_model_from_mesh(pr.gen_mesh_poly(5, 2.0)),
    pr.load_model_from_mesh(gen_mesh_custom()),
]
NAMES = [
    ("PLANE", 680), ("CUBE", 680), ("SPHERE", 680), ("HEMISPHERE", 640), ("CYLINDER", 680),
    ("TORUS", 680), ("KNOT", 680), ("POLY", 680), ("Custom (triangle)", 580),
]

# NOTE: Generated meshes could be exported using export_mesh()

# Set checked texture as default diffuse component for all models material
for model in models:
    model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(5.0, 5.0, 5.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0), fovy=45.0)

# Model drawing position
position = pr.Vector3(0.0, 0.0, 0.0)

current_model = 0

pr.set_target_fps(60)


def frame(dt):
    global current_model

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        current_model = (current_model + 1) % len(models)  # Cycle between the models

    if pr.is_key_pressed(pr.KEY_RIGHT):
        current_model = (current_model + 1) % len(models)
    elif pr.is_key_pressed(pr.KEY_LEFT):
        current_model = (current_model - 1) % len(models)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    pr.draw_model(models[current_model], position, 1.0, pr.WHITE)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    pr.draw_rectangle(30, 400, 310, 30, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(30, 400, 310, 30, pr.fade(pr.DARKBLUE, 0.5))
    pr.draw_text("MOUSE LEFT BUTTON to CYCLE PROCEDURAL MODELS", 40, 410, 10, pr.BLUE)

    name, x = NAMES[current_model]
    pr.draw_text(name, x, 10, 20, pr.DARKBLUE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
