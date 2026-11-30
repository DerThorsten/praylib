"""raylib [shapes] example - outlines testbed

Ported from raylib/examples/shapes/shapes_outlines_testbed.c (original by Matthew Roush (@MatthewRoush), zlib license).
"""
import math

import praylib as pr
from praylib import gui
from praylib import raymath as rm

COLOR_FILLED = pr.DARKBLUE
COLOR_OUTLINE = pr.YELLOW

SHAPE_SPACING = 14.0
SHAPE_SIZE = 46.0
BOX_SPACING = 10.0

MOUSE_CAMERA_ZOOM_SPEED = 0.3
KEYBOARD_CAMERA_MOVE_SPEED = 10.0
KEYBOARD_CAMERA_ZOOM_SPEED = 0.1

CAMERA_ZOOM_MIN = 0.1
CAMERA_ZOOM_MAX = 1000.0

# The shapes are ordered according to their order here, left to right
(ORDER_RECTANGLE, ORDER_RECTANGLE_ROUNDED, ORDER_CIRCLE, ORDER_ELLIPSE,
 ORDER_CIRCLE_SECTOR, ORDER_RING, ORDER_TRIANGLE, ORDER_POLYGON, COUNT_SHAPES) = range(9)

# The line style groups are ordered according to their order here, top to bottom
ORDER_LINES, ORDER_LINES_EX_WORLD, ORDER_LINES_EX_SCREEN = range(3)

BOX_WIDTH = SHAPE_SIZE * COUNT_SHAPES + SHAPE_SPACING * (COUNT_SHAPES - 1) + BOX_SPACING * 2.0
BOX_HEIGHT = SHAPE_SIZE + BOX_SPACING * 2.0

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - outlines testbed")

camera = pr.Camera2D(zoom=1)

# User configurable options while running the program.
options = {
    "line_opacity": 130.0,
    "line_thickness": 4.0,
    "rectangle_roundness": 0.4,
    "rectangle_segments": 9.0,
    "ellipse_radius_y": 0.5,
    "circle_start_angle": 20.0,
    "circle_end_angle": 270.0,
    "circle_segments": 36.0,
    "ring_inner_radius_scale": 0.3,
    "polygon_sides": 6.0,
}

# The option sliders: (option, label, value format, min, max)
SLIDERS = [
    ("line_opacity", "Line Opacity", "d", 0, 255),
    ("line_thickness", "Thickness", ".2f", -20.0, 40.0),
    ("rectangle_roundness", "Rect Roundness", ".2f", -1.0, 2.0),
    ("rectangle_segments", "Rect Segments", "d", -1, 100),
    ("ellipse_radius_y", "Ellipse Radius Y", ".2f", 0.0, 1.25),
    ("circle_start_angle", "Start Angle", ".2f", -360.0, 360.0),
    ("circle_end_angle", "End Angle", ".2f", -360.0, 360.0),
    ("circle_segments", "Circle Segments", "d", -1, 100),
    ("ring_inner_radius_scale", "Ring Radius", ".2f", -1.0, 2.0),
    ("polygon_sides", "Poly Sides", "d", -1, 100),
]

disable_mouse_control = False

OPTIONS_BACKGROUND = pr.Rectangle(510, 0, 290, 450)

ZOOM_POINT = pr.Vector2((SCREEN_WIDTH - OPTIONS_BACKGROUND.width) / 2.0, SCREEN_HEIGHT / 2.0)

gui.set_style(gui.LABEL, gui.TEXT_COLOR_NORMAL, pr.color_to_int(pr.WHITE))

pr.set_target_fps(60)


def zoom_camera(zoom):
    """Set the camera zoom, keeping the world point under ZOOM_POINT in place"""
    prev_world_zoom_point = pr.get_screen_to_world_2d(ZOOM_POINT, camera)
    camera.zoom = rm.clamp(zoom, CAMERA_ZOOM_MIN, CAMERA_ZOOM_MAX)
    world_zoom_point = pr.get_screen_to_world_2d(ZOOM_POINT, camera)
    camera.target = camera.target + (prev_world_zoom_point - world_zoom_point)


