"""raylib [shapes] example - simple particles

Ported from raylib/examples/shapes/shapes_simple_particles.c (original by Jordi Santonja (@JordSant), zlib license).
"""
import math
import random
from collections import deque
from dataclasses import dataclass

import praylib as pr

MAX_PARTICLES = 3000  # Max number of particles

# Particle types
WATER, SMOKE, FIRE = 0, 1, 2
PARTICLE_TYPE_NAMES = ["WATER", "SMOKE", "FIRE"]


@dataclass
class Particle:
    type: int            # Particle type (WATER, SMOKE, FIRE)
    position: pr.Vector2  # Particle position on screen
    velocity: pr.Vector2  # Particle current speed and direction
    radius: float        # Particle radius
    color: list          # Particle color [r, g, b, a]
    life_time: float = 0.0  # Particle life time
    alive: bool = True   # Particle alive: inside screen and life time


def emit_particle(particles, emitter_position, type):
    # Buffer full: no new particle
    if len(particles) >= MAX_PARTICLES - 1:
        return

    speed = random.randrange(10) / 5.0
    if type == WATER:
        radius, color = 5.0, pr.BLUE
    elif type == SMOKE:
        radius, color = 7.0, pr.GRAY
    else:
        radius, color = 10.0, pr.YELLOW
        speed /= 10.0

    direction = float(random.randrange(360))
    velocity = pr.Vector2(speed * math.cos(direction * pr.DEG2RAD), speed * math.sin(direction * pr.DEG2RAD))
    particles.append(Particle(type, pr.Vector2(emitter_position.x, emitter_position.y), velocity, radius, list(color)))


def update_particles(particles, screen_width, screen_height):
    for p in particles:
        # Update particle life and positions
        p.life_time += 1.0 / 60.0  # 60 FPS -> 1/60 seconds per frame

        if p.type == WATER:
            p.position.x += p.velocity.x
            p.velocity.y += 0.2   # Gravity
            p.position.y += p.velocity.y
        elif p.type == SMOKE:
            p.position.x += p.velocity.x
            p.velocity.y -= 0.05  # Upwards
            p.position.y += p.velocity.y
            p.radius += 0.5       # Increment radius: smoke expands
            p.color[3] = (p.color[3] - 4) % 256  # Decrement alpha: smoke fades

            # If alpha transparent, particle dies
            if p.color[3] < 4:
                p.alive = False
        elif p.type == FIRE:
            # Add a little horizontal oscillation to fire particles
            p.position.x += p.velocity.x + math.cos(p.life_time * 215.0)
            p.velocity.y -= 0.05  # Upwards
            p.position.y += p.velocity.y
            p.radius -= 0.15      # Decrement radius: fire shrinks
            p.color[1] = (p.color[1] - 3) % 256  # Decrement green: fire turns reddish starting from yellow

            # If radius too small, particle dies
            if p.radius <= 0.02:
                p.alive = False

        # Disable particle when out of screen
        c, r = p.position, p.radius
        if c.x < -r or c.x > screen_width + r or c.y < -r or c.y > screen_height + r:
            p.alive = False


def update_circular_buffer(particles):
    # Advance tail over dead particles
    while particles and not particles[0].alive:
        particles.popleft()


def draw_particles(particles):
    for p in particles:
        if p.alive:
            pr.draw_circle_v(p.position, p.radius, p.color)


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shapes] example - simple particles")

# Definition of particles: a queue (circular buffer in the C original)
particles = deque()

# Particle emitter parameters
emission_rate = -2  # Negative: on average every -X frames. Positive: particles per frame
current_type = WATER
emitter_position = pr.Vector2(SCREEN_WIDTH / 2.0, SCREEN_HEIGHT / 2.0)

pr.set_target_fps(60)


def frame(dt):
    global emission_rate, current_type, emitter_position

    # Update
    # Emit new particles: when emissionRate is 1, emit every frame
    if emission_rate < 0:
        if random.randrange(-emission_rate) == 0:
            emit_particle(particles, emitter_position, current_type)
    else:
        for _ in range(emission_rate + 1):
            emit_particle(particles, emitter_position, current_type)

    # Update the parameters of each particle
    update_particles(particles, SCREEN_WIDTH, SCREEN_HEIGHT)

    # Remove dead particles from the circular buffer
    update_circular_buffer(particles)

    # Change Particle Emission Rate (UP/DOWN arrows)
    if pr.is_key_pressed(pr.KEY_UP):
        emission_rate += 1
    if pr.is_key_pressed(pr.KEY_DOWN):
        emission_rate -= 1

    # Change Particle Type (LEFT/RIGHT arrows)
    if pr.is_key_pressed(pr.KEY_RIGHT):
        current_type = (current_type + 1) % 3
    if pr.is_key_pressed(pr.KEY_LEFT):
        current_type = (current_type - 1) % 3

    if pr.is_mouse_button_down(pr.MOUSE_BUTTON_LEFT):
        emitter_position = pr.get_mouse_position()

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    # Call the function with a loop to draw all particles
    draw_particles(particles)

    # Draw UI and Instructions
    pr.draw_rectangle(5, 5, 315, 75, pr.fade(pr.SKYBLUE, 0.5))
    pr.draw_rectangle_lines(5, 5, 315, 75, pr.BLUE)

    pr.draw_text("CONTROLS:", 15, 15, 10, pr.BLACK)
    pr.draw_text("UP/DOWN: Change Particle Emission Rate", 15, 35, 10, pr.BLACK)
    pr.draw_text("LEFT/RIGHT: Change Particle Type (Water, Smoke, Fire)", 15, 55, 10, pr.BLACK)

    type_name = PARTICLE_TYPE_NAMES[current_type]
    if emission_rate < 0:
        pr.draw_text(f"Particles every {-emission_rate} frames | Type: {type_name}", 15, 95, 10, pr.DARKGRAY)
    else:
        pr.draw_text(f"{emission_rate + 1} Particles per frame | Type: {type_name}", 15, 95, 10, pr.DARKGRAY)

    pr.draw_fps(SCREEN_WIDTH - 80, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
