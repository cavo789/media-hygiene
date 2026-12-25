"""The pages' scripts and styles as files (0672): no data in them, names, doors, CSP."""

from __future__ import annotations

import asyncio
import re
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

import pytest
from jinja2 import DictLoader, nodes

from media_hygiene.constants import Locale
from media_hygiene.i18n import using
from media_hygiene.i18n.templates import translated_environment
from media_hygiene.places.app import PAGE_POLICY
from media_hygiene.review.doors import Door
from media_hygiene.review.home_assets import asset_response
from media_hygiene.review.http import ContentType, Request, Response
from media_hygiene.review.lan import LanAccess
from media_hygiene.review.lan_app import LanApp
from media_hygiene.review.nonce import (
    NONCE_MARK,
    REPORT_POLICY,
    REVIEW_POLICY,
    sealed,
)
from media_hygiene.review.page_files import KEPT_S, page_file, page_file_response
from media_hygiene.review.page_header import PAGE_STEPS
from media_hygiene.review.videos import NEAR_POLICY
from media_hygiene.services.home import home_page
from tests.support.asset_pages import FILE_PATH, file_text, whole
from tests.support.page_render import served_page

if TYPE_CHECKING:
    from collections.abc import Iterator

    from jinja2 import Environment

_PACKAGES: Final = (
    "review", "search", "people", "person", "share", "slideshow", "places", "docs",
)  # fmt: skip
_TAGS: Final = frozenset({"_script", "_style"})
_TEXTS: Final = frozenset({"_", "gettext", "ngettext"})
# What a style may write besides its rules: the theme's own file, the /assets/ prefix,
# the order of the bar's menus, the `id` a page of folders sets for its tree.
_STYLE_NAMES: Final = frozenset(
    {"theme_tokens", "assets", "bar_menus", "menu", "loop", "tree_id"}
)


def _environment(package: str) -> Environment:
    """The environment the package's pages are drawn in."""
    return translated_environment(f"media_hygiene.{package}", escaped=("html", "j2"))


def _parsed(environment: Environment, name: str) -> nodes.Template:
    """A template's tree."""
    assert environment.loader is not None
    return environment.parse(environment.loader.get_source(environment, name)[0])


def _written(environment: Environment, node: nodes.Node) -> Iterator[nodes.Expr]:
    """Every `{{ … }}` below a node, the templates it includes read too."""
    for output in node.find_all(nodes.Output):
        for part in output.nodes:
            if not isinstance(part, nodes.TemplateData):
                yield part
    for include in node.find_all(nodes.Include):
        assert isinstance(include.template, nodes.Const)
        yield from _written(environment, _parsed(environment, include.template.value))


def _harmless(part: nodes.Expr) -> bool:
    """A value that stays in the page (`tojson`), or a text of the language alone."""
    if isinstance(part, nodes.Filter) and part.name == "tojson":
        return True
    called = part.node if isinstance(part, nodes.Call) else None
    if isinstance(called, nodes.Name) and called.name in _TEXTS:
        return all(found.name in _TEXTS for found in part.find_all(nodes.Name))
    names = {found.name for found in part.find_all(nodes.Name)}
    if isinstance(part, nodes.Name):
        names.add(part.name)
    return bool(names) and names <= _STYLE_NAMES


def _tags() -> Iterator[tuple[str, str, nodes.Node, Environment]]:
    """Each `{% script %}` and `{% style %}` of the served pages, each `style` block."""
    for package in _PACKAGES:
        environment = _environment(package)
        for template in environment.list_templates(filter_func=lambda n: ".j2" in n):
            tree = _parsed(environment, template)
            for own in tree.find_all(nodes.Block):
                if own.name == "style":  # the frame draws it in `{% style "page" %}`
                    yield template, own.name, own, environment
            for block in tree.find_all(nodes.CallBlock):
                method = block.call.node
                if isinstance(method, nodes.ExtensionAttribute):
                    assert method.name in _TAGS
                    name = block.call.args[0]
                    assert isinstance(name, nodes.Const)
                    yield template, name.value, block, environment


