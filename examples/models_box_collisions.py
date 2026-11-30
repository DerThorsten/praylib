"""raylib [models] example - box collisions

Ported from raylib/examples/models/models_box_collisions.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - box collisions")

# Define the camera to look into our 3d world
camera = pr.Camera3D(position=(0.0, 10.0, 10.0), target=(0.0, 0.0, 0.0), up=(0.0, 1.0, 0.0), fovy=45.0)

player_position = pr.Vector3(0.0, 1.0, 2.0)
player_size = pr.Vector3(1.0, 2.0, 1.0)
player_color = pr.GREEN

enemy_box_pos = pr.Vector3(-4.0, 1.0, 0.0)
enemy_box_size = pr.Vector3(2.0, 2.0, 2.0)

enemy_sphere_pos = pr.Vector3(4.0, 0.0, 0.0)
enemy_sphere_size = 1.5


def box_around(position, size):
    """The bounding box of size `size` centered at `position`"""
    return pr.BoundingBox(min=position - size * 0.5, max=position + size * 0.5)


pr.set_target_fps(60)


def frame(dt):
    global player_color

    # Move player
    if pr.is_key_down(pr.KEY_RIGHT):
        player_position.x += 0.2
    elif pr.is_key_down(pr.KEY_LEFT):
        player_position.x -= 0.2
    elif pr.is_key_down(pr.KEY_DOWN):
        player_position.z += 0.2
    elif pr.is_key_down(pr.KEY_UP):
        player_position.z -= 0.2

    player_box = box_around(player_position, player_size)

    # Check collisions player vs enemy-box and player vs enemy-sphere
    collision = (pr.check_collision_boxes(player_box, box_around(enemy_box_pos, enemy_box_size))
                 or pr.check_collision_box_sphere(player_box, enemy_sphere_pos, enemy_sphere_size))

    player_color = pr.RED if collision else pr.GREEN

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    # Draw enemy-box
    pr.draw_cube(enemy_box_pos, enemy_box_size.x, enemy_box_size.y, enemy_box_size.z, pr.GRAY)
    pr.draw_cube_wires(enemy_box_pos, enemy_box_size.x, enemy_box_size.y, enemy_box_size.z, pr.DARKGRAY)

    # Draw enemy-sphere
    pr.draw_sphere(enemy_sphere_pos, enemy_sphere_size, pr.GRAY)
    pr.draw_sphere_wires(enemy_sphere_pos, enemy_sphere_size, 16, 16, pr.DARKGRAY)

    # Draw player
    pr.draw_cube_v(player_position, player_size, player_color)

    pr.draw_grid(10, 1.0)  # Draw a grid

    pr.end_mode_3d()

    pr.draw_text("Move player with arrow keys to collide", 220, 40, 20, pr.GRAY)

    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
