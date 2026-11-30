"""raylib [core] example - 2d camera platformer

Ported from raylib/examples/core/core_2d_camera_platformer.c (original by arvyy, zlib license).
"""
from dataclasses import dataclass

import praylib as pr

G = 400
PLAYER_JUMP_SPD = 350.0
PLAYER_HOR_SPD = 200.0


@dataclass
class Player:
    position: pr.Vector2
    speed: float = 0.0
    can_jump: bool = False


@dataclass
class EnvItem:
    rect: pr.Rectangle
    blocking: bool
    color: pr.Color


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 2d camera platformer")

player = Player(position=pr.Vector2(400, 280))
env_items = [
    EnvItem(pr.Rectangle(0, 0, 1000, 400), False, pr.LIGHTGRAY),
    EnvItem(pr.Rectangle(0, 400, 1000, 200), True, pr.GRAY),
    EnvItem(pr.Rectangle(300, 200, 400, 10), True, pr.GRAY),
    EnvItem(pr.Rectangle(250, 300, 100, 10), True, pr.GRAY),
    EnvItem(pr.Rectangle(650, 300, 100, 10), True, pr.GRAY),
]

camera = pr.Camera2D(
    target=player.position,
    offset=(pr.get_render_width() / 2.0, pr.get_render_height() / 2.0),
    rotation=0.0,
    zoom=1.0,
)


def update_player(player, env_items, delta):
    if pr.is_key_down(pr.KEY_LEFT):
        player.position.x -= PLAYER_HOR_SPD * delta
    if pr.is_key_down(pr.KEY_RIGHT):
        player.position.x += PLAYER_HOR_SPD * delta
    if pr.is_key_down(pr.KEY_SPACE) and player.can_jump:
        player.speed = -PLAYER_JUMP_SPD
        player.can_jump = False

    hit_obstacle = False
    p = player.position
    for ei in env_items:
        r = ei.rect
        if (ei.blocking and r.x <= p.x <= r.x + r.width
                and p.y <= r.y <= p.y + player.speed * delta):
            hit_obstacle = True
            player.speed = 0.0
            p.y = r.y
            break

    if not hit_obstacle:
        p.y += player.speed * delta
        player.speed += G * delta
        player.can_jump = False
    else:
        player.can_jump = True


def update_camera_center(camera, player, env_items, delta, width, height):
    camera.offset = (width / 2.0, height / 2.0)
    camera.target = player.position


def update_camera_center_inside_map(camera, player, env_items, delta, width, height):
    camera.target = player.position
    camera.offset = (width / 2.0, height / 2.0)
    min_x = min(min(ei.rect.x for ei in env_items), 1000)
    max_x = max(max(ei.rect.x + ei.rect.width for ei in env_items), -1000)
    min_y = min(min(ei.rect.y for ei in env_items), 1000)
    max_y = max(max(ei.rect.y + ei.rect.height for ei in env_items), -1000)

    vmax = pr.get_world_to_screen_2d((max_x, max_y), camera)
    vmin = pr.get_world_to_screen_2d((min_x, min_y), camera)

    ox, oy = camera.offset
    if vmax.x < width:
        ox = width - (vmax.x - width / 2)
    if vmax.y < height:
        oy = height - (vmax.y - height / 2)
    if vmin.x > 0:
        ox = width / 2 - vmin.x
    if vmin.y > 0:
        oy = height / 2 - vmin.y
    camera.offset = (ox, oy)


def update_camera_center_smooth_follow(camera, player, env_items, delta, width, height):
    min_speed = 30
    min_effect_length = 10
    fraction_speed = 0.8

    camera.offset = (width / 2.0, height / 2.0)
    diff = player.position - camera.target
    length = diff.length()

    if length > min_effect_length:
        speed = max(fraction_speed * length, min_speed)
        camera.target = camera.target + diff * (speed * delta / length)


class EvenOut:
    # the static variables of UpdateCameraEvenOutOnLanding
    speed = 700
    evening_out = False
    target = 0.0


