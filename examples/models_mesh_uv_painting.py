"""raylib [models] example - mesh uv painting

Ported from raylib/examples/models/models_mesh_uv_painting.c (original by PanicTitan, zlib license).

Painting directly onto a mesh's texture: a ray is cast from the mouse into the scene, the hit
triangle is found, and the hit point is converted into UV space using barycentric interpolation
so a brush stroke can be drawn on the texture.
"""
import numpy as np

import praylib as pr
from praylib import gui
from praylib import raymath as rm

CANVAS_SIZE = 512
TOOL_PAINT, TOOL_PICKER = 0, 1
SHAPE_SPHERE, SHAPE_CUBE, SHAPE_CYLINDER, SHAPE_TORUS = 0, 1, 2, 3

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - mesh uv painting")

camera = pr.Camera3D(
    position=(0.0, 3.5, 6.5),
    target=(0.0, 0.0, 0.0),
    up=(0.0, 1.0, 0.0),
    fovy=45.0,
    projection=pr.CAMERA_PERSPECTIVE,
)

# CPU-side canvas plus the GPU texture it gets pushed to after every stroke
canvas_image = pr.gen_image_color(CANVAS_SIZE, CANVAS_SIZE, pr.RAYWHITE)
canvas_texture = pr.load_texture_from_image(canvas_image)
pr.set_texture_filter(canvas_texture, pr.TEXTURE_FILTER_BILINEAR)

model = None
model_bbox = None
current_shape = SHAPE_SPHERE


def change_shape(new_shape):
    """Unloads the current model and builds a new primitive shape in its place, sharing the
    same canvas texture, and recomputes the transformed bounding box used for ray testing"""
    global model, model_bbox, current_shape

    if model is not None:
        pr.unload_model(model)  # (keeps the textures of its materials)

    if new_shape == SHAPE_CUBE:
        mesh = pr.gen_mesh_cube(2.2, 2.2, 2.2)
    elif new_shape == SHAPE_CYLINDER:
        mesh = pr.gen_mesh_cylinder(1.2, 2.5, 24)
    elif new_shape == SHAPE_TORUS:
        mesh = pr.gen_mesh_torus(0.6, 1.6, 24, 36)
    else:
        mesh = pr.gen_mesh_sphere(1.5, 32, 32)

    model = pr.load_model_from_mesh(mesh)

    # GenMeshCylinder builds upward from y = 0; shift it down to center on the origin
    if new_shape == SHAPE_CYLINDER:
        model.transform = rm.matrix_translate(0.0, -1.25, 0.0)

    model.materials[0].maps[pr.MATERIAL_MAP_DIFFUSE].texture = canvas_texture

    box = pr.get_mesh_bounding_box(model.meshes[0])
    model_bbox = pr.BoundingBox(min=rm.vector3_transform(box.min, model.transform),
                                max=rm.vector3_transform(box.max, model.transform))

    current_shape = new_shape


