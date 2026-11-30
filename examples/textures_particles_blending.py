"""raylib [textures] example - particles blending

Ported from raylib/examples/textures/textures_particles_blending.c (original by Ramon Santamaria, zlib license).
"""
from dataclasses import dataclass
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
MAX_PARTICLES = 200


@dataclass
class Particle:
    position: pr.Vector2
    color: pr.Color
    alpha: float
    size: float
    rotation: float
    active: bool = False  # NOTE: Use it to activate/deactive particle


pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - particles blending")

# Particles pool, reuse them!
mouse_tail = [
    Particle(position=pr.Vector2(0, 0),
             color=pr.Color(pr.get_random_value(0, 255), pr.get_random_value(0, 255), pr.get_random_value(0, 255), 255),
             alpha=1.0,
             size=pr.get_random_value(1, 30) / 20.0,
             rotation=pr.get_random_value(0, 360))
    for _ in range(MAX_PARTICLES)
]

gravity = 3.0

smoke = pr.load_texture(str(RESOURCES / "spark_flame.png"))

blending = pr.BLEND_ALPHA

pr.set_target_fps(60)


def frame(dt):
    global blending

    # Activate one particle every frame and Update active particles
    # NOTE: Particles initial position should be mouse position when activated
    # NOTE: Particles fall down with gravity and rotation... and disappear after 2 seconds (alpha = 0)
    # NOTE: When a particle disappears, active = False and it can be reused
    for p in mouse_tail:
        if not p.active:
            p.active = True
            p.alpha = 1.0
            p.position = pr.get_mouse_position()
            break

    for p in mouse_tail:
        if p.active:
            p.position.y += gravity / 2
            p.alpha -= 0.005

            if p.alpha <= 0.0:
                p.active = False

            p.rotation += 2.0

    if pr.is_key_pressed(pr.KEY_SPACE):
        blending = pr.BLEND_ADDITIVE if blending == pr.BLEND_ALPHA else pr.BLEND_ALPHA

    pr.begin_drawing()
    pr.clear_background(pr.DARKGRAY)

    pr.begin_blend_mode(blending)

    # Draw active particles
    for p in mouse_tail:
        if p.active:
            w, h = smoke.width * p.size, smoke.height * p.size
            pr.draw_texture_pro(smoke, (0, 0, smoke.width, smoke.height), (p.position.x, p.position.y, w, h),
                                (w / 2, h / 2), p.rotation, pr.fade(p.color, p.alpha))

    pr.end_blend_mode()

    pr.draw_text("PRESS SPACE to CHANGE BLENDING MODE", 180, 20, 20, pr.BLACK)

    if blending == pr.BLEND_ALPHA:
        pr.draw_text("ALPHA BLENDING", 290, SCREEN_HEIGHT - 40, 20, pr.BLACK)
    else:
        pr.draw_text("ADDITIVE BLENDING", 280, SCREEN_HEIGHT - 40, 20, pr.RAYWHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
