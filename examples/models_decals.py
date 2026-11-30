"""raylib [models] example - decals

Ported from raylib/examples/models/models_decals.c
(original by JP Mortiboys and Ramon Santamaria, based on previous work by @mrdoob, zlib license).
"""
from pathlib import Path

import numpy as np

import praylib as pr
from praylib import raymath as rm

RESOURCES = Path(__file__).parent / "resources" / "models"
MAX_DECALS = 256
FLT_MAX = 3.402823466e38

# The 6 clipping planes of the decal box: (axis, direction)
PLANES = [(0, 1.0), (0, -1.0), (1, 1.0), (1, -1.0), (2, 1.0), (2, -1.0)]


def as_array(matrix):
    """A Matrix as a numpy (4, 4) array (rows, columns)"""
    return np.array(tuple(matrix), dtype=np.float32).reshape(4, 4)


def transform(vertices, matrix):
    """Vector3Transform of all the (n, 3) vertices"""
    m = as_array(matrix)
    return vertices @ m[:3, :3].T + m[:3, 3]


def mesh_triangles(mesh):
    """The (triangles, 3 vertices, xyz) array of a mesh, indexed or not"""
    if mesh.indices is None:
        return mesh.vertices[:3 * mesh.triangle_count].reshape(-1, 3, 3)
    return mesh.vertices[mesh.indices.astype(np.int64)]


def clip_segment(v0, v1, axis, direction, s):
    """Clip segments v0 -> v1 (arrays (n, 3)) at the plane dot(v, p) = s"""
    d0 = v0[:, axis] * direction - s
    d1 = v1[:, axis] * direction - s
    t = d0 / (d0 - d1)
    return v0 + (v1 - v0) * t[:, None]


def rotate_first(triangles, first):
    """The triangles with their vertices rotated (same winding) to start at vertex `first`"""
    order = (first[:, None] + np.arange(3)) % 3
    return np.take_along_axis(triangles, order[:, :, None], axis=1)


def clip_triangles(triangles, axis, direction, s):
    """Clip all triangles against one face of the decal box (numpy: all at once)"""
    out = (triangles[:, :, axis] * direction - s) > 0
    total = out.sum(axis=1)
    result = [triangles[total == 0]]  # The entire face lies inside of the plane, no clipping needed

    # One vertex lies outside of the plane: the quad that is left, as 2 triangles
    a, b, c = rotate_first(triangles[total == 1], np.argmax(out[total == 1], axis=1)).transpose(1, 0, 2)
    ab, ac = clip_segment(a, b, axis, direction, s), clip_segment(a, c, axis, direction, s)
    result += [np.stack([b, c, ab], axis=1), np.stack([ac, ab, c], axis=1)]

    # Two vertices lie outside of the plane: the corner near the vertex inside
    a, b, c = rotate_first(triangles[total == 2], np.argmin(out[total == 2], axis=1)).transpose(1, 0, 2)
    result.append(np.stack([a, clip_segment(a, b, axis, direction, s), clip_segment(a, c, axis, direction, s)], axis=1))

    # (all 3 outside: the triangle is discarded)
    return np.concatenate(result)


def build_mesh(vertices, uvs):
    """Build a Mesh from the vertices (n, 3) and texcoords (n, 2) (not indexed)"""
    out_mesh = pr.Mesh()
    out_mesh.vertices = vertices  # (also sets vertex_count, triangle_count)
    out_mesh.texcoords = uvs
    pr.upload_mesh(out_mesh, False)
    return out_mesh


def gen_mesh_decal(target, projection, decal_size, decal_offset):
    """Generate mesh decals for provided model (None: nothing to add)"""
    # First pass, just get any triangle inside the bounding box (for each mesh of the model),
    # transformed to projection space
    triangles = np.concatenate([mesh_triangles(mesh) for mesh in target.meshes])
    triangles = transform(triangles.reshape(-1, 3), projection).reshape(-1, 3, 3)
    inside = ((np.abs(triangles[:, :, 0]) < decal_size) | (np.abs(triangles[:, :, 1]) <= decal_size)
              | (np.abs(triangles[:, :, 2]) <= decal_size))
    triangles = triangles[inside.any(axis=1)]

    # Clipping time! We need to clip against all 6 directions
    for axis, direction in PLANES:
        triangles = clip_triangles(triangles, axis, direction, 0.5 * decal_size)

    if len(triangles) == 0:
        return None  # Nothing to add

    # Now we just need to re-transform the vertices
    vertices = triangles.reshape(-1, 3).copy()

    # Calculate the UVs based on the projected coords
    # They are clipped to (-decalSize .. decalSize) and we want them (0..1)
    uvs = vertices[:, :2] / decal_size + 0.5

    # Tiny nudge in the normal direction so it renders properly over the mesh
    vertices[:, 2] -= decal_offset

    # From projection space to world space
    vertices = transform(vertices, rm.matrix_invert(projection))

    # Decal model data ready, create the mesh and return it
    return build_mesh(vertices, uvs)


