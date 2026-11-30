"""raylib [shapes] example - double pendulum

Ported from raylib/examples/shapes/shapes_double_pendulum.c (original by JoeCheong (@Joecheong2006), zlib license).
"""
import math

import praylib as pr

# Constant for Simulation
SIMULATION_STEPS = 30
G = 9.81


def calculate_pendulum_end_point(l, theta):
    return pr.Vector2(10 * l * math.sin(theta), 10 * l * math.cos(theta))


def calculate_double_pendulum_end_point(l1, theta1, l2, theta2):
    return calculate_pendulum_end_point(l1, theta1) + calculate_pendulum_end_point(l2, theta2)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.set_config_flags(pr.FLAG_WINDOW_HIGHDPI)
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - double pendulum")

# Simulation Parameters
l1, m1, theta1, w1 = 15.0, 0.2, pr.DEG2RAD * 170, 0.0
l2, m2, theta2, w2 = 15.0, 0.1, pr.DEG2RAD * 0, 0.0
length_scaler = 0.1
total_m = m1 + m2

origin = pr.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 100)
previous_position = calculate_double_pendulum_end_point(l1, theta1, l2, theta2) + origin

# Scale length
L1 = l1 * length_scaler
L2 = l2 * length_scaler

# Draw parameters
line_thick, trail_thick = 20, 2
fate_alpha = 0.01

# Create framebuffer
target = pr.load_render_texture(SCREEN_WIDTH, SCREEN_HEIGHT)
pr.set_texture_filter(target.texture, pr.TEXTURE_FILTER_BILINEAR)

pr.set_target_fps(60)


def frame(dt):
    global theta1, theta2, w1, w2, previous_position

    # Update
    dt = pr.get_frame_time()
    step = dt / SIMULATION_STEPS
    step2 = step * step

    # Update Physics - larger steps = better approximation
    for _ in range(SIMULATION_STEPS):
        delta = theta1 - theta2
        sin_d, cos_d, cos_2d = math.sin(delta), math.cos(delta), math.cos(2 * delta)
        ww1, ww2 = w1 * w1, w2 * w2

        # Calculate a1
        a1 = ((-G * (2 * m1 + m2) * math.sin(theta1)
               - m2 * G * math.sin(theta1 - 2 * theta2)
               - 2 * sin_d * m2 * (ww2 * L2 + ww1 * L1 * cos_d))
              / (L1 * (2 * m1 + m2 - m2 * cos_2d)))

        # Calculate a2
        a2 = ((2 * sin_d * (ww1 * L1 * total_m
                            + G * total_m * math.cos(theta1)
                            + ww2 * L2 * m2 * cos_d))
              / (L2 * (2 * m1 + m2 - m2 * cos_2d)))

        # Update thetas
        theta1 += w1 * step + 0.5 * a1 * step2
        theta2 += w2 * step + 0.5 * a2 * step2

        # Update omegas
        w1 += a1 * step
        w2 += a2 * step

    # Calculate position
    current_position = calculate_double_pendulum_end_point(l1, theta1, l2, theta2) + origin

    # Draw to render texture
    pr.begin_texture_mode(target)
    # Draw a transparent rectangle - smaller alpha = longer trails
    pr.draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, pr.fade(pr.BLACK, fate_alpha))

    # Draw trail
    pr.draw_circle_v(previous_position, trail_thick, pr.RED)
    pr.draw_line_ex(previous_position, current_position, trail_thick * 2, pr.RED)
    pr.end_texture_mode()

    # Update previous position
    previous_position = current_position

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.BLACK)

    # Draw trails texture
    pr.draw_texture_rec(target.texture, (0, 0, target.texture.width, -target.texture.height), (0, 0), pr.WHITE)

    # Draw double pendulum
    pr.draw_rectangle_pro((origin.x, origin.y, 10 * l1, line_thick),
                          (0, line_thick * 0.5), 90 - pr.RAD2DEG * theta1, pr.RAYWHITE)

    endpoint1 = calculate_pendulum_end_point(l1, theta1)
    pr.draw_rectangle_pro((origin.x + endpoint1.x, origin.y + endpoint1.y, 10 * l2, line_thick),
                          (0, line_thick * 0.5), 90 - pr.RAD2DEG * theta2, pr.RAYWHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
