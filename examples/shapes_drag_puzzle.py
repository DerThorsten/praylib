"""raylib [shapes] example - drag puzzle

Ported from raylib/examples/shapes/shapes_drag_puzzle.c (original by Gabriel Piangers (@gabriel-piangers), zlib license).
"""
from dataclasses import dataclass

import praylib as pr
from praylib import raymath as rm


@dataclass
class Circle:
    center: pr.Vector2
    radius: float


@dataclass
class Triangle:
    v1: pr.Vector2
    v2: pr.Vector2
    v3: pr.Vector2


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - drag puzzle")

# Rectangle
rec = pr.Rectangle(SCREEN_WIDTH // 2 - 250, SCREEN_HEIGHT // 2 + 50, 100.0, 100.0)
rec_area = pr.Rectangle(SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2 - 110, 110.0, 110.0)
rec_picked_up = False

# Circle
circ = Circle(pr.Vector2(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100), 50.0)
circ_area = Circle(pr.Vector2(SCREEN_WIDTH // 2 - 195, SCREEN_HEIGHT // 2 - 55), 55.0)
circ_picked_up = False

# Triangle
tri = Triangle(pr.Vector2(600, 282), pr.Vector2(550, 369), pr.Vector2(650, 369))
tri_area = Triangle(pr.Vector2(600, 115), pr.Vector2(540, 222), pr.Vector2(660, 222))
tri_picked_up = False

mouse_offset = pr.Vector2(0.0, 0.0)  # Stores the offset of the mouse relative to the object's pivot point

pr.set_target_fps(60)


def frame(dt):
    global rec_picked_up, circ_picked_up, tri_picked_up, mouse_offset

    # Update
    mouse_position = pr.get_mouse_position()
    rec_placed = circ_placed = tri_placed = False

    # Detect object pickup input
    if pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT):
        if pr.check_collision_point_rec(mouse_position, rec):
            rec_picked_up = True
            mouse_offset = pr.Vector2(rec.x, rec.y) - mouse_position
        elif pr.check_collision_point_circle(mouse_position, circ.center, circ.radius):
            circ_picked_up = True
            mouse_offset = circ.center - mouse_position
        elif pr.check_collision_point_triangle(mouse_position, tri.v1, tri.v2, tri.v3):
            tri_picked_up = True
            mouse_offset = tri.v1 - mouse_position  # Uses v1 as the pivot point

    # Detect object drop input
    if pr.is_mouse_button_released(pr.MOUSE_BUTTON_LEFT):
        if rec_picked_up:
            rec_picked_up = False
        elif circ_picked_up:
            circ_picked_up = False
        elif tri_picked_up:
            tri_picked_up = False

    # Rectangle update
    if rec_picked_up:
        rec.x = mouse_position.x + mouse_offset.x
        rec.y = mouse_position.y + mouse_offset.y
    rec_col = pr.get_collision_rec(rec_area, rec)
    if rec_col.width == rec.width and rec_col.height == rec.height:
        rec_placed = True

    # Circle update
    if circ_picked_up:
        circ.center = mouse_position + mouse_offset
    if rm.vector2_distance(circ.center, circ_area.center) < circ_area.radius - circ.radius:
        circ_placed = True

    # Triangle update
    if tri_picked_up:
        v2_offset = tri.v2 - tri.v1
        v3_offset = tri.v3 - tri.v1
        tri.v1 = mouse_position + mouse_offset
        tri.v2 = tri.v1 + v2_offset
        tri.v3 = tri.v1 + v3_offset
    # NOTE: the C original checks v2 twice and v3 never
    if all(pr.check_collision_point_triangle(v, tri_area.v1, tri_area.v2, tri_area.v3) for v in (tri.v1, tri.v2, tri.v3)):
        tri_placed = True

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_rectangle_lines_ex(rec_area, 2.0, pr.GREEN if rec_placed else pr.RED)
    pr.draw_circle_lines_ex(circ_area.center, circ_area.radius, 2.0, pr.GREEN if circ_placed else pr.RED)
    pr.draw_triangle_lines_ex(tri_area.v1, tri_area.v2, tri_area.v3, 2.0, pr.GREEN if tri_placed else pr.RED)

    # Draws objects that are not picked up first
    if not tri_picked_up:
        pr.draw_triangle(tri.v1, tri.v2, tri.v3, pr.VIOLET)
    if not circ_picked_up:
        pr.draw_circle_v(circ.center, circ.radius, pr.BLUE)
    if not rec_picked_up:
        pr.draw_rectangle_rec(rec, pr.ORANGE)

    # Draws the object that is being dragged on top of others
    if tri_picked_up:
        pr.draw_triangle(tri.v1, tri.v2, tri.v3, pr.VIOLET)
    if circ_picked_up:
        pr.draw_circle_v(circ.center, circ.radius, pr.BLUE)
    if rec_picked_up:
        pr.draw_rectangle_rec(rec, pr.ORANGE)

    pr.draw_text("Use mouse to drag and drop the objects into the right spot!", 10, 10, 20, pr.GRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
