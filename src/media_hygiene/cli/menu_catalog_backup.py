"""Stage 5: back up to the NAS (0264), and put it back after a crash (0436)."""

from __future__ import annotations

from media_hygiene.cli.menu_entry import (
    Area,
    Doc,
    Field,
    FieldKind,
    Group,
    Kind,
    Risk,
    Space,
    Step,
)
from media_hygiene.i18n import _


def backup_steps() -> tuple[Step, ...]:
    """The actions of the backup stage, run by Windows.

    Returns:
        Them, in order.
    """
    return (
        Step(
            "push-to",
            Space.BACKUP,
            _("Choose the backup folder on the NAS"),
            _("A folder of its own, never mixed with your other shares."),
            "push --to {path}",
            Risk.SAFE,
            Kind.HOST,
            icon="nas",
            keywords=_("backup nas destination"),
            doc=Doc("commands/push/"),
            fields=(
                Field(
                    "path",
                    _("The backup folder, as the Explorer shows it"),
                    r"\\NAS\backup_photos",
                    kind=FieldKind.FOLDER,
                ),
            ),
            windows=True,
        ),
        Step(
            "push",
            Space.BACKUP,
            _("Back up what the NAS lacks"),
            _(
                "Only what is new; a photo moved by sort is renamed on the NAS, "
                "not sent again."
            ),
            "push",
            Risk.UNDO,
            Kind.HOST,
            icon="shield",
            keywords=_("backup nas copy robocopy"),
            doc=Doc("commands/push/"),
            windows=True,
        ),
        Step(
            "pull",
            Space.BACKUP,
            _("After a crash: put the photos back"),
            _(
                "What your photo folders lack comes back from the NAS, each file "
                "checked; nothing on the PC is replaced."
            ),
            "pull",
            Risk.UNDO,
            Kind.HOST,
            icon="nas",
            keywords=_("restore crash disk lost nas recover"),
            doc=Doc("commands/pull/"),
            optional=True,
            windows=True,
        ),
        Step(
            "pull-try",
            Space.BACKUP,
            _("Try a restore: 20 photos"),
            _(
                "Drawn at random on the NAS, copied to a temporary folder, compared, "
                "removed. Your photos and the NAS are only read."
            ),
            "pull --try",
            Risk.SAFE,
            Kind.HOST,
            icon="check",
            keywords=_("test drill restore backup nas try"),
            doc=Doc("commands/pull/"),
            optional=True,
            windows=True,
        ),
    )


def backup_area() -> Area:
    """The backup stage, its groups and its guide.

    Returns:
        It.
    """
    return Area(
        Space.BACKUP,
        _("Back up"),
        _("Back up to the NAS"),
        _(
            "Copy to your NAS only what it lacks, at Windows' speed. A photo deleted "
            "by mistake on the PC is never deleted from the NAS."
        ),
        "shield",
        (
            Group(_("The guide"), ("push-to", "push"), numbered=True),
            Group(_("And to go back"), ("pull-try", "pull", "import")),
        ),
        Doc("commands/push/"),
        _("mh push"),
        stage=5,
    )
