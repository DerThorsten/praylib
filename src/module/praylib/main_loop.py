from time import perf_counter

from .raylib import close_window, window_should_close

try:
    import pyjs
except ImportError:
    pyjs = None


def set_main_loop_callback(func):
    """Call `func(dt)` once per frame.

    Natively this loops until the window should close, then closes it. In the
    browser it returns at once: the frames come from the browser
    (requestAnimationFrame).
    """
    if pyjs is not None:
        pyjs.set_main_loop_callback(func, 0)
        return
    last_t = perf_counter()
    while not window_should_close():
        curr_t = perf_counter()
        func(curr_t - last_t)
        last_t = curr_t
    close_window()
