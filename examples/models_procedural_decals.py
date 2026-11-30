"""raylib [models] example - procedural decals

Ported from raylib/examples/models/models_procedural_decals.c (original by PanicTitan, zlib license).

Projecting decals onto a 3D mesh surface by transforming the mesh's own triangles into the
decal's local space and clipping them against a box, using only procedurally generated
geometry and textures (no external resource files). The same clip-space decal projection
idea as models_decals (in turn based on three.js' DecalGeometry).
"""
import numpy as np

import praylib as pr
from praylib import gui
from praylib import raymath as rm

MAX_DECALS = 256

# The 6 faces of the decal box: (axis, direction)
PLANES = [(0, 1.0), (0, -1.0), (1, 1.0), (1, -1.0), (2, 1.0), (2, -1.0)]


def transform(vertices, matrix):
    """Vector3Transform of all the (n, 3) vertices"""
    m = np.array(tuple(matrix), dtype=np.float32).reshape(4, 4)
    return vertices @ m[:3, :3].T + m[:3, 3]


def mesh_triangles(mesh):
    """The (triangles, 3 vertices, xyz) array of a mesh, indexed or not"""
    if mesh.indices is None:
        return mesh.vertices[:3 * mesh.triangle_count].reshape(-1, 3, 3)
    return mesh.vertices[mesh.indices.astype(np.int64)]


def clip_segment(v0, v1, axis, direction, s):
    """Clips the segments [v0, v1] (arrays (n, 3)) against the plane dot(v, p) = s"""
    d0 = v0[:, axis] * direction - s
    d1 = v1[:, axis] * direction - s
    t = d0 / (d0 - d1)
    return v0 + (v1 - v0) * t[:, None]


def rotate_first(triangles, first):
    """The triangles with their vertices rotated (same winding) to start at vertex `first`"""
    order = (first[:, None] + np.arange(3)) % 3
    return np.take_along_axis(triangles, order[:, :, None], axis=1)


def clip_triangles(triangles, axis, direction, s):
    """Clips all triangles against one face of the decal box (numpy: all at once)"""
    out = (triangles[:, :, axis] * direction - s) > 0
    total = out.sum(axis=1)
    result = [triangles[total == 0]]  # Whole triangle is inside this face, keep it as-is

    # One corner is outside; clip it off, turning the triangle into a quad
    a, b, c = rotate_first(triangles[total == 1], np.argmax(out[total == 1], axis=1)).transpose(1, 0, 2)
    ab, ac = clip_segment(a, b, axis, direction, s), clip_segment(a, c, axis, direction, s)
    result += [np.stack([b, c, ab], axis=1), np.stack([ac, ab, c], axis=1)]

    # Two corners are outside; only the small corner near the surviving vertex remains
    a, b, c = rotate_first(triangles[total == 2], np.argmin(out[total == 2], axis=1)).transpose(1, 0, 2)
    result.append(np.stack([a, clip_segment(a, b, axis, direction, s), clip_segment(a, c, axis, direction, s)], axis=1))

    # (all 3 corners are outside this face: the triangle is fully clipped away)
    return np.concatenate(result)


def build_mesh(vertices, uvs):
    """Converts a triangle soup (vertices (n, 3), texcoords (n, 2)) into a standard uploaded raylib Mesh"""
    out_mesh = pr.Mesh()
    out_mesh.vertices = vertices  # (also sets vertex_count, triangle_count)
    out_mesh.texcoords = uvs
    pr.upload_mesh(out_mesh, False)
    return out_mesh


def gen_mesh_decal(model, projection, decal_size, decal_offset):
    """Builds a decal mesh (None: nothing to add): the model's triangles are transformed into
    the decal's local space (so the decal sits at the origin, facing +Z) and clipped against
    a decalSize-sided box. What's left after clipping becomes the decal's own small mesh,
    UV-mapped from its local coordinates"""
    # Gather triangles that land anywhere near the decal box; this is a loose, cheap
    # pre-filter meant to skip most of the model, the precise clip happens below
    triangles = np.concatenate([mesh_triangles(mesh) for mesh in model.meshes])
    triangles = transform(triangles.reshape(-1, 3), projection).reshape(-1, 3, 3)
    inside = ((np.abs(triangles[:, :, 0]) < decal_size) | (np.abs(triangles[:, :, 1]) <= decal_size)
              | (np.abs(triangles[:, :, 2]) <= decal_size))
    triangles = triangles[inside.any(axis=1)]

    # Clip the surviving triangles against each of the decal box's 6 faces in turn
    for axis, direction in PLANES:
        triangles = clip_triangles(triangles, axis, direction, 0.5 * decal_size)

    if len(triangles) == 0:
        return None

    vertices = triangles.reshape(-1, 3).copy()

    # Clipped coordinates run roughly (-decalSize/2 .. decalSize/2); remap to (0..1)
    uvs = vertices[:, :2] / decal_size + 0.5

    # Nudge slightly along the normal so the decal doesn't z-fight with the surface
    vertices[:, 2] -= decal_offset
    vertices = transform(vertices, rm.matrix_invert(projection))

    return build_mesh(vertices, uvs)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_MSAA_4X_HINT)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - procedural decals")

camera = pr.Camera3D(
    position=(0.0, 2.5, 5.0),
    target=(0.0, 0.0, 0.0),
    up=(0.0, 1.0, 0.0),
    fovy=45.0,
    projection=pr.CAMERA_PERSPECTIVE,
)

# Target model: a procedurally generated knot with a checkerboard skin
model = pr.load_model_from_mesh(pr.gen_mesh_torus(0.8, 1.8, 32, 64))

