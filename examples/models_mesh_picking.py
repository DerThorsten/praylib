"""raylib [models] example - mesh picking

Ported from raylib/examples/models/models_mesh_picking.c
(original by Joel Davis and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import raymath

RESOURCES = Path(__file__).parent / "resources" / "models"
RESOURCES_OWN = Path(__file__).parent / "resources" / "models_mesh_picking"
FLT_MAX = 3.402823466e38  # Maximum value of a float

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - mesh picking")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(20.0, 20.0, 20.0), target=(0.0, 8.0, 0.0), up=(0.0, 1.6, 0.0),
                     fovy=45.0, projection=pr.CAMERA_PERSPECTIVE)

tower = pr.load_model(str(RESOURCES / "models/obj/turret.obj"))                        # Load OBJ model
texture = pr.load_texture(str(RESOURCES_OWN / "models/obj/turret_diffuse.png"))       # Load model texture
tower.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = texture                   # Set model diffuse texture

tower_pos = pr.Vector3(0.0, 0.0, 0.0)                        # Set model position
tower_bbox = pr.get_mesh_bounding_box(tower.meshes[0])       # Get mesh bounding box

# Ground quad
g0 = pr.Vector3(-50.0, 0.0, -50.0)
g1 = pr.Vector3(-50.0, 0.0, 50.0)
g2 = pr.Vector3(50.0, 0.0, 50.0)
g3 = pr.Vector3(50.0, 0.0, -50.0)

# Test triangle
ta = pr.Vector3(-25.0, 0.5, 0.0)
tb = pr.Vector3(-4.0, 2.5, 1.0)
tc = pr.Vector3(-8.0, 6.5, 0.0)

bary = pr.Vector3(0.0, 0.0, 0.0)

# Test sphere
sp = pr.Vector3(-30.0, 5.0, 5.0)
sr = 4.0

pr.set_target_fps(60)


def frame(dt):
    global bary

    # Update
    if pr.is_cursor_hidden():
        pr.update_camera(camera, pr.CAMERA_FIRST_PERSON)  # Update camera

    # Toggle camera controls
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_RIGHT):
        if pr.is_cursor_hidden():
            pr.enable_cursor()
        else:
            pr.disable_cursor()

    # Display information about closest hit
    collision = pr.RayCollision()
    hit_object_name = "None"
    collision.distance = FLT_MAX
    collision.hit = False
    cursor_color = pr.WHITE

    # Get ray and test against objects
    ray = pr.get_screen_to_world_ray(pr.get_mouse_position(), camera)

    # Check ray collision against ground quad
    ground_hit_info = pr.get_ray_collision_quad(ray, g0, g1, g2, g3)

    if ground_hit_info.hit and ground_hit_info.distance < collision.distance:
        collision = ground_hit_info
        cursor_color = pr.GREEN
        hit_object_name = "Ground"

    # Check ray collision against test triangle
    tri_hit_info = pr.get_ray_collision_triangle(ray, ta, tb, tc)

    if tri_hit_info.hit and tri_hit_info.distance < collision.distance:
        collision = tri_hit_info
        cursor_color = pr.PURPLE
        hit_object_name = "Triangle"

        bary = raymath.vector3_barycenter(collision.point, ta, tb, tc)

    # Check ray collision against test sphere
    sphere_hit_info = pr.get_ray_collision_sphere(ray, sp, sr)

    if sphere_hit_info.hit and sphere_hit_info.distance < collision.distance:
        collision = sphere_hit_info
        cursor_color = pr.ORANGE
        hit_object_name = "Sphere"

    # Check ray collision against bounding box first, before trying the full ray-mesh test
    box_hit_info = pr.get_ray_collision_box(ray, tower_bbox)

    if box_hit_info.hit and box_hit_info.distance < collision.distance:
        collision = box_hit_info
        cursor_color = pr.ORANGE
        hit_object_name = "Box"

        # Check ray collision against model meshes
        mesh_hit_info = pr.RayCollision()
        for mesh in tower.meshes:
            # NOTE: We consider the model.transform for the collision check but
            # it can be checked against any transform Matrix, used when checking against same
            # model drawn multiple times with multiple transforms
            mesh_hit_info = pr.get_ray_collision_mesh(ray, mesh, tower.transform)
            if mesh_hit_info.hit:
                break  # Stop once one mesh collision is detected, the colliding mesh is m

        if mesh_hit_info.hit:
            collision = mesh_hit_info
            cursor_color = pr.ORANGE
            hit_object_name = "Mesh"

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    # Draw the tower
    # WARNING: If scale is different than 1.0, not considered by get_ray_collision_mesh()
    pr.draw_model(tower, tower_pos, 1.0, pr.WHITE)

    # Draw the test triangle
    pr.draw_line_3d(ta, tb, pr.PURPLE)
    pr.draw_line_3d(tb, tc, pr.PURPLE)
    pr.draw_line_3d(tc, ta, pr.PURPLE)

    # Draw the test sphere
    pr.draw_sphere_wires(sp, sr, 8, 8, pr.PURPLE)

    # Draw the mesh bbox if we hit it
    if box_hit_info.hit:
        pr.draw_bounding_box(tower_bbox, pr.LIME)

    # If we hit something, draw the cursor at the hit point
    if collision.hit:
        pr.draw_cube(collision.point, 0.3, 0.3, 0.3, cursor_color)
        pr.draw_cube_wires(collision.point, 0.3, 0.3, 0.3, pr.RED)

        normal_end = collision.point + collision.normal
        pr.draw_line_3d(collision.point, normal_end, pr.RED)

    pr.draw_ray(ray, pr.MAROON)

    pr.draw_grid(10, 10.0)

    pr.end_mode_3d()

    # Draw some debug GUI text
    pr.draw_text(f"Hit Object: {hit_object_name}", 10, 50, 10, pr.BLACK)

    if collision.hit:
        ypos = 70
        p, n = collision.point, collision.normal

        pr.draw_text(f"Distance: {collision.distance:3.2f}", 10, ypos, 10, pr.BLACK)
        pr.draw_text(f"Hit Pos: {p.x:3.2f} {p.y:3.2f} {p.z:3.2f}", 10, ypos + 15, 10, pr.BLACK)
        pr.draw_text(f"Hit Norm: {n.x:3.2f} {n.y:3.2f} {n.z:3.2f}", 10, ypos + 30, 10, pr.BLACK)

        if tri_hit_info.hit and hit_object_name == "Triangle":
            pr.draw_text(f"Barycenter: {bary.x:3.2f} {bary.y:3.2f} {bary.z:3.2f}", 10, ypos + 45, 10, pr.BLACK)

    pr.draw_text("Right click mouse to toggle camera controls", 10, 430, 10, pr.GRAY)

    pr.draw_text("(c) Turret 3D model by Alberto Cano", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