def gui_button(rec, label):
    """Button UI element"""
    bg_color = pr.GRAY
    pressed = False

    if pr.check_collision_point_rec(pr.get_mouse_position(), rec):
        bg_color = pr.LIGHTGRAY
        if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
            pressed = True

    pr.draw_rectangle_rec(rec, bg_color)
    pr.draw_rectangle_lines_ex(rec, 2.0, pr.DARKGRAY)

    font_size = 10
    text_width = pr.measure_text(label, font_size)
    pr.draw_text(label, int(rec[0] + rec[2] * 0.5 - text_width * 0.5), int(rec[1] + rec[3] * 0.5 - font_size * 0.5),
                 font_size, pr.DARKGRAY)

    return pressed


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - decals")

# Define the camera to look into our 3d world
camera = pr.Camera3D(
    position=(5.0, 5.0, 5.0),     # Camera position
    target=(0.0, 1.0, 0.0),       # Camera looking at point
    up=(0.0, 1.6, 0.0),           # Camera up vector (rotation towards target)
    fovy=45.0,                    # Camera field-of-view Y
    projection=pr.CAMERA_PERSPECTIVE,
)

# Load character model
model = pr.load_model(str(RESOURCES / "models/obj/character.obj"))

# Apply character skin
model_texture = pr.load_texture(str(RESOURCES / "models/obj/character_diffuse.png"))
pr.set_texture_filter(model_texture, pr.TEXTURE_FILTER_BILINEAR)
model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = model_texture

model_bbox = pr.get_mesh_bounding_box(model.meshes[0])  # Get mesh bounding box

camera.target = rm.vector3_lerp(model_bbox.min, model_bbox.max, 0.5)

model_size = min(abs(model_bbox.max.x - model_bbox.min.x), abs(model_bbox.max.y - model_bbox.min.y),
                 abs(model_bbox.max.z - model_bbox.min.z))

camera.position = (0.0, model_bbox.max.y * 1.2, model_size * 3.0)

decal_size = model_size * 0.25
decal_offset = 0.01

placement_cube = pr.load_model_from_mesh(pr.gen_mesh_cube(decal_size, decal_size, decal_size))
placement_cube.materials[0].maps[0].color = pr.LIME

decal_material = pr.load_material_default()
decal_material.maps[0].color = pr.YELLOW

