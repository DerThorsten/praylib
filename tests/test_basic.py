import praylib
from praylib import raylib as rl


def test_import():
    assert not praylib.is_web()


def test_structs():
    v = rl.Vector2(3, 4)
    assert v.length() == 5
    assert rl.RED.r == 230


def test_image_without_window():
    image = rl.gen_image_color(8, 4, rl.RED)
    assert (image.width, image.height) == (8, 4)
    rl.unload_image(image)
