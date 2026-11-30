from ._praylib.raylib import *  # noqa: F401,F403
from ._colors import *  # noqa: F401,F403
from ._praylib import is_web as _is_web

if _is_web():
    # in the browser the frames come from the browser (set_main_loop_callback):
    # raylib's frame waiting would busy-wait inside each frame, and
    # WindowShouldClose() sleeps (needs ASYNCIFY, aborts without it)
    def set_target_fps(fps):  # noqa: F811
        """Set target FPS: the browser paces the frames, nothing to do"""

    def window_should_close():  # noqa: F811
        """Check if application should close: never in the browser"""
        return False