def draw_shapes_row(order, outline, thickness):
    """One row of shapes: filled, then outlined with Draw*Lines() (thickness None) or Draw*LinesEx()"""
    o = options
    color_outline = pr.Color(COLOR_OUTLINE.r, COLOR_OUTLINE.g, COLOR_OUTLINE.b, int(o["line_opacity"]))

    shape_offset = BOX_SPACING * 2.0
    shape_padding_x = SHAPE_SIZE + SHAPE_SPACING
    shape_padding_y = SHAPE_SIZE + SHAPE_SPACING + BOX_SPACING * 2.0

    radius_x = SHAPE_SIZE / 2.0
    radius_y = radius_x * o["ellipse_radius_y"]

    ring_outer_radius = SHAPE_SIZE / 2.0
    ring_inner_radius = ring_outer_radius * o["ring_inner_radius_scale"]

    roundness, rect_segments = o["rectangle_roundness"], int(o["rectangle_segments"])
    start_angle, end_angle = o["circle_start_angle"], o["circle_end_angle"]
    circle_segments, sides = int(o["circle_segments"]), int(o["polygon_sides"])
    ex = thickness is not None

    pos_y = shape_offset + shape_padding_y * order

    def pos_x(shape):
        return shape_offset + shape_padding_x * shape

    def center(shape):
        return pr.Vector2(pos_x(shape) + SHAPE_SIZE / 2.0, pos_y + SHAPE_SIZE / 2.0)

    # Rectangle
    rec = pr.Rectangle(pos_x(ORDER_RECTANGLE), pos_y, SHAPE_SIZE, SHAPE_SIZE)
    pr.draw_rectangle_rec(rec, COLOR_FILLED)
    if ex:
        pr.draw_rectangle_lines_ex(rec, thickness, color_outline)
    else:
        pr.draw_rectangle_lines(int(rec.x), int(rec.y), int(SHAPE_SIZE), int(SHAPE_SIZE), color_outline)

    # Rectangle Rounded
    rec = pr.Rectangle(pos_x(ORDER_RECTANGLE_ROUNDED), pos_y, SHAPE_SIZE, SHAPE_SIZE)
    pr.draw_rectangle_rounded(rec, roundness, rect_segments, COLOR_FILLED)
    if ex:
        pr.draw_rectangle_rounded_lines_ex(rec, roundness, rect_segments, thickness, color_outline)
    else:
        pr.draw_rectangle_rounded_lines(rec, roundness, rect_segments, color_outline)

    # Circle
    c = center(ORDER_CIRCLE)
    pr.draw_circle_v(c, radius_x, COLOR_FILLED)
    if ex:
        pr.draw_circle_lines_ex(c, radius_x, thickness, color_outline)
    else:
        pr.draw_circle_lines_v(c, radius_x, color_outline)

    # Ellipse
    c = center(ORDER_ELLIPSE)
    pr.draw_ellipse_v(c, radius_x, radius_y, COLOR_FILLED)
    if ex:
        pr.draw_ellipse_lines_ex(c, radius_x, radius_y, thickness, color_outline)
    else:
        pr.draw_ellipse_lines_v(c, radius_x, radius_y, color_outline)

    # Circle Sector
    c = center(ORDER_CIRCLE_SECTOR)
    pr.draw_circle_sector(c, radius_x, start_angle, end_angle, circle_segments, COLOR_FILLED)
    if ex:
        pr.draw_circle_sector_lines_ex(c, radius_x, start_angle, end_angle, circle_segments, thickness, color_outline)
    else:
        pr.draw_circle_sector_lines(c, radius_x, start_angle, end_angle, circle_segments, color_outline)

    # Ring
    c = center(ORDER_RING)
    pr.draw_ring(c, ring_inner_radius, ring_outer_radius, start_angle, end_angle, circle_segments, COLOR_FILLED)
    if ex:
        pr.draw_ring_lines_ex(c, ring_inner_radius, ring_outer_radius, start_angle, end_angle, circle_segments,
                              thickness, color_outline)
    else:
        pr.draw_ring_lines(c, ring_inner_radius, ring_outer_radius, start_angle, end_angle, circle_segments,
                           color_outline)

    # Triangle
    x = pos_x(ORDER_TRIANGLE)
    v0 = pr.Vector2(x + 0.0, pos_y + SHAPE_SIZE * 0.8)
    v1 = pr.Vector2(x + SHAPE_SIZE * 0.6, pos_y + SHAPE_SIZE)
    v2 = pr.Vector2(x + SHAPE_SIZE, pos_y + 0.0)
    pr.draw_triangle(v0, v1, v2, COLOR_FILLED)
    if ex:
        pr.draw_triangle_lines_ex(v0, v1, v2, thickness, color_outline)
    else:
        pr.draw_triangle_lines(v0, v1, v2, color_outline)

    # Polygon
    c = center(ORDER_POLYGON)
    pr.draw_poly(c, sides, radius_x, 0.0, COLOR_FILLED)
    if ex:
        pr.draw_poly_lines_ex(c, sides, radius_x, 0.0, thickness, color_outline)
    else:
        pr.draw_poly_lines(c, sides, radius_x, 0.0, color_outline)

    # Group the shapes
    gui.group_box((shape_offset - BOX_SPACING, pos_y - BOX_SPACING, BOX_WIDTH, BOX_HEIGHT), outline)


