"""raylib [shaders] example - multi sample2d

Ported from raylib/examples/shaders/shaders_multi_sample2d.c (original by Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

GLSL_VERSION = "300es" if pr.is_web() else "330"  # WebGL2: GLSL ES 3.00
RESOURCES = Path(__file__).parent / "resources" / "shaders"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450

pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - multi sample2d")

im_red = pr.gen_image_color(800, 450, (255, 0, 0, 255))
tex_red = pr.load_texture_from_image(im_red)
pr.unload_image(im_red)

im_blue = pr.gen_image_color(800, 450, (0, 0, 255, 255))
tex_blue = pr.load_texture_from_image(im_blue)
pr.unload_image(im_blue)

shader = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/color_mix.fs"))

# Get an additional sampler2D location to be enabled on drawing
tex_blue_loc = pr.get_shader_location(shader, "texture1")

# Get shader uniform for divider
divider_loc = pr.get_shader_location(shader, "divider")
divider_value = 0.5

pr.set_target_fps(60)


def frame(dt):
    global divider_value
    if pr.is_key_down(pr.KEY_RIGHT):
        divider_value += 0.01
    elif pr.is_key_down(pr.KEY_LEFT):
        divider_value -= 0.01
    divider_value = min(max(divider_value, 0.0), 1.0)

    pr.set_shader_value(shader, divider_loc, divider_value, pr.SHADER_UNIFORM_FLOAT)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    pr.begin_shader_mode(shader)
    # WARNING: Additional textures (sampler2D) are enabled for ALL draw calls in the batch,
    # but end_shader_mode() forces batch drawing and resets active textures, this way
    # other textures (sampler2D) can be activated on consequent drawings (if required)
    # The downside of this approach is that set_shader_value() must be called inside the loop,
    # to be set again after every end_shader_mode() reset
    pr.set_shader_value_texture(shader, tex_blue_loc, tex_blue)

    # We are drawing tex_red using default [sampler2D texture0] but
    # an additional texture unit is enabled for tex_blue [sampler2D texture1]
    pr.draw_texture(tex_red, 0, 0, pr.WHITE)
    pr.end_shader_mode()  # Texture sampler2D is reset, needs to be set again for next frame

    pr.draw_text("Use KEY_LEFT/KEY_RIGHT to move texture mixing in shader!", 80, pr.get_screen_height() - 40, 20,
                 pr.RAYWHITE)
    pr.end_drawing()


pr.set_main_loop_callback(frame)