def get_mesh_hit_uv(ray, model, bbox):
    """Raycasts against the model's mesh triangles and returns the UV coordinate of the
    closest hit (None: no hit), interpolated from the hit triangle's vertices with
    barycentric weights. All triangles at once with numpy (Moller-Trumbore, as raylib's
    GetRayCollisionTriangle)"""
    if not pr.get_ray_collision_box(ray, bbox).hit:
        return None  # Fast reject

    mesh = model.meshes[0]
    if mesh.indices is not None:
        tris = mesh.indices.astype(np.int64)
    else:
        tris = np.arange(mesh.vertex_count).reshape(-1, 3)

    transform = np.array(tuple(model.transform), dtype=np.float32).reshape(4, 4)
    vertices = mesh.vertices @ transform[:3, :3].T + transform[:3, 3]
    a, b, c = vertices[tris[:, 0]], vertices[tris[:, 1]], vertices[tris[:, 2]]

    origin = np.array(tuple(ray.position), dtype=np.float32)
    direction = np.array(tuple(ray.direction), dtype=np.float32)
    edge1, edge2 = b - a, c - a
    p = np.cross(direction, edge2)
    det = np.einsum("ij,ij->i", edge1, p)
    with np.errstate(divide="ignore", invalid="ignore"):
        inv_det = 1.0 / det
        tv = origin - a
        u = np.einsum("ij,ij->i", tv, p) * inv_det
        q = np.cross(tv, edge1)
        v = (q @ direction) * inv_det
        t = np.einsum("ij,ij->i", edge2, q) * inv_det
        hit = (np.abs(det) > 1e-6) & (u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
    if not hit.any():
        return None

    closest = np.flatnonzero(hit)[np.argmin(t[hit])]
    weights = np.array([1.0 - u[closest] - v[closest], u[closest], v[closest]], dtype=np.float32)
    hit_uv = weights @ mesh.texcoords[tris[closest]]

    # Wrap into [0, 1] in case of minor floating point drift at UV seams
    hit_uv -= np.floor(hit_uv)
    return float(hit_uv[0]), float(hit_uv[1])


change_shape(SHAPE_SPHERE)

current_tool = TOOL_PAINT
active_color = pr.RED
brush_radius = 12
last_hit_uv = (0.0, 0.0)
has_last_hit = False

palette = [pr.RED, pr.ORANGE, pr.GOLD, pr.LIME, pr.SKYBLUE, pr.PURPLE, pr.DARKGRAY, pr.WHITE]
ui_panel_rec = pr.Rectangle(10.0, 10.0, 230.0, 490.0)

pr.set_target_fps(60)


def update_canvas():
    pr.update_texture(canvas_texture, pr.load_image_colors(canvas_image))


def paint(mouse_pos):
    global last_hit_uv, has_last_hit, active_color, current_tool

    ray = pr.get_screen_to_world_ray(mouse_pos, camera)
    hit_uv = get_mesh_hit_uv(ray, model, model_bbox)
    if hit_uv is None:
        has_last_hit = False
        return

    px = int(hit_uv[0] * CANVAS_SIZE)
    py = int(hit_uv[1] * CANVAS_SIZE)

    if current_tool == TOOL_PAINT:
        # Stroke from the last hit to this one, guarding against jumps across a UV seam
        if has_last_hit and abs(hit_uv[0] - last_hit_uv[0]) < 0.25 and abs(hit_uv[1] - last_hit_uv[1]) < 0.25:
            last_px = int(last_hit_uv[0] * CANVAS_SIZE)
            last_py = int(last_hit_uv[1] * CANVAS_SIZE)
            dist = rm.vector2_distance((last_px, last_py), (px, py))
            steps = int(dist / 2.0) + 1

            for i in range(steps + 1):
                t = i / steps
                pr.image_draw_circle(canvas_image, int(rm.lerp(last_px, px, t)), int(rm.lerp(last_py, py, t)),
                                     brush_radius, active_color)
        else:
            pr.image_draw_circle(canvas_image, px, py, brush_radius, active_color)

        update_canvas()
        last_hit_uv = hit_uv
        has_last_hit = True
    else:
        active_color = pr.get_image_color(canvas_image, px, py)
        current_tool = TOOL_PAINT
        has_last_hit = False


def frame(dt):
    global has_last_hit, current_tool, active_color, brush_radius

    # Update
    mouse_pos = pr.get_mouse_position()
    is_mouse_over_ui = pr.check_collision_point_rec(mouse_pos, ui_panel_rec)

    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_RIGHT):
        pr.update_camera(camera, pr.CAMERA_THIRD_PERSON)

    if not is_mouse_over_ui and pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
        paint(mouse_pos)
    else:
        has_last_hit = False

    # Draw
    pr.begin_drawing()
    pr.clear_background((30, 32, 40, 255))

    pr.begin_mode_3d(camera)
    pr.draw_model(model, (0.0, 0.0, 0.0), 1.0, pr.WHITE)
    pr.draw_grid(10, 1.0)
    pr.end_mode_3d()

    # Side panel
    pr.draw_rectangle_rec(ui_panel_rec, pr.fade(pr.BLACK, 0.8))
    pr.draw_rectangle_lines_ex(ui_panel_rec, 2.0, pr.DARKGRAY)
    pr.draw_text("MESH UV PAINTER", 25, 22, 20, pr.GOLD)

    # Tool selection toggles
    if gui.toggle((25, 55, 95, 32), "PAINT", current_tool == TOOL_PAINT)[0]:
        current_tool = TOOL_PAINT
    if gui.toggle((125, 55, 95, 32), "PICKER", current_tool == TOOL_PICKER)[0]:
        current_tool = TOOL_PICKER

    # Shape selection toggles
    pr.draw_text("Mesh Shape:", 25, 100, 10, pr.LIGHTGRAY)
    shape_toggles = [
        ((25, 120, 95, 28), "SPHERE", SHAPE_SPHERE),
        ((125, 120, 95, 28), "CUBE", SHAPE_CUBE),
        ((25, 153, 95, 28), "CYLINDER", SHAPE_CYLINDER),
        ((125, 153, 95, 28), "TORUS", SHAPE_TORUS),
    ]
    for rec, text, shape in shape_toggles:
        if gui.toggle(rec, text, current_shape == shape)[0]:
            change_shape(shape)

    # Color display
    pr.draw_text("Active Color:", 25, 195, 10, pr.LIGHTGRAY)
    pr.draw_rectangle(125, 193, 95, 20, active_color)
    pr.draw_rectangle_lines(125, 193, 95, 20, pr.WHITE)

    # Color swatches
    pr.draw_text("Palette Swatches:", 25, 225, 10, pr.LIGHTGRAY)
    for i, color in enumerate(palette):
        swatch_rec = pr.Rectangle(25.0 + (i % 4) * 48, 245.0 + (i // 4) * 45, 40.0, 38.0)
        pr.draw_rectangle_rec(swatch_rec, color)
        pr.draw_rectangle_lines_ex(swatch_rec, 1.0, pr.WHITE)
        if pr.check_collision_point_rec(mouse_pos, swatch_rec) and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
            active_color = color

    # Brush size buttons
    pr.draw_text(f"Brush Size: {brush_radius}px", 25, 345, 10, pr.LIGHTGRAY)
    if gui.button((25, 365, 95, 30), "SIZE -") and brush_radius > 2:
        brush_radius -= 2
    if gui.button((125, 365, 95, 30), "SIZE +") and brush_radius < 64:
        brush_radius += 2

    # Canvas action buttons
    if gui.button((25, 410, 95, 30), "CLEAR"):
        pr.image_clear_background(canvas_image, pr.RAYWHITE)
        update_canvas()
    if gui.button((125, 410, 95, 30), "FILL"):
        pr.image_clear_background(canvas_image, active_color)
        update_canvas()

    pr.draw_text("Left click: paint / pick color   |   Right drag: orbit camera", 260, SCREEN_HEIGHT - 25, 10, pr.RAYWHITE)
    pr.draw_fps(SCREEN_WIDTH - 90, 15)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
