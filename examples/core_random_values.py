"""raylib [core] example - random values

Ported from raylib/examples/core/core_random_values.c (original by Ramon Santamaria, zlib license).
"""
import praylib as pr

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [core] example - random values")

# pr.set_random_seed(0xaabbccff)  # Set a custom random seed if desired, by default: "time(NULL)"

rand_value = pr.get_random_value(-8, 5)  # Get a random integer number between -8 and 5 (both included)
frames_counter = 0  # Variable used to count frames

pr.set_target_fps(60)


def frame(dt):
    global rand_value, frames_counter
    # Update
    frames_counter += 1

    # Every two seconds (120 frames) a new random value is generated
    if (frames_counter // 120) % 2 == 1:
        rand_value = pr.get_random_value(-8, 5)
        frames_counter = 0

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)
    pr.draw_text("Every 2 seconds a new random value is generated:", 130, 100, 20, pr.MAROON)
    pr.draw_text(f"{rand_value}", 360, 180, 80, pr.LIGHTGRAY)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
