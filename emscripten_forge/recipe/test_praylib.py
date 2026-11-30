def test_import():
    import praylib

    assert praylib.is_web()


def test_opengl_es3():
    """raylib-static built for OpenGL ES 3 / WebGL2: the examples' shaders are GLSL ES 3.00"""
    from praylib import rlgl

    assert rlgl.get_version() == rlgl.RL_OPENGL_ES_30


def test_image_without_window():
    from praylib import raylib as rl

    image = rl.gen_image_color(8, 4, rl.RED)
    assert (image.width, image.height) == (8, 4)
    rl.unload_image(image)


def test_struct_from_tuple():
    from praylib import raylib as rl

    assert rl.Vector2((1, 2)) == rl.Vector2(1, 2)


def test_implicit_conversion():
    from praylib import raymath
    from praylib import raylib as rl

    assert raymath.vector2_add((1, 2), (3, 4)) == rl.Vector2(4, 6)


def test_array_argument():
    from praylib import raylib as rl

    square = [(0, 0), (2, 0), (2, 2), (0, 2)]
    assert rl.check_collision_point_poly(rl.Vector2(1, 1), square)


def test_gui_without_window():
    from praylib import gui

    assert gui.icon_text(gui.ICON_NONE, None) is not None


def test_window():
    """A window on the canvas of the stock pyjs runtime (GLFW, main thread)."""
    import pyjs
    from praylib import gui, raymath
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
        rl.draw_triangle_fan([(32, 32), (48, 32), (40, 44)], rl.GREEN)
        pressed = gui.button((4, 28, 24, 12), "ok")
        _, checked = gui.check_box((4, 4, 8, 8), None, True)
        assert pressed == 0 and checked
        rl.end_drawing()
    assert raymath.vector2_add((1, 2), (3, 4)) == rl.Vector2(4, 6)
    assert (rl.get_screen_width(), rl.get_screen_height()) == (64, 48)
    rl.close_window()
