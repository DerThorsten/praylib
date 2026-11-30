"""raygui, without the Gui prefix: gui.button(rect, "ok"), gui.slider(...).

Controls that change a value (C: a pointer argument) return it, after the
control's own result: `result, checked = gui.check_box(rect, "on", checked)`.
"""

from ._praylib.raygui import *  # noqa: F401,F403
