"""The one question before a step that writes, asked by the page (0586).

An `mh` that runs a step without its window has nobody to ask there: the page states the
count, where the files go and how the step is taken back, then the step runs with
`--yes`. The page sends back the title it showed (it holds the count): a count changed
since is refused and shown again (`step_answer`), never applied unseen.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from media_hygiene.cli.home_confirm_texts import (
    ask_clean,
    ask_delete,
    ask_import,
    ask_import_folder,
    ask_sort,
    taken_back_line,
)
from media_hygiene.console.formatting import human_number
from media_hygiene.i18n import _, ngettext
from media_hygiene.review.home_parts import HomeAsk
from media_hygiene.services.next_command import LAUNCHER_FUNCTION
from media_hygiene.services.step_channel import quiet_steps

if TYPE_CHECKING:
    from collections.abc import Callable

    from media_hygiene.review.home_parts import HomePending
    from media_hygiene.review.home_views import HomeAction
    from media_hygiene.services.status import Status

_UNDO: Final = "undo"


def with_asks(
    actions: tuple[HomeAction, ...], status: Status, pending: HomePending | None
) -> tuple[HomeAction, ...]:
    """Give each step that writes its question, when `mh` runs it without its window.

    Args:
        actions: The actions of the page.
        status: What the tool folders say.
        pending: The choices waiting on the pages.

    Returns:
        The same actions; unchanged with an `mh` that asks in its window.
    """
    if not quiet_steps():
        return actions
    return tuple(_asking(action, status, pending) for action in actions)


def _asking(
    action: HomeAction, status: Status, pending: HomePending | None
) -> HomeAction:
    """One action, its question filled when it writes.

    Args:
        action: The action.
        status: What the tool folders say.
        pending: The choices waiting on the pages.

    Returns:
        It; *Undo* names its run, so that a newer one is never undone instead.
    """
    if action.name == _UNDO and status.undoable:
        run = status.undoable[0].run_id
        command = f"{LAUNCHER_FUNCTION} {_UNDO} {run}"
        return action.model_copy(update={"command": command, "ask": _undo(run)})
    if action.name == "apply":
        return action.model_copy(update={"ask": apply_ask(pending)})
    questions: dict[str, Callable[[Status], HomeAsk]] = {
        "clean": ask_clean,
        "clean-delete": ask_delete,
        "import": ask_import,
        "import-folder": ask_import_folder,
        "sort": ask_sort,
    }
    if action.name not in questions:
        return action
    return action.model_copy(update={"ask": questions[action.name](status)})


def _undo(run: str) -> HomeAsk:
    """Before `undo <run>`.

    Args:
        run: The run.

    Returns:
        Its question.
    """
    return HomeAsk(
        title=_("Undo the run {run}?").format(run=run),
        lines=(
            _(
                "Each file comes back where it was, never over another one. A sort "
                "done in several runs is undone whole."
            ),
        ),
        yes=_("Undo"),
    )


def apply_ask(pending: HomePending | None) -> HomeAsk:
    """Before `clean --decisions`: every page's choices go in one run (0522).

    Args:
        pending: The choices waiting, page by page.

    Returns:
        Its question, naming each page's count.
    """
    count = pending.total if pending else 0
    pages = pending.pages if pending else ()
    counts = " · ".join(f"{page.label} ({human_number(page.count)})" for page in pages)
    where = _("The files set aside go to the quarantine, in one run.")
    return HomeAsk(
        title=ngettext("Apply {count} choice?", "Apply {count} choices?", count).format(
            count=human_number(count)
        ),
        lines=tuple(line for line in (counts, where, taken_back_line()) if line),
        yes=_("Apply"),
    )
