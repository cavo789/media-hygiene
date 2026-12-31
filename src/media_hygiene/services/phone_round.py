"""What the last round of freeing a phone did: decisions file, journal, new listing.

Read when the page comes back (0729), before it saves its own choices: the files the
last round ticked are in `phone-decisions.json`, those that left the phone are `done`
in the journal of the run, those still there are in the phone's new listing. A file
listed again is never counted as deleted, whatever the journal says.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from media_hygiene.actions.journal import done_states, read_journal
from media_hygiene.actions.kinds import Phase
from media_hygiene.errors import DecisionsError
from media_hygiene.review.phone_file import read_phone_decisions
from media_hygiene.review.phone_round import FIRST_ROUND, PhoneRound, RoundBefore
from media_hygiene.services.phone_journal import phone_run

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.review.phone_file import ChoiceKey, PhoneDecisions
    from media_hygiene.services.phone_opening import PhoneReview
    from media_hygiene.services.runtime import Runtime


def round_before(runtime: Runtime, decided: Path, review: PhoneReview) -> RoundBefore:
    """Read the ticks of the last round and what became of the files ticked.

    Args:
        runtime: Settings, mount points and output.
        decided: The decisions file, as the last round left it.
        review: The phone, its files now, the run of the last round.

    Returns:
        Them; nothing on the first page, or when the file is another phone's or
        cannot be read (the defaults, then).

    Raises:
        JournalError: The run named is not a phone run of the journal.
    """
    if review.after is None:
        return FIRST_ROUND
    gone = _gone(runtime.locations.journal_dir, review.after)
    try:
        decisions, _stamp = read_phone_decisions(decided)
    except DecisionsError:
        return FIRST_ROUND
    if decisions.phone != review.phone:
        return FIRST_ROUND
    listed = {(each.file.path.as_posix(), each.file.size) for each in review.files}
    ticks = {(each.path, each.size, each.case): each.ticked for each in decisions.files}
    return RoundBefore(ticks, _said(decisions, gone, listed))


def _gone(journal_dir: Path, run: str) -> frozenset[ChoiceKey]:
    """The files the run saw gone from the phone.

    Args:
        journal_dir: Journal mount point.
        run: The run; empty: nothing was proven, so nothing left.

    Returns:
        Their paths and sizes.
    """
    if not run:
        return frozenset()
    entries = read_journal(phone_run(journal_dir, run, "").journal)
    return frozenset(
        (entry.path, entry.size) for entry in done_states(entries, Phase.PHONE)
    )


def _said(
    decisions: PhoneDecisions, gone: frozenset[ChoiceKey], listed: set[ChoiceKey]
) -> PhoneRound:
    """Count what became of the files the last round ticked.

    Args:
        decisions: The last round's decisions file.
        gone: The files journaled `done`.
        listed: The files the phone holds now, among those the PC may hold.

    Returns:
        The counts.
    """
    ticked = {(each.path, each.size) for each in decisions.files if each.ticked}
    stay = ticked & listed
    deleted = (ticked & gone) - listed
    return PhoneRound(
        deleted=len(deleted),
        freed=sum(size for _path, size in deleted),
        stay=len(stay),
        elsewhere=len(ticked) - len(stay) - len(deleted),
    )
