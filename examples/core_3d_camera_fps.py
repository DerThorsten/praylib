"""raylib [core] example - 3d camera fps

Ported from raylib/examples/core/core_3d_camera_fps.c (original by Agnis Aldiņš (@nezvers), zlib license).
"""
import math
from dataclasses import dataclass, field

import praylib as pr
from praylib.raymath import clamp, lerp

# Movement constants
GRAVITY = 32.0
MAX_SPEED = 20.0
CROUCH_SPEED = 5.0
JUMP_FORCE = 12.0
MAX_ACCEL = 150.0
# Grounded drag
FRICTION = 0.86
# Increasing air drag, increases strafing speed
AIR_DRAG = 0.98
# Responsiveness for turning movement direction to looked direction
CONTROL = 15.0
CROUCH_HEIGHT = 0.0
STAND_HEIGHT = 1.0
BOTTOM_HEIGHT = 0.5


@dataclass
class Body:
    position: pr.Vector3 = field(default_factory=pr.Vector3)
    velocity: pr.Vector3 = field(default_factory=pr.Vector3)
    dir: pr.Vector3 = field(default_factory=pr.Vector3)
    is_grounded: bool = False


sensitivity = pr.Vector2(0.001, 0.001)

player = Body()
look_rotation = pr.Vector2(0, 0)
head_timer = 0.0
walk_lerp = 0.0
head_lerp = STAND_HEIGHT
lean = pr.Vector2(0, 0)


def update_body(body, rot, side, forward, jump_pressed, crouch_hold):
    """Update body considering current world state"""
    input_ = pr.Vector2(side, -forward)

    # Slow down diagonal movement
    if side != 0 and forward != 0:
        input_ = input_.normalize()

    delta = pr.get_frame_time()

    if not body.is_grounded:
        body.velocity.y -= GRAVITY * delta

    if body.is_grounded and jump_pressed:
        body.velocity.y = JUMP_FORCE
        body.is_grounded = False

    front = pr.Vector3(math.sin(rot), 0.0, math.cos(rot))
    right = pr.Vector3(math.cos(-rot), 0.0, math.sin(-rot))

    desired_dir = pr.Vector3(input_.x * right.x + input_.y * front.x, 0.0,
                             input_.x * right.z + input_.y * front.z)
    body.dir = body.dir.lerp(desired_dir, CONTROL * delta)

    decel = FRICTION if body.is_grounded else AIR_DRAG
    hvel = pr.Vector3(body.velocity.x * decel, 0.0, body.velocity.z * decel)

    if hvel.length() < MAX_SPEED * 0.01:
        hvel = pr.Vector3(0, 0, 0)

    # This is what creates strafing
    speed = hvel.dot_product(body.dir)

    # Whenever the amount of acceleration to add is clamped by the maximum acceleration constant,
    # a Player can make the speed faster by bringing the direction closer to horizontal velocity angle
    # More info here: https://youtu.be/v3zT3Z5apaM?t=165
    max_speed = CROUCH_SPEED if crouch_hold else MAX_SPEED
    accel = clamp(max_speed - speed, 0.0, MAX_ACCEL * delta)
    hvel.x += body.dir.x * accel
    hvel.z += body.dir.z * accel

    body.velocity.x = hvel.x
    body.velocity.z = hvel.z

    body.position.x += body.velocity.x * delta
    body.position.y += body.velocity.y * delta
    body.position.z += body.velocity.z * delta

    # Fancy collision system against the floor
    if body.position.y <= 0.0:
        body.position.y = 0.0
        body.velocity.y = 0.0
        body.is_grounded = True  # Enable jumping


def update_camera_fps(camera):
    """Update camera for FPS behaviour"""
    up = pr.Vector3(0.0, 1.0, 0.0)
    target_offset = pr.Vector3(0.0, 0.0, -1.0)

    # Left and right
    yaw = target_offset.rotate_by_axis_angle(up, look_rotation.x)

    # Clamp view up
    max_angle_up = up.angle(yaw) - 0.001  # Avoid numerical errors
    if -look_rotation.y > max_angle_up:
        look_rotation.y = -max_angle_up

    # Clamp view down
    max_angle_down = -up.negate().angle(yaw) + 0.001  # Downwards angle is negative
    if -look_rotation.y < max_angle_down:
        look_rotation.y = -max_angle_down

    # Up and down
    right = yaw.cross_product(up).normalize()

    # Rotate view vector around right axis
    pitch_angle = -look_rotation.y - lean.y
    # Clamp angle so it doesn't go past straight up or straight down
    pitch_angle = clamp(pitch_angle, -math.pi / 2 + 0.0001, math.pi / 2 - 0.0001)
    pitch = yaw.rotate_by_axis_angle(right, pitch_angle)

    # Head animation
    # Rotate up direction around forward axis
    head_sin = math.sin(head_timer * math.pi)
    head_cos = math.cos(head_timer * math.pi)
    step_rotation = 0.01
    camera.up = up.rotate_by_axis_angle(pitch, head_sin * step_rotation + lean.x)

    # Camera BOB
    bob_side = 0.1
    bob_up = 0.15
    bobbing = right * (head_sin * bob_side)
    bobbing.y = abs(head_cos * bob_up)

    camera.position = camera.position + bobbing * walk_lerp
    camera.target = camera.position + pitch


