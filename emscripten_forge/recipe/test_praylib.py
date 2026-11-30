def test_import():
    import praylib

    assert praylib.is_web()


def test_image_without_window():
    from praylib import raylib as rl

    image = rl.gen_image_color(8, 4, rl.RED)
    assert (image.width, image.height) == (8, 4)
    rl.unload_image(image)


def test_window():
    """A window on the canvas of the stock pyjs runtime (GLFW, main thread)."""
    import pyjs
    from praylib import raylib as rl

    if not pyjs.js.Reflect.has(pyjs.js.globalThis, "document"):
        print("skip test_window: no document (worker)")
        return
    canvas = pyjs.js.document.createElement("canvas")
    canvas.id = "canvas"
    pyjs.js.document.body.appendChild(canvas)
    pyjs.set_canvas(canvas)

    rl.init_window(64, 48, "praylib")
    assert rl.is_window_ready()
    for _ in range(2):
        rl.begin_drawing()
        rl.clear_background(rl.RED)
        rl.draw_rectangle(8, 8, 16, 16, rl.BLUE)
        rl.end_drawing()
    assert (rl.get_screen_width(), rl.get_screen_height()) == (64, 48)
    rl.close_window()
