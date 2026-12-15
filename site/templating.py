"""Jinja2 setup for the website: one Environment over site/templates/, autoescape on.

Pages are built by site/build_site.py and site/browse.py, which prepare plain context dicts and call
Site.render("page-type.html", **context). Markup lives in site/templates/ (see site/templates/README.md).

  render(name, **ctx)            -> Html (safe to embed in another template or pass to Site.page as a body)
  macro(file, name, *a, **kw)    -> Html from one macro in templates/macros/<file>.html

Autoescape is on for everything. Text from records is escaped; only HTML that a template or a helper built
itself (an Html value, or a string run through |safe) is written as is.
"""
from __future__ import annotations

import os

import jinja2

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(HERE, "templates")


def make_env(filters=None, extra_globals=None):
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(TEMPLATE_DIR),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=False,
        undefined=jinja2.StrictUndefined,
    )
    env.filters.update(filters or {})
    env.globals.update(extra_globals or {})
    return env


class Html(str):
    """HTML a template or helper built itself. A plain str subclass (so `a + b` and f-strings behave exactly as
    with str, unlike markupsafe.Markup, which would escape the other operand) that Jinja's autoescape leaves alone
    through the __html__ protocol."""
    __slots__ = ()

    def __html__(self):
        return self


class Renderer:
    def __init__(self, filters=None, extra_globals=None):
        self.env = make_env(filters, extra_globals)
        self._modules = {}

    def render(self, name, **ctx) -> Html:
        return Html(self.env.get_template(name).render(**ctx))

    def macro(self, file, name, *args, **kwargs) -> Html:
        mod = self._modules.get(file)
        if mod is None:
            mod = self._modules[file] = self.env.get_template(f"macros/{file}.html").make_module()
        return Html(getattr(mod, name)(*args, **kwargs))