decal_image = pr.load_image(str(RESOURCES / "raylib_logo.png"))
pr.image_resize_nn(decal_image, decal_image.width // 4, decal_image.height // 4)
decal_texture = pr.load_texture_from_image(decal_image)
pr.unload_image(decal_image)

pr.set_texture_filter(decal_texture, pr.TEXTURE_FILTER_BILINEAR)
decal_material.maps[pr.MATERIAL_MAP_DIFFUSE].texture = decal_texture
decal_material.maps[pr.MATERIAL_MAP_DIFFUSE].color = pr.RAYWHITE

show_model = True
decal_models = []

pr.set_target_fps(60)


def frame(dt):
    global show_model

    # Update
    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
        pr.update_camera(camera, pr.CAMERA_THIRD_PERSON)

    # Display information about closest hit
    collision = pr.RayCollision(hit=False, distance=FLT_MAX)

    # Get mouse ray
    ray = pr.get_screen_to_world_ray(pr.get_mouse_position(), camera)

    # Check ray collision against bounding box first, before trying the full ray-mesh test
    box_hit_info = pr.get_ray_collision_box(ray, model_bbox)

    if box_hit_info.hit and len(decal_models) < MAX_DECALS:
        # Check ray collision against model meshes
        for mesh in model.meshes:
            # NOTE: We consider the model.transform for the collision check but
            # it can be checked against any transform Matrix, used when checking against same
            # model drawn multiple times with multiple transforms
            mesh_hit_info = pr.get_ray_collision_mesh(ray, mesh, model.transform)
            # Save the closest hit mesh
            if mesh_hit_info.hit and (not collision.hit or collision.distance > mesh_hit_info.distance):
                collision = mesh_hit_info

    # Add decal to mesh on hit point
    if collision.hit and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and len(decal_models) < MAX_DECALS:
        # Create the transformation to project the decal
        origin = collision.point + collision.normal * 1.0
        splat = rm.matrix_look_at(collision.point, origin, (0.0, 1.0, 0.0))

        # Spin the placement around a bit
        splat = rm.matrix_multiply(splat, rm.matrix_rotate_z(pr.DEG2RAD * pr.get_random_value(-180, 180)))

        decal_mesh = gen_mesh_decal(model, splat, decal_size, decal_offset)

        if decal_mesh is not None:
            decal_model = pr.load_model_from_mesh(decal_mesh)
            decal_map = decal_model.materials[0].maps[0]
            decal_map.texture = decal_material.maps[0].texture
            decal_map.color = decal_material.maps[0].color
            decal_models.append(decal_model)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    # Draw the model at the origin and default scale
    if show_model:
        pr.draw_model(model, (0.0, 0.0, 0.0), 1.0, pr.WHITE)

    # Draw the decal models
    for decal_model in decal_models:
        pr.draw_model(decal_model, (0.0, 0.0, 0.0), 1.0, pr.WHITE)

    # If we hit the mesh, draw the box for the decal
    if collision.hit:
        origin = collision.point + collision.normal * 1.0
        splat = rm.matrix_look_at(collision.point, origin, (0.0, 1.0, 0.0))
        placement_cube.transform = rm.matrix_invert(splat)
        pr.draw_model(placement_cube, (0.0, 0.0, 0.0), 1.0, pr.fade(pr.WHITE, 0.5))

    pr.draw_grid(10, 10.0)
    pr.end_mode_3d()

    y_pos = 10
    x0 = pr.get_screen_width() - 300
    x1 = x0 + 100
    x2 = x1 + 100

    pr.draw_text("Vertices", x1, y_pos, 10, pr.LIME)
    pr.draw_text("Triangles", x2, y_pos, 10, pr.LIME)
    y_pos += 15

    vertex_count = sum(mesh.vertex_count for mesh in model.meshes)
    triangle_count = sum(mesh.triangle_count for mesh in model.meshes)

    pr.draw_text("Main model", x0, y_pos, 10, pr.LIME)
    pr.draw_text(f"{vertex_count}", x1, y_pos, 10, pr.LIME)
    pr.draw_text(f"{triangle_count}", x2, y_pos, 10, pr.LIME)
    y_pos += 15

    for i, decal_model in enumerate(decal_models):
        mesh = decal_model.meshes[0]
        if i == 20:
            pr.draw_text("...", x0, y_pos, 10, pr.LIME)
            y_pos += 15

        if i < 20:
            pr.draw_text(f"Decal #{i + 1}", x0, y_pos, 10, pr.LIME)
            pr.draw_text(f"{mesh.vertex_count}", x1, y_pos, 10, pr.LIME)
            pr.draw_text(f"{mesh.triangle_count}", x2, y_pos, 10, pr.LIME)
            y_pos += 15

        vertex_count += mesh.vertex_count
        triangle_count += mesh.triangle_count

    pr.draw_text("TOTAL", x0, y_pos, 10, pr.LIME)
    pr.draw_text(f"{vertex_count}", x1, y_pos, 10, pr.LIME)
    pr.draw_text(f"{triangle_count}", x2, y_pos, 10, pr.LIME)

    pr.draw_text("Hold RMB to move camera", 10, 430, 10, pr.GRAY)
    pr.draw_text("(c) Character model and texture from kenney.nl", SCREEN_WIDTH - 260, SCREEN_HEIGHT - 20, 10, pr.GRAY)

    # UI elements
    if gui_button((10, SCREEN_HEIGHT - 100.0, 100, 60), "Hide Model" if show_model else "Show Model"):
        show_model = not show_model

    if gui_button((10 + 110, SCREEN_HEIGHT - 100.0, 100, 60), "Clear Decals"):
        # Clear decals, unload all decal models
        for decal_model in decal_models:
            pr.unload_model(decal_model)
        decal_models.clear()

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