# Floor tiles: (position, color), computed once
FLOOR_EXTENT = 25
TILE_SIZE = 5.0
TILE_COLOR1 = pr.Color(150, 200, 200, 255)
floor_tiles = []
for y in range(-FLOOR_EXTENT, FLOOR_EXTENT):
    for x in range(-FLOOR_EXTENT, FLOOR_EXTENT):
        if (y & 1) and (x & 1):
            floor_tiles.append((pr.Vector3(x * TILE_SIZE, 0.0, y * TILE_SIZE), TILE_COLOR1))
        elif not (y & 1) and not (x & 1):
            floor_tiles.append((pr.Vector3(x * TILE_SIZE, 0.0, y * TILE_SIZE), pr.LIGHTGRAY))


def draw_level():
    """Draw game level"""
    tile = pr.Vector2(TILE_SIZE, TILE_SIZE)
    for position, color in floor_tiles:
        pr.draw_plane(position, tile, color)

    tower_size = pr.Vector3(16.0, 32.0, 16.0)
    tower_color = pr.Color(150, 200, 200, 255)

    for tower_pos in ((16.0, 16.0, 16.0), (-16.0, 16.0, 16.0), (-16.0, 16.0, -16.0), (16.0, 16.0, -16.0)):
        pr.draw_cube_v(tower_pos, tower_size, tower_color)
        pr.draw_cube_wires_v(tower_pos, tower_size, pr.DARKBLUE)

    # Red sun
    pr.draw_sphere((300.0, 300.0, 0.0), 100.0, pr.Color(255, 0, 0, 255))


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - 3d camera fps")

# Initialize camera variables
# NOTE: update_camera_fps() takes care of the rest
camera = pr.Camera(
    fovy=60.0,
    projection=pr.CAMERA_PERSPECTIVE,
    position=(player.position.x, player.position.y + (BOTTOM_HEIGHT + head_lerp), player.position.z),
)

update_camera_fps(camera)  # Update camera parameters

pr.disable_cursor()  # Limit cursor to relative movement inside the window

pr.set_target_fps(60)


def frame(dt):
    global head_lerp, head_timer, walk_lerp

    # Update
    mouse_delta = pr.get_mouse_delta()
    look_rotation.x -= mouse_delta.x * sensitivity.x
    look_rotation.y += mouse_delta.y * sensitivity.y

    sideway = int(pr.is_key_down(pr.KEY_D)) - int(pr.is_key_down(pr.KEY_A))
    forward = int(pr.is_key_down(pr.KEY_W)) - int(pr.is_key_down(pr.KEY_S))
    crouching = pr.is_key_down(pr.KEY_LEFT_CONTROL)
    update_body(player, look_rotation.x, sideway, forward, pr.is_key_pressed(pr.KEY_SPACE), crouching)

    delta = pr.get_frame_time()
    head_lerp = lerp(head_lerp, CROUCH_HEIGHT if crouching else STAND_HEIGHT, 20.0 * delta)
    camera.position = (player.position.x, player.position.y + (BOTTOM_HEIGHT + head_lerp), player.position.z)

    if player.is_grounded and (forward != 0 or sideway != 0):
        head_timer += delta * 3.0
        walk_lerp = lerp(walk_lerp, 1.0, 10.0 * delta)
        camera.fovy = lerp(camera.fovy, 55.0, 5.0 * delta)
    else:
        walk_lerp = lerp(walk_lerp, 0.0, 10.0 * delta)
        camera.fovy = lerp(camera.fovy, 60.0, 5.0 * delta)

    lean.x = lerp(lean.x, sideway * 0.02, 10.0 * delta)
    lean.y = lerp(lean.y, forward * 0.015, 10.0 * delta)

    update_camera_fps(camera)

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)
    draw_level()
    pr.end_mode_3d()

    # Draw info box
    pr.draw_rectangle(5, 5, 330, 75, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(5, 5, 330, 75, pr.BLUE)

    pr.draw_text("Camera controls:", 15, 15, 10, pr.BLACK)
    pr.draw_text("- Move keys: W, A, S, D, Space, Left-Ctrl", 15, 30, 10, pr.BLACK)
    pr.draw_text("- Look around: arrow keys or mouse", 15, 45, 10, pr.BLACK)
    velocity_len = math.hypot(player.velocity.x, player.velocity.z)
    pr.draw_text(f"- Velocity Len: ({velocity_len:06.3f})", 15, 60, 10, pr.BLACK)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
