"""raylib [textures] example - image channel

Ported from raylib/examples/textures/textures_image_channel.c
(original by Bruno Cabral and Ramon Santamaria, zlib license).
"""
from pathlib import Path

import praylib as pr

RESOURCES = Path(__file__).parent / "resources" / "textures"
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 450
pr.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "raylib [textures] example - image channel")

fudesumi_image = pr.load_image(str(RESOURCES / "fudesumi.png"))

image_alpha = pr.image_from_channel(fudesumi_image, 3)
pr.image_alpha_mask(image_alpha, image_alpha)

image_red = pr.image_from_channel(fudesumi_image, 0)
pr.image_alpha_mask(image_red, image_alpha)

image_green = pr.image_from_channel(fudesumi_image, 1)
pr.image_alpha_mask(image_green, image_alpha)

image_blue = pr.image_from_channel(fudesumi_image, 2)
pr.image_alpha_mask(image_blue, image_alpha)

background_image = pr.gen_image_checked(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_WIDTH // 20, SCREEN_HEIGHT // 20,
                                        pr.ORANGE, pr.YELLOW)

fudesumi_texture = pr.load_texture_from_image(fudesumi_image)
texture_alpha = pr.load_texture_from_image(image_alpha)
texture_red = pr.load_texture_from_image(image_red)
texture_green = pr.load_texture_from_image(image_green)
texture_blue = pr.load_texture_from_image(image_blue)
background_texture = pr.load_texture_from_image(background_image)

fudesumi_rec = pr.Rectangle(0, 0, fudesumi_image.width, fudesumi_image.height)

fudesumi_pos = pr.Rectangle(50, 10, fudesumi_image.width * 0.8, fudesumi_image.height * 0.8)
red_pos = pr.Rectangle(410, 10, fudesumi_pos.width / 2, fudesumi_pos.height / 2)
green_pos = pr.Rectangle(600, 10, fudesumi_pos.width / 2, fudesumi_pos.height / 2)
blue_pos = pr.Rectangle(410, 230, fudesumi_pos.width / 2, fudesumi_pos.height / 2)
alpha_pos = pr.Rectangle(600, 230, fudesumi_pos.width / 2, fudesumi_pos.height / 2)

for img in (fudesumi_image, image_alpha, image_red, image_green, image_blue, background_image):
    pr.unload_image(img)

pr.set_target_fps(60)


def frame(dt):
    pr.begin_drawing()

    pr.draw_texture(background_texture, 0, 0, pr.WHITE)
    pr.draw_texture_pro(fudesumi_texture, fudesumi_rec, fudesumi_pos, (0, 0), 0, pr.WHITE)

    pr.draw_texture_pro(texture_red, fudesumi_rec, red_pos, (0, 0), 0, pr.RED)
    pr.draw_texture_pro(texture_green, fudesumi_rec, green_pos, (0, 0), 0, pr.GREEN)
    pr.draw_texture_pro(texture_blue, fudesumi_rec, blue_pos, (0, 0), 0, pr.BLUE)
    pr.draw_texture_pro(texture_alpha, fudesumi_rec, alpha_pos, (0, 0), 0, pr.WHITE)

    pr.end_drawing()


pr.set_main_loop_callback(frame)