def frame(dt):
    global disable_mouse_control

    # Update
    mouse_pos_screen = pr.get_mouse_position()
    mouse_wheel_vec = pr.get_mouse_wheel_move_v()

    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT) and pr.check_collision_point_rec(mouse_pos_screen, OPTIONS_BACKGROUND):
        disable_mouse_control = True

    if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
        disable_mouse_control = False

    if not disable_mouse_control:
        if mouse_wheel_vec.y != 0.0:
            zoom_camera(camera.zoom * math.pow(2.0, MOUSE_CAMERA_ZOOM_SPEED * mouse_wheel_vec.y))  # Constant zoom rate

        if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
            mouse_delta = pr.get_mouse_delta()
            camera.target = pr.Vector2(camera.target.x - mouse_delta.x / camera.zoom,
                                       camera.target.y - mouse_delta.y / camera.zoom)

            # Wrap the mouse around the drawing area
            mouse_max_x = int(OPTIONS_BACKGROUND.x)
            mouse_max_y = SCREEN_HEIGHT
            new_x = int(mouse_pos_screen.x) % mouse_max_x
            new_y = int(mouse_pos_screen.y) % mouse_max_y

            if new_x != int(mouse_pos_screen.x) or new_y != int(mouse_pos_screen.y):
                pr.set_mouse_position(new_x, new_y)

    move = KEYBOARD_CAMERA_MOVE_SPEED / camera.zoom
    if pr.is_key_down(pr.KEY_A):
        camera.target = camera.target - pr.Vector2(move, 0)
    if pr.is_key_down(pr.KEY_D):
        camera.target = camera.target + pr.Vector2(move, 0)
    if pr.is_key_down(pr.KEY_W):
        camera.target = camera.target - pr.Vector2(0, move)
    if pr.is_key_down(pr.KEY_S):
        camera.target = camera.target + pr.Vector2(0, move)

    if pr.is_key_down(pr.KEY_UP):
        zoom_camera(camera.zoom * math.pow(2.0, KEYBOARD_CAMERA_ZOOM_SPEED))
    if pr.is_key_down(pr.KEY_DOWN):
        zoom_camera(camera.zoom * math.pow(2.0, -KEYBOARD_CAMERA_ZOOM_SPEED))

    if pr.is_key_pressed(pr.KEY_Z):
        zoom_camera(1.0)

    if pr.is_key_pressed(pr.KEY_C):
        camera.target = pr.Vector2(0, 0)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.Color(50, 50, 55, 255))

    pr.begin_mode_2d(camera)

    line_thickness = options["line_thickness"]
    draw_shapes_row(ORDER_LINES, "Draw*Lines()", None)
    draw_shapes_row(ORDER_LINES_EX_WORLD, "Draw*LinesEx() with *world space* pixel thickness", line_thickness)
    draw_shapes_row(ORDER_LINES_EX_SCREEN, "Draw*LinesEx() with *screen space* pixel thickness",
                    line_thickness / camera.zoom)

    pr.end_mode_2d()

    pr.draw_rectangle_rec(OPTIONS_BACKGROUND, pr.fade(pr.DARKGRAY, 0.75))

    bx = OPTIONS_BACKGROUND.x
    pr.draw_rectangle_rec((bx, 360, OPTIONS_BACKGROUND.width, 90), pr.fade(pr.BLACK, 0.4))
    pr.draw_line_ex((bx, 360), (bx + OPTIONS_BACKGROUND.width, 360), 1.0, pr.BLACK)

    pr.draw_text("Move with the mouse or WASD keys", int(bx) + 10, 370, 10, pr.ORANGE)
    pr.draw_text("Zoom with the mouse or UP and DOWN keys", int(bx) + 10, 390, 10, pr.ORANGE)
    pr.draw_text("Press C to reset position", int(bx) + 10, 410, 10, pr.ORANGE)
    pr.draw_text("Press Z to reset zoom", int(bx) + 10, 430, 10, pr.ORANGE)

    pr.draw_line_ex((bx, OPTIONS_BACKGROUND.y), (bx, OPTIONS_BACKGROUND.y + OPTIONS_BACKGROUND.height), 1.0, pr.BLACK)

    for i, (key, label, fmt, min_value, max_value) in enumerate(SLIDERS):
        value = options[key]
        text = format(int(value), fmt) if fmt == "d" else format(value, fmt)
        _, options[key] = gui.slider_bar((605, 10 + 35 * i, 150, 25), label, text, value, min_value, max_value)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
