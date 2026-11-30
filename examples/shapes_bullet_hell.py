"""raylib [shapes] example - bullet hell

Ported from raylib/examples/shapes/shapes_bullet_hell.c (original by Zero (@zerohorsepower), zlib license).
"""
import numpy as np

import praylib as pr

MAX_BULLETS = 500000  # Max bullets to be processed

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - bullet hell")

# Bullets definition (structure of arrays instead of an array of Bullet structs)
positions = np.zeros((MAX_BULLETS, 2), np.float32)      # Bullet position on screen
accelerations = np.zeros((MAX_BULLETS, 2), np.float32)  # Pixels to be added to position every frame
disabled = np.zeros(MAX_BULLETS, bool)                  # Skip processing and draw case out of screen
color_index = np.zeros(MAX_BULLETS, np.int8)            # Bullet color (index into bullet_color)
bullet_count = 0
bullet_disabled_count = 0  # Used to calculate how many bullets are on screen
bullet_radius = 10
bullet_speed = 3.0
bullet_rows = 6
bullet_color = [pr.RED, pr.BLUE]

# Spawner variables
base_direction = 0.0
angle_increment = 5  # After spawn all bullet rows, increment this value on the base_direction for next the frame
spawn_cooldown = 2.0
spawn_cooldown_timer = spawn_cooldown

# Magic circle
magic_circle_rotation = 0.0

# Used on performance drawing
bullet_texture = pr.load_render_texture(24, 24)

# Draw circle to bullet texture, then draw bullet using draw_texture()
# NOTE: This is done to improve the performance, since draw_circle() is very slow
pr.begin_texture_mode(bullet_texture)
pr.draw_circle(12, 12, float(bullet_radius), pr.WHITE)
pr.draw_circle_lines(12, 12, float(bullet_radius), pr.BLACK)
pr.end_texture_mode()

draw_in_performance_mode = True  # Switch between draw_circle() and draw_texture()

pr.set_target_fps(60)


