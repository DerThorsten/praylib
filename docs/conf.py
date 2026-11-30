# Sphinx configuration of the praylib docs (pixi run docs)
import sys
from pathlib import Path

# the in-place build (pixi run build): for the API reference
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src" / "module"))

project = "praylib"
author = "Thorsten Beier"
copyright = "2026, Thorsten Beier"

extensions = ["myst_parser", "sphinx.ext.autodoc"]
myst_enable_extensions = ["colon_fence"]
source_suffix = {".md": "markdown", ".rst": "restructuredtext"}
exclude_patterns = ["_build"]

autodoc_member_order = "bysource"
# (sphinx 9: custom documenters, see setup(), need the class based autodoc)
autodoc_use_legacy_class_based = True
autodoc_default_options = {"members": True, "undoc-members": True}


def setup(app):
    # nanobind's functions (type nb_func) are neither python functions nor
    # builtins: autodoc skips them unless told; their signature is the first
    # line of their docstring (autodoc_docstring_signature)
    from sphinx.ext.autodoc import FunctionDocumenter

    class NanobindFunctionDocumenter(FunctionDocumenter):
        objtype = "nbfunction"
        directivetype = "function"
        priority = FunctionDocumenter.priority + 1

        @classmethod
        def can_document_member(cls, member, membername, isattr, parent):
            return type(member).__name__ == "nb_func"

    app.add_autodocumenter(NanobindFunctionDocumenter)

# Monokai for everything: the code (pygments) and the page (furo's colors), in
# light and dark mode alike
html_theme = "furo"
html_title = "praylib"
# runnable snippets (code blocks with :class: praylib-run): run in the docs page by
# pyjs, with praylib from the examples page the docs are part of (<docs>/../)
html_static_path = ["_static"]
html_js_files = [("runnable.js", {"type": "module"})]
html_css_files = ["runnable.css"]
# the examples page in the sidebar, under the search (_templates/sidebar/examples.html)
templates_path = ["_templates"]
html_sidebars = {
    "**": [
        "sidebar/brand.html",
        "sidebar/search.html",
        "sidebar/examples.html",
        "sidebar/scroll-start.html",
        "sidebar/navigation.html",
        "sidebar/scroll-end.html",
    ]
}
pygments_style = "monokai"
pygments_dark_style = "monokai"

MONOKAI = {
    "color-background-primary": "#272822",
    "color-background-secondary": "#1e1f1c",
    "color-background-hover": "#3e3d32",
    "color-background-hover--transparent": "#3e3d3200",
    "color-background-border": "#49483e",
    "color-background-item": "#3e3d32",
    "color-foreground-primary": "#f8f8f2",
    "color-foreground-secondary": "#cfcfc2",
    "color-foreground-muted": "#75715e",
    "color-foreground-border": "#75715e",
    "color-brand-primary": "#a6e22e",
    "color-brand-content": "#66d9ef",
    "color-brand-visited": "#ae81ff",
    "color-link": "#66d9ef",
    "color-link--hover": "#a6e22e",
    "color-link--visited": "#ae81ff",
    "color-link-underline": "#66d9ef55",
    "color-link-underline--hover": "#a6e22e",
    "color-code-background": "#1e1f1c",
    "color-code-foreground": "#e6db74",
    "color-inline-code-background": "#3e3d32",
    "color-highlighted-background": "#49483e",
    "color-highlighted-text": "#f8f8f2",
    "color-sidebar-background": "#1e1f1c",
    "color-sidebar-background-border": "#49483e",
    "color-sidebar-caption-text": "#fd971f",
    "color-sidebar-link-text": "#f8f8f2",
    "color-sidebar-link-text--top-level": "#a6e22e",
    "color-sidebar-item-background--current": "#3e3d32",
    "color-sidebar-item-background--hover": "#3e3d32",
    "color-sidebar-item-expander-background--hover": "#3e3d32",
    "color-sidebar-search-background": "#272822",
    "color-sidebar-search-border": "#49483e",
    "color-sidebar-search-foreground": "#f8f8f2",
    "color-toc-background": "#272822",
    "color-toc-title-text": "#fd971f",
    "color-toc-item-text": "#cfcfc2",
    "color-toc-item-text--hover": "#a6e22e",
    "color-toc-item-text--active": "#a6e22e",
    "color-header-background": "#1e1f1c",
    "color-header-border": "#49483e",
    "color-header-text": "#f8f8f2",
    "color-card-background": "#3e3d32",
    "color-card-border": "#49483e",
    "color-card-marginals-background": "#1e1f1c",
    "color-table-header-background": "#1e1f1c",
    "color-table-border": "#49483e",
    "color-admonition-background": "#1e1f1c",
    "color-admonition-title--note": "#66d9ef",
    "color-admonition-title-background--note": "#66d9ef22",
    "color-admonition-title--tip": "#a6e22e",
    "color-admonition-title-background--tip": "#a6e22e22",
    "color-admonition-title--warning": "#fd971f",
    "color-admonition-title-background--warning": "#fd971f22",
    "color-api-name": "#a6e22e",
    "color-api-pre-name": "#66d9ef",
    "color-api-paren": "#f8f8f2",
    "color-api-keyword": "#f92672",
    "color-api-overall": "#cfcfc2",
    "color-api-background": "#1e1f1c",
    "color-api-background-hover": "#3e3d32",
    "color-problematic": "#f92672",
}
html_theme_options = {
    "light_css_variables": MONOKAI,
    "dark_css_variables": MONOKAI,
    "source_repository": "https://github.com/DerThorsten/praylib/",
    "source_branch": "main",
    "source_directory": "docs/",
}
