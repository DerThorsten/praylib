"""raylib [shaders] example - color correction

Ported from raylib/examples/shaders/shaders_color_correction.c (original by Jordi Santonja, zlib license).
"""
from pathlib import Path

import praylib as pr
from praylib import gui

RESOURCES = Path(__file__).parent / "resources" / "shaders"
RESOURCES_OWN = Path(__file__).parent / "resources" / "shaders_color_correction"
GLSL_VERSION = "300es" if pr.is_web() else "330"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [shaders] example - color correction")

textures = [
    pr.load_texture(str(RESOURCES / "parrots.png")),
    pr.load_texture(str(RESOURCES_OWN / "cat.png")),
    pr.load_texture(str(RESOURCES / "mandrill.png")),
    pr.load_texture(str(RESOURCES / "fudesumi.png")),
]

shdr_color_correction = pr.load_shader(None, str(RESOURCES / f"shaders/glsl{GLSL_VERSION}/color_correction.fs"))

image_index = 0
reset_button_clicked = False

contrast = 0.0
saturation = 0.0
brightness = 0.0

# Get shader locations
contrast_loc = pr.get_shader_location(shdr_color_correction, "contrast")
saturation_loc = pr.get_shader_location(shdr_color_correction, "saturation")
brightness_loc = pr.get_shader_location(shdr_color_correction, "brightness")

pr.set_target_fps(60)


def frame(dt):
    global image_index, reset_button_clicked, contrast, saturation, brightness

    # Select texture to draw
    for i, key in enumerate((pr.KEY_ONE, pr.KEY_TWO, pr.KEY_THREE, pr.KEY_FOUR)):
        if pr.is_key_pressed(key):
            image_index = i
            break

    # Reset values to 0
    if pr.is_key_pressed(pr.KEY_R) or reset_button_clicked:
        contrast = saturation = brightness = 0.0

    # Send the values to the shader
    pr.set_shader_value(shdr_color_correction, contrast_loc, contrast, pr.SHADER_UNIFORM_FLOAT)
    pr.set_shader_value(shdr_color_correction, saturation_loc, saturation, pr.SHADER_UNIFORM_FLOAT)
    pr.set_shader_value(shdr_color_correction, brightness_loc, brightness, pr.SHADER_UNIFORM_FLOAT)

    pr.begin_drawing()
    pr.clear_background(pr.RAYWHITE)

    texture = textures[image_index]
    pr.begin_shader_mode(shdr_color_correction)
    pr.draw_texture(texture, 580 // 2 - texture.width // 2, pr.get_screen_height() // 2 - texture.height // 2, pr.WHITE)
    pr.end_shader_mode()

    pr.draw_line(580, 0, 580, pr.get_screen_height(), (218, 218, 218, 255))
    pr.draw_rectangle(580, 0, pr.get_screen_width(), pr.get_screen_height(), (232, 232, 232, 255))

    # Draw UI info text
    pr.draw_text("Color Correction", 585, 40, 20, pr.GRAY)

    pr.draw_text("Picture", 602, 75, 10, pr.GRAY)
    pr.draw_text("Press [1] - [4] to Change Picture", 600, 230, 8, pr.GRAY)
    pr.draw_text("Press [R] to Reset Values", 600, 250, 8, pr.GRAY)

    # Draw GUI controls
    _, image_index = gui.toggle_group((645, 70, 20, 20), "1;2;3;4", image_index)

    _, contrast = gui.slider_bar((645, 100, 120, 20), "Contrast", f"{contrast:.0f}", contrast, -100.0, 100.0)
    _, saturation = gui.slider_bar((645, 130, 120, 20), "Saturation", f"{saturation:.0f}", saturation, -100.0, 100.0)
    _, brightness = gui.slider_bar((645, 160, 120, 20), "Brightness", f"{brightness:.0f}", brightness, -100.0, 100.0)

    reset_button_clicked = gui.button((645, 190, 40, 20), "Reset")

    pr.draw_fps(710, 10)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
