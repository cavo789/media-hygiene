"""What the page says before a step that writes: its count, where the files go, undo."""

from __future__ import annotations

from typing import TYPE_CHECKING

from media_hygiene.cli.home_stage_lines import backup_only, extra_copies
from media_hygiene.console.formatting import human_number, human_size
from media_hygiene.i18n import _, ngettext
from media_hygiene.review.home_parts import HomeAsk
from media_hygiene.services.next_command import LAUNCHER_FUNCTION
from media_hygiene.services.sort_figures import sort_figures

if TYPE_CHECKING:
    from media_hygiene.services.status import Status


def taken_back_line() -> str:
    """The line on undoing a step.

    Returns:
        It, translated.
    """
    return _("To take it all back afterwards: {command}, or the History page.").format(
        command=f"{LAUNCHER_FUNCTION} undo"
    )


def _counted(status: Status) -> str:
    """What the last audit found, as a line.

    Args:
        status: What the tool folders say.

    Returns:
        The copies and their size; that no count is known, otherwise.
    """
    copies, summary = extra_copies(status), status.analysis.summary
    if not copies or summary is None:
        return _("No count is known: the step looks at your folders first.")
    return _(
        "Counted by the last audit ({size}); the step looks at your folders again "
        "and compares every byte."
    ).format(size=human_size(summary.reclaimable_bytes))


def ask_clean(status: Status) -> HomeAsk:
    """Before `clean`.

    Args:
        status: What the tool folders say.

    Returns:
        Its question.
    """
    count = extra_copies(status)
    title = ngettext(
        "Set {count} extra copy aside?", "Set {count} extra copies aside?", count
    ).format(count=human_number(count))
    where = _("They go to the quarantine; one copy of each photo stays in place.")
    return HomeAsk(
        title=title if count else _("Set the extra copies aside?"),
        lines=(_counted(status), where, taken_back_line()),
        yes=_("Set aside"),
    )


def ask_delete(status: Status) -> HomeAsk:
    """Before `clean --delete`.

    Args:
        status: What the tool folders say.

    Returns:
        Its question, in red.
    """
    count = extra_copies(status)
    title = ngettext(
        "Delete {count} extra copy at once?",
        "Delete {count} extra copies at once?",
        count,
    ).format(count=human_number(count))
    where = _(
        "Nothing goes to the quarantine: undo makes them again from the copy kept, "
        "as long as that copy exists."
    )
    return HomeAsk(
        title=title if count else _("Delete the extra copies at once?"),
        lines=(_counted(status), where),
        yes=_("Delete"),
        danger=True,
    )


def ask_import(status: Status) -> HomeAsk:
    """Before `import`.

    Args:
        status: What the tool folders say.

    Returns:
        Its question.
    """
    count = backup_only(status)
    title = ngettext(
        "Copy {count} file only your backup has?",
        "Copy {count} files only your backup has?",
        count,
    ).format(count=human_number(count))
    where = _("Your backup is only read; nothing is overwritten in your library.")
    return HomeAsk(
        title=title if count else _("Copy the files only your backup has?"),
        lines=(where, taken_back_line()),
        yes=_("Copy"),
    )


def ask_import_folder(_status: Status) -> HomeAsk:
    """Before `import <folder>`: nobody has counted that folder yet.

    Returns:
        Its question.
    """
    return HomeAsk(
        title=_("Copy every new file of this folder?"),
        lines=(
            _(
                "No count is known yet: the step compares the folder with your library "
                "first. To see the files before, use the import page."
            ),
            _("The folder is only read; nothing is overwritten in your library."),
            taken_back_line(),
        ),
        yes=_("Copy"),
    )


def ask_sort(status: Status) -> HomeAsk:
    """Before `sort`; the latest month alone is offered while nothing is sorted (0640).

    Args:
        status: What the tool folders say.

    Returns:
        Its question.
    """
    figures = sort_figures(status.sort.plan, status.sort.journal)
    count = figures.left_files if figures else 0
    title = ngettext("Move {count} file?", "Move {count} files?", count).format(
        count=human_number(count)
    )
    where = _(
        "Each goes to the folder the plan gives it, never over another file, "
        "none is deleted."
    )
    first = figures is not None and not figures.sorted_files
    return HomeAsk(
        title=title if count else _("Move the files as the plan says?"),
        lines=(where, taken_back_line()),
        yes=_("Move"),
        trial=_("Try with the latest month") if first else "",
    )
