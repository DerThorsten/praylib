from ._praylib.raylib import *  # noqa: F401,F403
from ._colors import *  # noqa: F401,F403
from ._praylib import is_web as _is_web
from ._praylib.raylib import _clear_audio_callbacks

if not _is_web():
    import atexit

    # the audio thread must not call python callbacks of a finalizing interpreter
    atexit.register(_clear_audio_callbacks)
else:
    # in the browser the frames come from the browser (set_main_loop_callback):
    # raylib's frame waiting would busy-wait inside each frame, and
    # WindowShouldClose() sleeps (needs ASYNCIFY, aborts without it)
    def set_target_fps(fps):  # noqa: F811
        """Set target FPS: the browser paces the frames, nothing to do"""

    def window_should_close():  # noqa: F811
        """Check if application should close: never in the browser"""
        return False

    # fullscreen: the page's (praylib.deploy: the stage with the scaled canvas goes
    # fullscreen, globalThis.praylibFullscreen); on another page raylib's own
    from ._praylib import raylib as _raylib

    def _page_fullscreen():
        import pyjs

        scope = pyjs.js.globalThis
        return scope.praylibFullscreen if pyjs.js.Reflect.has(scope, "praylibFullscreen") else None

    def toggle_fullscreen():  # noqa: F811
        """Toggle window state: fullscreen/windowed (the browser wants a click or key press shortly before)"""
        page = _page_fullscreen()
        page.toggle() if page else _raylib.toggle_fullscreen()

    toggle_borderless_windowed = toggle_fullscreen  # noqa: F811

    def is_window_fullscreen():  # noqa: F811
        """Check if window is currently fullscreen"""
        page = _page_fullscreen()
        return bool(page.active()) if page else _raylib.is_window_fullscreen()