def test_no_file_holds_anything_of_the_page() -> None:
    """Every `{{ … }}` in a file: a text of the language, or data left in the page."""
    seen = 0
    wrong: list[str] = []
    for template, name, block, environment in _tags():
        seen += 1
        wrong.extend(
            f"{template} ({name}) line {part.lineno}"
            for part in _written(environment, block)
            if not _harmless(part)
        )
    assert seen > 40
    assert not wrong


def _pages() -> dict[str, str]:
    """Every page, as sent."""
    pages = {name: served_page(name) for name in sorted(PAGE_STEPS)}
    return {
        **pages,
        "home": home_page().decode(),
        "phone": home_page(remote=True).decode(),
    }


def test_no_file_holds_a_nonce_and_no_name_is_used_twice() -> None:
    """The nonce is the answer's; `mhData.<name>` is one script's on a page."""
    for page, text in _pages().items():
        paths = FILE_PATH.findall(text)
        assert paths, page
        for path in paths:
            assert NONCE_MARK not in file_text(path), path
        scripts = [p.rpartition("-")[0] for p in paths if p.endswith(".js")]
        assert len(scripts) == len(set(scripts)), page


def test_a_value_of_the_page_changes_no_file() -> None:
    """A hostile name, another path: the page changes, its files stay the same."""
    for name in sorted(PAGE_STEPS):
        tree = {"tree_id": "tree"}  # set by the page's own template
        plain = FILE_PATH.findall(served_page(name, "/x", tree))
        hostile = served_page(name, "</script><script>go('jean')", tree)
        kept = FILE_PATH.findall(hostile)
        assert plain == kept, name
        assert all("jean" not in file_text(path) for path in kept)


def _drawn(source: str, **values: object) -> str:
    """A one-line template drawn."""
    environment = _environment("review")
    environment.loader = DictLoader({"page.html.j2": source})
    return environment.get_template("page.html.j2").render(**values)


def test_a_script_reads_its_data_from_the_page() -> None:
    """The value stays in the page, before the file; back in, it is the same script."""
    page = _drawn(
        '{% script "one" %}const A = {{ a | tojson }}, B = {{ {"k": 1} | tojson }};'
        "{% endscript %}",
        a="</script>",
    )
    path = FILE_PATH.findall(page)[0]
    assert file_text(path) == "const A = mhData.one[0], B = mhData.one[1];"
    assert page.index("mhData") < page.index(path)
    assert page.count("</script>") == 2
    assert 'const A = "\\u003c/script\\u003e", B = {"k": 1};' in whole(page)


def test_outside_a_script_tojson_is_jinja_s() -> None:
    """An inline script, an attribute: the value itself, indented when asked."""
    assert _drawn("{{ a | tojson }}", a=[1]) == "[1]"
    assert _drawn("{{ a | tojson(2) }}", a=[1]) == "[\n  1\n]"


def test_a_page_without_rules_of_its_own_names_no_style() -> None:
    """An empty `{% style %}` asks nothing of the server."""
    assert _drawn('{% style "page" %}\n{% endstyle %}') == ""


def test_a_language_change_applies_at_once() -> None:
    """0644: the texts are data of the page, never kept; a text in a file names it."""
    with using(Locale.EN):
        english = home_page().decode()
        text = _drawn('{% script "one" %}say("{{ _("Close") }}");{% endscript %}')
    with using(Locale.FR):
        french = home_page().decode()
        texte = _drawn('{% script "one" %}say("{{ _("Close") }}");{% endscript %}')
    assert '"whatToDo"' in french
    assert french != english
    assert FILE_PATH.findall(text) != FILE_PATH.findall(texte)


