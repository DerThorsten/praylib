"""raylib [models] example - rlgl solar system

Ported from raylib/examples/models/models_rlgl_solar_system.c (original by Ramon Santamaria, zlib license).
NOTE: This example uses [rlgl] module functionality (pseudo-OpenGL 1.1 style coding)
"""
import math

import praylib as pr
from praylib import rlgl


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

SUN_RADIUS = 4.0
EARTH_RADIUS = 0.6
EARTH_ORBIT_RADIUS = 8.0
MOON_RADIUS = 0.16
MOON_ORBIT_RADIUS = 1.5

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [models] example - rlgl solar system")

# Define the camera to look into our 3d world
camera = pr.Camera(
    position=(16.0, 16.0, 16.0),
    target=(0.0, 0.0, 0.0),
    up=(0.0, 1.0, 0.0),
    fovy=45.0,
    projection=pr.CAMERA_PERSPECTIVE,
)

rotation_speed = 0.2  # General system rotation speed

earth_rotation = 0.0  # Rotation of earth around itself (days) in degrees
earth_orbit_rotation = 0.0  # Rotation of earth around the Sun (years) in degrees
moon_rotation = 0.0  # Rotation of moon around itself
moon_orbit_rotation = 0.0  # Rotation of moon around earth in degrees


def _sphere_vertices(rings=16, slices=16):
    """Unit sphere triangles (computed once instead of every frame as in the C code)"""
    def vertex(i, j):
        ring = math.radians(270 + (180.0 / (rings + 1)) * i)
        slice_ = math.radians(j * 360.0 / slices)
        return (math.cos(ring) * math.sin(slice_), math.sin(ring), math.cos(ring) * math.cos(slice_))

    vertices = []
    for i in range(rings + 2):
        for j in range(slices):
            vertices += [vertex(i, j), vertex(i + 1, j + 1), vertex(i + 1, j),
                         vertex(i, j), vertex(i, j + 1), vertex(i + 1, j + 1)]
    return vertices


SPHERE_VERTICES = _sphere_vertices()


def draw_sphere_basic(color):
    """Draw sphere without any matrix transformation
    NOTE: Sphere is drawn in world position ( 0, 0, 0 ) with radius 1.0f"""
    # Make sure there is enough space in the internal render batch
    # buffer to store all required vertex, batch is reseted if required
    rlgl.check_render_batch_limit(len(SPHERE_VERTICES))

    rlgl.begin(rlgl.RL_TRIANGLES)
    rlgl.color4ub(color.r, color.g, color.b, color.a)
    for x, y, z in SPHERE_VERTICES:
        rlgl.vertex3f(x, y, z)
    rlgl.end()


pr.set_target_fps(60)


def frame(dt):
    global earth_rotation, earth_orbit_rotation, moon_rotation, moon_orbit_rotation

    # Update
    earth_rotation += 5.0 * rotation_speed
    earth_orbit_rotation += 365 / 360.0 * (5.0 * rotation_speed) * rotation_speed
    moon_rotation += 2.0 * rotation_speed
    moon_orbit_rotation += 8.0 * rotation_speed

    # Draw
    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_mode_3d(camera)

    rlgl.push_matrix()
    rlgl.scalef(SUN_RADIUS, SUN_RADIUS, SUN_RADIUS)  # Scale Sun
    draw_sphere_basic(pr.GOLD)  # Draw the Sun
    rlgl.pop_matrix()

    rlgl.push_matrix()
    rlgl.rotatef(earth_orbit_rotation, 0.0, 1.0, 0.0)  # Rotation for Earth orbit around Sun
    rlgl.translatef(EARTH_ORBIT_RADIUS, 0.0, 0.0)  # Translation for Earth orbit

    rlgl.push_matrix()
    rlgl.rotatef(earth_rotation, 0.25, 1.0, 0.0)  # Rotation for Earth itself
    rlgl.scalef(EARTH_RADIUS, EARTH_RADIUS, EARTH_RADIUS)  # Scale Earth
    draw_sphere_basic(pr.BLUE)  # Draw the Earth
    rlgl.pop_matrix()

    rlgl.rotatef(moon_orbit_rotation, 0.0, 1.0, 0.0)  # Rotation for Moon orbit around Earth
    rlgl.translatef(MOON_ORBIT_RADIUS, 0.0, 0.0)  # Translation for Moon orbit
    rlgl.rotatef(moon_rotation, 0.0, 1.0, 0.0)  # Rotation for Moon itself
    rlgl.scalef(MOON_RADIUS, MOON_RADIUS, MOON_RADIUS)  # Scale Moon
    draw_sphere_basic(pr.LIGHTGRAY)  # Draw the Moon
    rlgl.pop_matrix()

    # Some reference elements (not affected by previous matrix transformations)
    pr.draw_circle_3d((0.0, 0.0, 0.0), EARTH_ORBIT_RADIUS, (1, 0, 0), 90.0, pr.fade(pr.RED, 0.5))
    pr.draw_grid(20, 1.0)

    pr.end_mode_3d()

    pr.draw_text("EARTH ORBITING AROUND THE SUN!", 400, 10, 20, pr.MAROON)
    pr.draw_fps(10, 10)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
