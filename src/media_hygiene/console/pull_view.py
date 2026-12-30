"""What `mh pull` says: its plan before Windows copies, the PC after (0436)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from media_hygiene.console.advice import Advice, TipKind
from media_hygiene.console.formatting import human_number, human_size
from media_hygiene.i18n import _, ngettext
from media_hygiene.services.pull_paths import place_of
from media_hygiene.services.push_place import REMOVED_FOLDER

if TYPE_CHECKING:
    from media_hygiene.console.output import Output
    from media_hygiene.services.pull_proof import PullProof
    from media_hygiene.services.pull_run import PreparedPull
    from media_hygiene.services.runtime import Runtime

_NAMED: Final = 5  # files named when some are left alone; the others counted


def show_pull(runtime: Runtime, prepared: PreparedPull) -> None:
    """Say what the run would copy back, and what it leaves alone.

    Args:
        runtime: Settings, mount points and output.
        prepared: The plan.
    """
    output, plan = runtime.output, prepared.plan
    unread = prepared.unread_target + prepared.unread_pc
    if unread:
        output.warning(
            ngettext(
                "{count} folder or file could not be read: type mh pull again once it "
                "can.",
                "{count} folders or files could not be read: type mh pull again once "
                "they can.",
                unread,
            ).format(count=human_number(unread))
        )
    output.info(_("Back from {target}:").format(target=prepared.target.host))
    for folder in prepared.folders:
        output.info(f"    {folder.prefix} → {folder.host}")
    lines = (
        (_("Already at their place"), prepared.there),
        (_("To copy back"), len(plan.copies)),
        (_("Moved on the PC since: not copied a second time"), len(plan.moved)),
        (_("Another version on the PC: left alone"), len(plan.kept)),
    )
    for label, count in lines:
        if count:
            output.info(f"    {label}: {human_number(count)}")
    if plan.copies:
        size = human_size(prepared.size)
        output.info("    " + _("To copy back, in all: {size}").format(size=size))
    _left_alone(runtime, prepared)
    if not plan.copies:
        output.success(_("Nothing to copy back: no file of the backup is missing."))


def _left_alone(runtime: Runtime, prepared: PreparedPull) -> None:
    """Name the files another version of which is on the PC; count `.removed`.

    Args:
        runtime: Settings, mount points and output.
        prepared: The plan.
    """
    output, plan = runtime.output, prepared.plan
    kept = [place_of(prepared.folders, path) for path in plan.kept[:_NAMED]]
    for place in kept:
        output.info(f"        {runtime.mapper.to_host(place)}")
    if plan.removed:
        output.tip(
            ngettext(
                "{count} file set aside on purpose stays in {folder}: copy it back by "
                "hand if you miss it.",
                "{count} files set aside on purpose stay in {folder}: copy them back "
                "by hand if you miss them.",
                len(plan.removed),
            ).format(
                count=human_number(len(plan.removed)),
                folder=prepared.target.host_of(REMOVED_FOLDER),
            )
        )


def show_pulled(output: Output, proof: PullProof) -> None:
    """Say what is back on the PC, read from the disk.

    Args:
        output: Where to print.
        proof: What the closing step found.
    """
    if proof.copied:
        output.success(
            ngettext(
                "Back at its place: {count} file ({size}), its SHA-256 checked.",
                "Back at their place: {count} files ({size}), each SHA-256 checked.",
                proof.copied,
            ).format(
                count=human_number(proof.copied), size=human_size(proof.copied_bytes)
            )
        )
    if proof.failed:
        output.warning(
            ngettext(
                "Not copied back: {count} file. Type mh pull again:",
                "Not copied back: {count} files. Type mh pull again:",
                len(proof.failed),
            ).format(count=human_number(len(proof.failed)))
        )
        for path in proof.failed[:_NAMED]:
            output.info(f"    {path}")
    if proof.copied:
        output.advise(
            Advice(
                TipKind.SAFETY,
                _("Changed your mind? This removes the copies you have not edited:"),
                f"mh pull --undo {proof.run_id}",
            )
        )
        output.next_step(
            _("type mh audit: it reads only what the index does not know.")
        )