def update_camera_even_out_on_landing(camera, player, env_items, delta, width, height):
    camera.offset = (width / 2.0, height / 2.0)
    ty = camera.target.y

    if EvenOut.evening_out:
        if EvenOut.target > ty:
            ty += EvenOut.speed * delta
            if ty > EvenOut.target:
                ty = EvenOut.target
                EvenOut.evening_out = False
        else:
            ty -= EvenOut.speed * delta
            if ty < EvenOut.target:
                ty = EvenOut.target
                EvenOut.evening_out = False
    else:
        if player.can_jump and player.speed == 0 and player.position.y != ty:
            EvenOut.evening_out = True
            EvenOut.target = player.position.y

    camera.target = (player.position.x, ty)


def update_camera_player_bounds_push(camera, player, env_items, delta, width, height):
    bbox = pr.Vector2(0.2, 0.2)

    bbox_world_min = pr.get_screen_to_world_2d(
        ((1 - bbox.x) * 0.5 * width, (1 - bbox.y) * 0.5 * height), camera)
    bbox_world_max = pr.get_screen_to_world_2d(
        ((1 + bbox.x) * 0.5 * width, (1 + bbox.y) * 0.5 * height), camera)
    camera.offset = ((1 - bbox.x) * 0.5 * width, (1 - bbox.y) * 0.5 * height)

    tx, ty = camera.target
    p = player.position
    if p.x < bbox_world_min.x:
        tx = p.x
    if p.y < bbox_world_min.y:
        ty = p.y
    if p.x > bbox_world_max.x:
        tx = bbox_world_min.x + (p.x - bbox_world_max.x)
    if p.y > bbox_world_max.y:
        ty = bbox_world_min.y + (p.y - bbox_world_max.y)
    camera.target = (tx, ty)


# The multiple update camera functions with their descriptions
camera_updaters = [
    (update_camera_center, "Follow player center"),
    (update_camera_center_inside_map, "Follow player center, but clamp to map edges"),
    (update_camera_center_smooth_follow, "Follow player center; smoothed"),
    (update_camera_even_out_on_landing,
     "Follow player center horizontally; update player center vertically after landing"),
    (update_camera_player_bounds_push, "Player push camera on getting too close to screen edge"),
]
camera_option = 0

pr.set_target_fps(60)


def frame(dt):
    global camera_option

    # Update
    delta_time = pr.get_frame_time()

    update_player(player, env_items, delta_time)

    camera.zoom += pr.get_mouse_wheel_move() * 0.05
    camera.zoom = min(max(camera.zoom, 0.25), 3.0)

    if pr.is_key_pressed(pr.KEY_R):
        camera.zoom = 1.0
        player.position = pr.Vector2(400, 280)

    if pr.is_key_pressed(pr.KEY_C):
        camera_option = (camera_option + 1) % len(camera_updaters)

    updater, description = camera_updaters[camera_option]
    updater(camera, player, env_items, delta_time, SCREEN_WIDTH, SCREEN_HEIGHT)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.LIGHTGRAY)

    pr.begin_mode_2d(camera)
    for ei in env_items:
        pr.draw_rectangle_rec(ei.rect, ei.color)
    player_rect = (player.position.x - 20, player.position.y - 40, 40.0, 40.0)
    pr.draw_rectangle_rec(player_rect, pr.RED)
    pr.draw_circle_v(player.position, 5.0, pr.GOLD)
    pr.end_mode_2d()

    pr.draw_text("Controls:", 20, 20, 10, pr.BLACK)
    pr.draw_text("- Right/Left to move", 40, 40, 10, pr.DARKGRAY)
    pr.draw_text("- Space to jump", 40, 60, 10, pr.DARKGRAY)
    pr.draw_text("- Mouse Wheel to Zoom in-out", 40, 80, 10, pr.DARKGRAY)
    pr.draw_text("- R to reset position + zoom", 40, 100, 10, pr.DARKGRAY)
    pr.draw_text("- C to change camera mode", 40, 120, 10, pr.DARKGRAY)
    pr.draw_text("Current camera mode:", 20, 140, 10, pr.BLACK)
    pr.draw_text(description, 40, 160, 10, pr.DARKGRAY)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
