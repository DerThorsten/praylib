"""raylib [models] example - point rendering

Ported from raylib/examples/models/models_point_rendering.c (original by Reese Gallagher, zlib license).

In the browser (OpenGL ES) there is no point mode: there each point is a tiny
triangle, and at most 1 million points.
"""
import math

import numpy as np

import praylib as pr
from praylib import rlgl

MAX_POINTS = 1_000_000 if pr.is_web() else 10_000_000  # 10 million (natively)
MIN_POINTS = 1000                                        # 1 thousand
VERTICES_PER_POINT = 3 if pr.is_web() else 1             # a tiny triangle in the browser
TRIANGLE = np.array([(-0.01, -0.01, 0.0), (0.01, -0.01, 0.0), (0.0, 0.01, 0.01)], np.float32)

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - point rendering")

camera = pr.Camera3D(position=(3.0, 3.0, 3.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

# ColorFromHSV(hue, 1, 1) for each hue degree
palette = np.array([tuple(pr.color_from_hsv(float(h), 1.0, 1.0)) for h in range(360)], np.uint8)
rng = np.random.default_rng()


def gen_mesh_points(num_points):
    """Generate a spherical point cloud: the mesh, the point positions and colors"""
    # REF: https://en.wikipedia.org/wiki/Spherical_coordinate_system
    theta = math.pi * rng.random(num_points)
    phi = 2.0 * math.pi * rng.random(num_points)
    r = 10.0 * rng.random(num_points)
    points = np.stack([r * np.sin(theta) * np.cos(phi),
                       r * np.sin(theta) * np.sin(phi),
                       r * np.cos(theta)], axis=1).astype(np.float32)
    colors = palette[(r * 360.0).astype(int) % 360]  # ColorFromHSV(r*360, 1, 1)

    mesh = pr.Mesh()
    vertices = np.repeat(points, VERTICES_PER_POINT, axis=0)
    if VERTICES_PER_POINT == 3:
        vertices += np.tile(TRIANGLE, (num_points, 1))
    mesh.vertices = vertices
    mesh.colors = np.repeat(colors, VERTICES_PER_POINT, axis=0)
    mesh.triangle_count = 1 if VERTICES_PER_POINT == 1 else num_points

    # Upload mesh data from CPU (RAM) to GPU (VRAM) memory
    pr.upload_mesh(mesh, False)
    return mesh, points, colors


def draw_model_points(model, position, scale, tint):
    """Draw a model as points (OpenGL ES has no point mode: there it draws the triangles)"""
    rlgl.enable_point_mode()
    rlgl.disable_backface_culling()

    pr.draw_model(model, position, scale, tint)

    rlgl.enable_backface_culling()
    rlgl.disable_point_mode()


position = pr.Vector3(0.0, 0.0, 0.0)
use_draw_model_points = True
num_points = 1000

mesh, points, colors = gen_mesh_points(num_points)
model = pr.load_model_from_mesh(mesh)

pr.set_target_fps(60)


def frame(dt):
    global use_draw_model_points, num_points, model, mesh, points, colors

    # Update
    pr.update_camera(camera, pr.CAMERA_ORBITAL)

    num_points_changed = False
    if pr.is_key_pressed(pr.KEY_SPACE):
        use_draw_model_points = not use_draw_model_points
    if pr.is_key_pressed(pr.KEY_UP):
        num_points = min(num_points * 10, MAX_POINTS)
        num_points_changed = True
    if pr.is_key_pressed(pr.KEY_DOWN):
        num_points = max(num_points // 10, MIN_POINTS)
        num_points_changed = True

    # Upload a different point cloud size
    if num_points_changed:
        pr.unload_model(model)
        mesh, points, colors = gen_mesh_points(num_points)
        model = pr.load_model_from_mesh(mesh)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    pr.begin_mode_3d(camera)
    # The new method only uploads the points once to the GPU
    if use_draw_model_points:
        draw_model_points(model, position, 1.0, pr.WHITE)
    else:
        # The old method must continually draw the "points" (lines)
        for pos, color in zip(points.tolist(), colors.tolist()):
            pr.draw_point_3d(pos, color)

    # Draw a unit sphere for reference
    pr.draw_sphere_wires(position, 1.0, 10, 10, pr.YELLOW)
    pr.end_mode_3d()

    # Draw UI text
    pr.draw_text(f"Point Count: {num_points}", 10, SCREEN_HEIGHT - 50, 40, pr.WHITE)
    pr.draw_text("UP - Increase points", 10, 40, 20, pr.WHITE)
    pr.draw_text("DOWN - Decrease points", 10, 70, 20, pr.WHITE)
    pr.draw_text("SPACE - Drawing function", 10, 100, 20, pr.WHITE)

    if use_draw_model_points:
        pr.draw_text("Using: DrawModelPoints()", 10, 130, 20, pr.GREEN)
    else:
        pr.draw_text("Using: DrawPoint3D()", 10, 130, 20, pr.RED)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
