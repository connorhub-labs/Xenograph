"""Jinja2 setup for the website: one Environment over site/templates/, autoescape on.

Pages are built by site/build_site.py and site/browse.py, which prepare plain context dicts and call
Site.render("page-type.html", **context). Markup lives in site/templates/ (see site/templates/README.md).

  render(name, **ctx)            -> Markup (safe to embed in another template or pass to Site.page as a body)
  macro(file, name, *a, **kw)    -> Markup from one macro in templates/macros/<file>.html

Autoescape is on for everything. Text from records is escaped; only HTML that a template or a helper built
itself (a Markup value, or a string run through |safe) is written as is.
"""
from __future__ import annotations

import os

import jinja2
from markupsafe import Markup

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


class Renderer:
    def __init__(self, filters=None, extra_globals=None):
        self.env = make_env(filters, extra_globals)

    def render(self, name, **ctx) -> Markup:
        return Markup(self.env.get_template(name).render(**ctx))

    def macro(self, file, name, *args, **kwargs) -> Markup:
        mod = self.env.get_template(f"macros/{file}.html").module
        return Markup(getattr(mod, name)(*args, **kwargs))