checker_image = pr.gen_image_checked(512, 512, 32, 32, pr.LIGHTGRAY, pr.GRAY)
model_texture = pr.load_texture_from_image(checker_image)
pr.unload_image(checker_image)
pr.set_texture_filter(model_texture, pr.TEXTURE_FILTER_BILINEAR)
model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = model_texture

model_bbox = pr.get_mesh_bounding_box(model.meshes[0])
camera.target = rm.vector3_lerp(model_bbox.min, model_bbox.max, 0.5)

model_size = min(abs(model_bbox.max.x - model_bbox.min.x), abs(model_bbox.max.y - model_bbox.min.y),
                 abs(model_bbox.max.z - model_bbox.min.z))

decal_size = model_size * 0.35
decal_offset = 0.01

# Translucent cube previewing where the next decal will land
placement_cube = pr.load_model_from_mesh(pr.gen_mesh_cube(decal_size, decal_size, decal_size))
placement_cube.materials[0].maps[0].color = pr.LIME

# Decal texture: a procedurally drawn target/bullseye, no image file needed
decal_image = pr.gen_image_color(128, 128, pr.BLANK)
pr.image_draw_circle(decal_image, 64, 64, 60, pr.RED)
pr.image_draw_circle(decal_image, 64, 64, 45, pr.WHITE)
pr.image_draw_circle(decal_image, 64, 64, 30, pr.RED)
pr.image_draw_circle(decal_image, 64, 64, 15, pr.YELLOW)

decal_texture = pr.load_texture_from_image(decal_image)
pr.unload_image(decal_image)
pr.set_texture_filter(decal_texture, pr.TEXTURE_FILTER_BILINEAR)

decal_material = pr.load_material_default()
decal_material.maps[pr.MATERIAL_MAP_DIFFUSE].texture = decal_texture
decal_material.maps[pr.MATERIAL_MAP_DIFFUSE].color = pr.RAYWHITE

show_model = True
decals = []

pr.set_target_fps(60)


def frame(dt):
    global show_model

    # Update
    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
        pr.update_camera(camera, pr.CAMERA_THIRD_PERSON)

    # Cast a ray from the mouse and keep the closest point it hits on the model
    ray = pr.get_screen_to_world_ray(pr.get_mouse_position(), camera)
    collision = pr.RayCollision()

    if pr.get_ray_collision_box(ray, model_bbox).hit and len(decals) < MAX_DECALS:
        for mesh in model.meshes:
            mesh_hit = pr.get_ray_collision_mesh(ray, mesh, model.transform)
            if mesh_hit.hit and (not collision.hit or mesh_hit.distance < collision.distance):
                collision = mesh_hit

    # Project a new decal at the hit point, facing along the surface normal
    if collision.hit and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and len(decals) < MAX_DECALS:
        look_target = collision.point + collision.normal
        splat = rm.matrix_look_at(collision.point, look_target, (0.0, 1.0, 0.0))
        splat = rm.matrix_multiply(splat, rm.matrix_rotate_z(pr.DEG2RAD * pr.get_random_value(-180, 180)))

        decal_mesh = gen_mesh_decal(model, splat, decal_size, decal_offset)

        if decal_mesh is not None:
            decal = pr.load_model_from_mesh(decal_mesh)
            decal_map = decal.materials[0].maps[0]
            decal_map.texture = decal_material.maps[0].texture
            decal_map.color = decal_material.maps[0].color
            decals.append(decal)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    if show_model:
        pr.draw_model(model, (0.0, 0.0, 0.0), 1.0, pr.WHITE)

    for decal in decals:
        pr.draw_model(decal, (0.0, 0.0, 0.0), 1.0, pr.WHITE)

    # Preview cube at the surface point currently under the mouse
    if collision.hit:
        look_target = collision.point + collision.normal
        splat = rm.matrix_look_at(collision.point, look_target, (0.0, 1.0, 0.0))
        placement_cube.transform = rm.matrix_invert(splat)
        pr.draw_model(placement_cube, (0.0, 0.0, 0.0), 1.0, pr.fade(pr.WHITE, 0.5))

    pr.draw_grid(10, 1.0)

    pr.end_mode_3d()

    # Vertex/triangle counts: base model vs total once decal geometry is added
    base_vertices = sum(mesh.vertex_count for mesh in model.meshes)
    base_triangles = sum(mesh.triangle_count for mesh in model.meshes)

    total_vertices = base_vertices + sum(decal.meshes[0].vertex_count for decal in decals)
    total_triangles = base_triangles + sum(decal.meshes[0].triangle_count for decal in decals)

    stat_x = SCREEN_WIDTH - 280
    pr.draw_text("Vertices", stat_x + 90, 10, 10, pr.LIME)
    pr.draw_text("Triangles", stat_x + 180, 10, 10, pr.LIME)
    pr.draw_text("Base Model", stat_x, 25, 10, pr.LIME)
    pr.draw_text(f"{base_vertices}", stat_x + 90, 25, 10, pr.LIME)
    pr.draw_text(f"{base_triangles}", stat_x + 180, 25, 10, pr.LIME)
    pr.draw_text("TOTAL", stat_x, 40, 10, pr.LIME)
    pr.draw_text(f"{total_vertices}", stat_x + 90, 40, 10, pr.LIME)
    pr.draw_text(f"{total_triangles}", stat_x + 180, 40, 10, pr.LIME)

    if gui.button((10, SCREEN_HEIGHT - 80.0, 100, 40), "Hide Model" if show_model else "Show Model"):
        show_model = not show_model

    if gui.button((120, SCREEN_HEIGHT - 80.0, 100, 40), "Clear Decals"):
        for decal in decals:
            pr.unload_model(decal)
        decals.clear()

    pr.draw_text("Left click: place decal   |   Right drag: orbit camera", 10, SCREEN_HEIGHT - 25, 10, pr.DARKGRAY)
    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
