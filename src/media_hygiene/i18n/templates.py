"""Jinja environments whose `_()` uses the active language (reports, config.toml)."""

from __future__ import annotations

from typing import Final

from jinja2 import ChoiceLoader, Environment, PackageLoader, select_autoescape

from media_hygiene.i18n import _, ngettext
from media_hygiene.i18n.page_tags import PageTags, page_json
from media_hygiene.review.dev_reload import enabled
from media_hygiene.review.nonce import NONCE_MARK
from media_hygiene.theme import avatar_data_uri, theme_tokens

# The fragments every local page includes (the "⌂ Home" link): found from any package.
_SHARED_PAGES: Final = "media_hygiene.review"


def translated_environment(package: str, escaped: tuple[str, ...]) -> Environment:
    """Create a Jinja environment loading `<package>/templates`, translated.

    A template not found there is looked for among the pages' shared fragments.

    Args:
        package: The package holding a `templates` directory.
        escaped: Template extensions to HTML-escape (none for plain text such as TOML).

    Returns:
        The environment.
    """
    environment = Environment(
        loader=ChoiceLoader(
            (
                PackageLoader(package, "templates"),
                PackageLoader(_SHARED_PAGES, "templates"),
            )
        ),
        autoescape=select_autoescape(enabled_extensions=escaped),
        extensions=["jinja2.ext.i18n", PageTags],
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    environment.filters["tojson"] = (
        page_json  # a script's data stays in its page (0672)
    )
    environment.globals["theme_tokens"] = theme_tokens
    environment.globals["avatar_data_uri"] = avatar_data_uri
    environment.globals["dev_reload"] = enabled  # 0771: developer only
    environment.globals["page_nonce"] = NONCE_MARK  # replaced per answer (0671)
    # The language of each render, not of the creation: a page drawn again after the
    # language picked on a page (0644) follows it.
    # pylint: disable-next=no-member
    environment.install_gettext_callables(  # type: ignore[attr-defined]
        _, ngettext, newstyle=True
    )
    return environment
