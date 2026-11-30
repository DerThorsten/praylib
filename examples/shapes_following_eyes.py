"""raylib [shapes] example - following eyes

Ported from raylib/examples/shapes/shapes_following_eyes.c (original by Ramon Santamaria (@raysan5), zlib license).
"""
import math

import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - following eyes")

sclera_left_position = pr.Vector2(pr.get_screen_width() / 2.0 - 100.0, pr.get_screen_height() / 2.0)
sclera_right_position = pr.Vector2(pr.get_screen_width() / 2.0 + 100.0, pr.get_screen_height() / 2.0)
sclera_radius = 80.0

iris_radius = 24.0

pr.set_target_fps(60)


def follow(iris, sclera):
    """Keep the iris inside the sclera, looking towards the mouse"""
    # Check not inside the eye sclera
    if not pr.check_collision_point_circle(iris, sclera, sclera_radius - iris_radius):
        angle = math.atan2(iris.y - sclera.y, iris.x - sclera.x)
        iris = pr.Vector2(sclera.x + (sclera_radius - iris_radius) * math.cos(angle),
                          sclera.y + (sclera_radius - iris_radius) * math.sin(angle))
    return iris


def frame(dt):
    # Update
    iris_left_position = follow(pr.get_mouse_position(), sclera_left_position)
    iris_right_position = follow(pr.get_mouse_position(), sclera_right_position)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.draw_circle_v(sclera_left_position, sclera_radius, pr.LIGHTGRAY)
    pr.draw_circle_v(iris_left_position, iris_radius, pr.BROWN)
    pr.draw_circle_v(iris_left_position, 10, pr.BLACK)

    pr.draw_circle_v(sclera_right_position, sclera_radius, pr.LIGHTGRAY)
    pr.draw_circle_v(iris_right_position, iris_radius, pr.DARKGREEN)
    pr.draw_circle_v(iris_right_position, 10, pr.BLACK)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
