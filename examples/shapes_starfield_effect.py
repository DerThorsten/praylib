"""raylib [shapes] example - starfield effect

Ported from raylib/examples/shapes/shapes_starfield_effect.c (original by JP Mortiboys (@themushroompirates), zlib license).
"""
import praylib as pr
from praylib import raymath

STAR_COUNT = 420

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - starfield effect")

bg_color = pr.color_lerp(pr.DARKBLUE, pr.BLACK, 0.69)

# Speed at which we fly forward
speed = 10.0 / 9.0

# We're either drawing lines or circles
draw_lines = True


def random_star():
    return pr.Vector3(pr.get_random_value(-SCREEN_WIDTH // 2, SCREEN_WIDTH // 2),
                      pr.get_random_value(-SCREEN_HEIGHT // 2, SCREEN_HEIGHT // 2),
                      1.0)


# Setup the stars with a random position
stars = [random_star() for _ in range(STAR_COUNT)]
stars_screen_pos = [pr.Vector2(0, 0)] * STAR_COUNT

pr.set_target_fps(60)


def frame(dt):
    global speed, draw_lines

    # Update
    # Change speed based on mouse
    mouse_move = pr.get_mouse_wheel_move()
    if int(mouse_move) != 0:
        speed += 2.0 * mouse_move / 9.0
    if speed < 0.0:
        speed = 0.1
    elif speed > 2.0:
        speed = 2.0

    # Toggle lines / points with space bar
    if pr.is_key_pressed(pr.KEY_SPACE):
        draw_lines = not draw_lines

    dt = pr.get_frame_time()
    for i, star in enumerate(stars):
        # Update star's timer
        star.z -= dt * speed

        # Calculate the screen position
        pos = pr.Vector2(SCREEN_WIDTH * 0.5 + star.x / star.z, SCREEN_HEIGHT * 0.5 + star.y / star.z)
        stars_screen_pos[i] = pos

        # If the star is too old, or offscreen, it dies and we make a new random one
        if star.z < 0.0 or pos.x < 0 or pos.y < 0.0 or pos.x > SCREEN_WIDTH or pos.y > SCREEN_HEIGHT:
            stars[i] = random_star()

    # Draw
    pr.begin_drawing()
    pr.clear_background(bg_color)

    for star, pos in zip(stars, stars_screen_pos):
        if draw_lines:
            # Get the time a little while ago for this star, but clamp it
            t = raymath.clamp(star.z + 1.0 / 32.0, 0.0, 1.0)

            # If it's different enough from the current time, we proceed
            if t - star.z > 1e-3:
                # Calculate the screen position of the old point
                start_pos = (SCREEN_WIDTH * 0.5 + star.x / t, SCREEN_HEIGHT * 0.5 + star.y / t)

                # Draw a line connecting the old point to the current point
                pr.draw_line_v(start_pos, pos, pr.RAYWHITE)
        else:
            # Make the radius grow as the star ages
            radius = raymath.lerp(star.z, 1.0, 5.0)

            # Draw the circle
            pr.draw_circle_v(pos, radius, pr.RAYWHITE)

    pr.draw_text(f"[MOUSE WHEEL] Current Speed: {9.0 * speed / 2.0:.0f}", 10, 40, 20, pr.RAYWHITE)
    pr.draw_text(f"[SPACE] Current draw mode: {'Lines' if draw_lines else 'Circles'}", 10, 70, 20, pr.RAYWHITE)

    pr.draw_fps(10, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
