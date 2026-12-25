"""`{% script "name" %}` and `{% style "name" %}`: a page's code sent as a file (0672).

The code between the tags becomes a file the browser keeps (`review/page_files`), at the
same place in the page, so in the same order and the same global scope as the inline
`<script>` it replaces. Each `{{ … | tojson }}` inside a `script` is data of the page:
its value is written in the page, `mhData.<name>[n]`, and the file holds that name only.
Nothing else of the page may be written in the code (`tests/unit/test_page_files.py`).
A page opened from the disk (a report), or run by the TV's browser, keeps plain
`<script>` and `<style>` tags.
"""

from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Final, override

from jinja2 import nodes, pass_context
from jinja2.ext import Extension
from jinja2.utils import htmlsafe_json_dumps
from markupsafe import Markup

from media_hygiene.review.nonce import NONCE_MARK
from media_hygiene.review.page_files import page_file

if TYPE_CHECKING:
    from collections.abc import Callable

    from jinja2.parser import Parser
    from jinja2.runtime import Context

DATA: Final = "mhData"  # `window.mhData`: each script's values, by its name


@dataclass(frozen=True, slots=True)
class _Data:
    """The values a script being drawn takes from its page."""

    name: str
    values: list[str] = field(default_factory=list)

    def kept(self, value: str) -> Markup:
        """Keep a value for the page.

        Args:
            value: Its JSON.

        Returns:
            What the script reads instead.
        """
        self.values.append(value)
        index = len(self.values) - 1
        return Markup(f"{DATA}.{self.name}[{index}]")  # noqa: S704  # no value in it


_DRAWN: ContextVar[_Data | None] = ContextVar("script_drawn", default=None)


# `pass_context`: never computed when a template is compiled, in a script or not.
@pass_context
def page_json(context: Context, value: object, indent: int | None = None) -> Markup:
    """The `tojson` filter; inside `{% script %}`, the value stays in the page.

    Args:
        context: The template's.
        value: What to write.
        indent: Spaces per level, outside a script only.

    Returns:
        Its JSON, safe in HTML; inside a script, the name it is read by.
    """
    drawn = _DRAWN.get()
    dumps = context.environment.policies["json.dumps_function"]
    options = dict(context.environment.policies["json.dumps_kwargs"])
    if drawn is not None:
        return drawn.kept(htmlsafe_json_dumps(value, dumps=dumps, **options))
    if indent is not None:
        options["indent"] = indent
    return htmlsafe_json_dumps(value, dumps=dumps, **options)


class PageTags(Extension):
    """The `script` and `style` tags."""

    tags = {"script", "style"}  # noqa: RUF012  # Jinja's own attribute, a set

    @override
    def parse(self, parser: Parser) -> nodes.Node:
        """Read a tag, its name and what it holds.

        Args:
            parser: At the tag.

        Returns:
            A call of `_script` or `_style` with the code.
        """
        tag = next(parser.stream)
        name = nodes.Const(parser.stream.expect("string").value)
        body = parser.parse_statements((f"name:end{tag.value}",), drop_needle=True)
        call = self.call_method(f"_{tag.value}", [name])
        return nodes.CallBlock(call, [], [], body).set_lineno(tag.lineno)

    @staticmethod
    def _script(name: str, caller: Callable[[], Any]) -> Markup:
        """A script as a file, its data written in the page before it.

        Args:
            name: Its name, one word: `mhData.<name>`.
            caller: Draws its code.

        Returns:
            The tags.
        """
        data = _Data(name)
        token = _DRAWN.set(data)
        try:
            code = str(caller())
        finally:
            _DRAWN.reset(token)
        path = page_file(name, ".js", code)
        lines = ",\n".join(data.values)
        given = (
            f'<script nonce="{NONCE_MARK}">(window.{DATA} = window.{DATA} || {{}})'
            f".{name} = [\n{lines}\n];</script>\n"
            if data.values
            else ""
        )
        return Markup(  # noqa: S704  # a template's code, its values by `tojson`
            f'{given}<script nonce="{NONCE_MARK}" src="{path}"></script>\n'
        )

    @staticmethod
    def _style(name: str, caller: Callable[[], Any]) -> Markup:
        """A style as a file; nothing for a page without rules of its own.

        Args:
            name: Its name.
            caller: Draws its rules.

        Returns:
            The tag.
        """
        rules = str(caller())
        if not rules.strip():
            return Markup()
        path = page_file(name, ".css", rules)
        return Markup(  # noqa: S704  # the rules of a template
            f'<link rel="stylesheet" nonce="{NONCE_MARK}" href="{path}">\n'
        )