def test_the_name_follows_the_content() -> None:
    """An edited template, another image: another name; the same code, the same one."""
    assert page_file("a", ".js", "1") != page_file("a", ".js", "2")
    assert page_file("a", ".js", "1") == page_file("a", ".js", "1")


def test_a_file_is_kept_for_good_and_an_unknown_one_is_not() -> None:
    """A year for a known name; a stale one: 404, never kept."""
    path = page_file("kept", ".css", "p{}")
    found = asyncio.run(asset_response(path))
    assert (found.status, found.max_age) == (HTTPStatus.OK, KEPT_S)
    assert found.content_type is ContentType.CSS
    stale = asyncio.run(asset_response(path.replace("kept-", "kept-0")))
    assert (stale.status, stale.max_age) == (HTTPStatus.NOT_FOUND, 0)
    assert page_file_response("/assets/images/favicon.png") is None


@pytest.mark.parametrize("page", ["home", *sorted(PAGE_STEPS)])
def test_a_page_asks_itself_again_once_a_file_is_gone(page: str) -> None:
    """The recovery script comes before any file, inline."""
    text = home_page().decode() if page == "home" else served_page(page)
    assert (
        0
        < text.index("mh-files-asked")
        < text.index("/assets/app/", text.index("}, true);"))
    )


def test_a_plain_text_still_wraps_in_the_browser() -> None:
    """The browser shows it in a `<pre style="…">` of its own: allowed there alone."""
    plain = sealed(Response(HTTPStatus.CONFLICT, b"No photo yet."))[1]
    assert "style-src 'unsafe-inline'" in plain
    assert "script-src 'nonce-" in plain


class _Home:
    """The home page behind the door: says it was reached."""

    async def handle(self, _request: Request) -> Response:
        """Answer anything."""
        return Response(HTTPStatus.OK, b"home")


def _from_wifi(path: str, host: str = "192.168.1.20:8088") -> Response:
    """What a device not paired gets."""
    access = LanAccess("192.168.1.20", 8088, b"s" * 32)
    request = Request("GET", path, {"host": host}, door=Door.LAN)
    return asyncio.run(LanApp(_Home(), access, b"<p>phone</p>").handle(request))


def test_a_device_not_paired_gets_the_files_and_nothing_more() -> None:
    """An album's link opens its page before any pairing: its files come too."""
    path = page_file("door", ".js", "1;")
    assert _from_wifi(path).body == b"1;"
    assert _from_wifi(f"{path}x").status is HTTPStatus.NOT_FOUND
    assert _from_wifi("/assets/images/favicon.png").status is HTTPStatus.UNAUTHORIZED
    assert _from_wifi("/library").status is HTTPStatus.UNAUTHORIZED
    assert _from_wifi(path, "evil.example").status is HTTPStatus.FORBIDDEN


@pytest.mark.parametrize("policy", [REVIEW_POLICY, NEAR_POLICY, PAGE_POLICY])
def test_no_page_allows_inline_styles(policy: str) -> None:
    """`style-src` names the nonce; the one-file reports alone keep theirs inline."""
    assert "'unsafe-inline'" not in policy
    styles = next(part for part in policy.split(";") if "style-src" in part)
    assert f"'nonce-{NONCE_MARK}'" in styles
    assert "style-src 'self' 'unsafe-inline'" in REPORT_POLICY


def test_no_served_template_writes_a_style_the_policy_refuses() -> None:
    """No `style="…"`, no `<style>` without its nonce, in the page or in a script."""
    wrong = []
    for package in _PACKAGES:
        environment = _environment(package)
        assert environment.loader is not None
        for name in environment.list_templates(filter_func=lambda n: ".j2" in n):
            source = environment.loader.get_source(environment, name)[0]
            shown = re.sub(r"\{#.*?#\}|//[^\n]*", "", source, flags=re.DOTALL)
            if re.search(r"\sstyle=[\"']|<style>|setAttribute\(.style", shown):
                wrong.append(name)
    assert not wrong
