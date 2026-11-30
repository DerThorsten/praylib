"""raylib [core] example - render texture

Ported from raylib/examples/core/core_render_texture.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - render texture")

# Define a render texture to render
RENDER_TEXTURE_WIDTH, RENDER_TEXTURE_HEIGHT = 300, 300
target = pr.load_render_texture(RENDER_TEXTURE_WIDTH, RENDER_TEXTURE_HEIGHT)

ball_position = pr.Vector2(RENDER_TEXTURE_WIDTH / 2.0, RENDER_TEXTURE_HEIGHT / 2.0)
ball_speed = pr.Vector2(5.0, 4.0)
BALL_RADIUS = 20

rotation = 0.0

pr.set_target_fps(60)


def frame(dt):
    global rotation
    # Update
    # Ball movement logic
    ball_position.x += ball_speed.x
    ball_position.y += ball_speed.y

    # Check walls collision for bouncing
    if ball_position.x >= RENDER_TEXTURE_WIDTH - BALL_RADIUS or ball_position.x <= BALL_RADIUS:
        ball_speed.x *= -1.0
    if ball_position.y >= RENDER_TEXTURE_HEIGHT - BALL_RADIUS or ball_position.y <= BALL_RADIUS:
        ball_speed.y *= -1.0

    # Render texture rotation
    rotation += 0.5

    # Draw
    # Draw our scene to the render texture
    pr.begin_texture_mode(target)
    pr.clear_background(pr.SKYBLUE)
    pr.draw_rectangle(0, 0, 20, 20, pr.RED)
    pr.draw_circle_v(ball_position, BALL_RADIUS, pr.MAROON)
    pr.end_texture_mode()

    # Draw render texture to main framebuffer
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Draw our render texture with rotation applied
    # NOTE 1: We set the origin of the texture to the center of the render texture
    # NOTE 2: We flip vertically the texture setting negative source rectangle height
    w, h = target.texture.width, target.texture.height
    pr.draw_texture_pro(target.texture, (0, 0, w, -h), (SCREEN_WIDTH / 2.0, SCREEN_HEIGHT / 2.0, w, h),
                        (w / 2.0, h / 2.0), rotation, pr.WHITE)

    pr.draw_text("DRAWING BOUNCING BALL INSIDE RENDER TEXTURE!", 10, SCREEN_HEIGHT - 40, 20, pr.BLACK)
    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