def frame(dt):
    global bullet_count, bullet_disabled_count, bullet_rows, bullet_speed
    global base_direction, angle_increment, spawn_cooldown, spawn_cooldown_timer
    global magic_circle_rotation, draw_in_performance_mode

    # Update
    # Reset the bullet index
    # New bullets will replace the old ones that are already disabled due to out-of-screen
    if bullet_count >= MAX_BULLETS:
        bullet_count = 0
        bullet_disabled_count = 0

    spawn_cooldown_timer -= 1
    if spawn_cooldown_timer < 0:
        spawn_cooldown_timer = spawn_cooldown

        # Spawn bullets
        n = min(bullet_rows, MAX_BULLETS - bullet_count)
        rows = np.arange(n)
        s = slice(bullet_count, bullet_count + n)
        positions[s] = (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        disabled[s] = False
        color_index[s] = rows % 2

        # Bullet speed*bullet direction: pixels added to the bullet position every frame
        # 0 degrees = right, 90 degrees = down, 180 degrees = left and 270 degrees = up, basically clockwise
        direction = (base_direction + 360.0 / bullet_rows * rows) * pr.DEG2RAD
        accelerations[s, 0] = bullet_speed * np.cos(direction)
        accelerations[s, 1] = bullet_speed * np.sin(direction)
        bullet_count += n

        base_direction += angle_increment

    # Update bullets position based on its acceleration (only bullets inside the screen)
    active = ~disabled[:bullet_count]
    pos = positions[:bullet_count]
    pos[active] += accelerations[:bullet_count][active]

    # Disable bullet if out of screen
    margin = bullet_radius * 2
    out = active & ((pos[:, 0] < -margin) | (pos[:, 0] > SCREEN_WIDTH + margin) |
                    (pos[:, 1] < -margin) | (pos[:, 1] > SCREEN_HEIGHT + margin))
    disabled[:bullet_count] |= out
    bullet_disabled_count += int(out.sum())

    # Input logic
    if (pr.is_key_pressed(pr.KEY_RIGHT) or pr.is_key_pressed(pr.KEY_D)) and bullet_rows < 359:
        bullet_rows += 1
    if (pr.is_key_pressed(pr.KEY_LEFT) or pr.is_key_pressed(pr.KEY_A)) and bullet_rows > 1:
        bullet_rows -= 1
    if pr.is_key_pressed(pr.KEY_UP) or pr.is_key_pressed(pr.KEY_W):
        bullet_speed += 0.25
    if (pr.is_key_pressed(pr.KEY_DOWN) or pr.is_key_pressed(pr.KEY_S)) and bullet_speed > 0.50:
        bullet_speed -= 0.25
    if pr.is_key_pressed(pr.KEY_Z) and spawn_cooldown > 1:
        spawn_cooldown -= 1
    if pr.is_key_pressed(pr.KEY_X):
        spawn_cooldown += 1
    if pr.is_key_pressed(pr.KEY_ENTER):
        draw_in_performance_mode = not draw_in_performance_mode

    if pr.is_key_down(pr.KEY_SPACE):
        angle_increment = (angle_increment + 1) % 360

    if pr.is_key_pressed(pr.KEY_C):
        bullet_count = 0
        bullet_disabled_count = 0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw magic circle
    magic_circle_rotation += 1
    center_rec = (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, 120, 120)
    pr.draw_rectangle_pro(center_rec, (60.0, 60.0), magic_circle_rotation, pr.PURPLE)
    pr.draw_rectangle_pro(center_rec, (60.0, 60.0), magic_circle_rotation + 45, pr.PURPLE)
    pr.draw_circle_lines(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 70, pr.BLACK)
    pr.draw_circle_lines(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 50, pr.BLACK)
    pr.draw_circle_lines(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, 30, pr.BLACK)

    # Draw bullets (do not draw disabled bullets, out of screen)
    visible = np.flatnonzero(~disabled[:bullet_count])
    if draw_in_performance_mode:
        # Draw bullets using pre-rendered texture containing circle
        tex = bullet_texture.texture
        xy = (positions[visible] - (tex.width * 0.5, tex.height * 0.5)).astype(np.int32).tolist()
        for (x, y), c in zip(xy, color_index[visible].tolist()):
            pr.draw_texture(tex, x, y, bullet_color[c])
    else:
        # Draw bullets using draw_circle(), less performant
        for (x, y), c in zip(positions[visible].tolist(), color_index[visible].tolist()):
            pr.draw_circle_v((x, y), float(bullet_radius), bullet_color[c])
            pr.draw_circle_lines_v((x, y), float(bullet_radius), pr.BLACK)

    # Draw UI
    pr.draw_rectangle(10, 10, 280, 150, (0, 0, 0, 200))
    pr.draw_text("Controls:", 20, 20, 10, pr.LIGHTGRAY)
    pr.draw_text("- Right/Left or A/D: Change rows number", 40, 40, 10, pr.LIGHTGRAY)
    pr.draw_text("- Up/Down or W/S: Change bullet speed", 40, 60, 10, pr.LIGHTGRAY)
    pr.draw_text("- Z or X: Change spawn cooldown", 40, 80, 10, pr.LIGHTGRAY)
    pr.draw_text("- Space (Hold): Change the angle increment", 40, 100, 10, pr.LIGHTGRAY)
    pr.draw_text("- Enter: Switch draw method (Performance)", 40, 120, 10, pr.LIGHTGRAY)
    pr.draw_text("- C: Clear bullets", 40, 140, 10, pr.LIGHTGRAY)

    pr.draw_rectangle(610, 10, 170, 30, (0, 0, 0, 200))
    if draw_in_performance_mode:
        pr.draw_text("Draw method: DrawTexture(*)", 620, 20, 10, pr.GREEN)
    else:
        pr.draw_text("Draw method: DrawCircle(*)", 620, 20, 10, pr.RED)

    pr.draw_rectangle(135, 410, 530, 30, (0, 0, 0, 200))
    pr.draw_text(f"[ FPS: {pr.get_fps()}, Bullets: {bullet_count - bullet_disabled_count}, Rows: {bullet_rows}, "
                 f"Bullet speed: {bullet_speed:.2f}, Angle increment per frame: {angle_increment}, "
                 f"Cooldown: {spawn_cooldown:.0f} ]", 155, 420, 10, pr.GREEN)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
