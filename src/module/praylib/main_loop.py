import sys
import traceback
from time import perf_counter

from .raylib import close_window, window_should_close

try:
    import pyjs
except ImportError:
    pyjs = None


def _report(text):
    """an error in a frame: printed, and shown by the page (praylib.deploy's editor)"""
    print(text, file=sys.stderr)
    if pyjs.js.Reflect.has(pyjs.js.globalThis, "praylibError"):
        pyjs.js.globalThis.praylibError(text)


def set_main_loop_callback(func):
    """Call `func(dt)` once per frame.

    Natively this loops until the window should close, then closes it. In the
    browser it returns at once: the frames come from the browser
    (requestAnimationFrame). An error in a frame stops the loop there.
    """
    last_t = perf_counter()
    if pyjs is not None:
        # dt measured here as natively (from this call on, also after a restart)
        def frame(_):
            nonlocal last_t
            now = perf_counter()
            try:
                func(now - last_t)
            except Exception:
                pyjs.cancel_main_loop()
                _report(traceback.format_exc())
            last_t = now

        pyjs.set_main_loop_callback(frame, 0)
        return
    while not window_should_close():
        curr_t = perf_counter()
        func(curr_t - last_t)
        last_t = curr_t
    close_window()
