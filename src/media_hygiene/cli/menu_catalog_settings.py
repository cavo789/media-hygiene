"""The settings tool: Windows, privacy and the advanced actions."""

from __future__ import annotations

from typing import Final

from media_hygiene.cli.menu_catalog_clean import LAUNCHER_SELF
from media_hygiene.cli.menu_entry import Doc, Field, Kind, Risk, Space, Step
from media_hygiene.i18n import _
from media_hygiene.services.eject_state import EJECT

# Its confirmation lists the names it deletes, read when the page asks (0795).
FORGET_NAMES: Final = "people-forget-names"


def settings_steps() -> tuple[Step, ...]:
    """The actions of the settings, after the folders and the update.

    Returns:
        Them, in order.
    """
    space = Space.SETTINGS
    return (
        Step(
            EJECT,
            space,
            _("Remove a USB stick"),
            _("Media Hygiene lets go of it; then you eject it in Windows."),
            f"{EJECT} {{drive}}",
            Risk.SAFE,
            Kind.HOST,
            icon="folder",
            keywords=_("eject usb stick drive remove unplug"),
            doc=Doc(
                "commands/launcher/",
                "#remove-a-usb-stick-mh-eject",
                "#retirer-une-clé-usb--mh-eject",
            ),
            fields=(Field("drive", _("The letter of its drive"), "E:", "[A-Za-z]:"),),
            optional=True,
            windows=True,
        ),
        Step(
            "shortcut",
            space,
            _("An icon on the Desktop and in the Start menu"),
            _("A double click opens the home page."),
            "shortcut",
            Risk.SAFE,
            Kind.HOST,
            icon="window",
            keywords=_("shortcut desktop icon start"),
            doc=LAUNCHER_SELF,
            optional=True,
            windows=True,
        ),
        Step(
            "explorer",
            space,
            _("Media Hygiene in the Explorer's right-click"),
            _("On a folder: the home page, on that folder."),
            "explorer",
            Risk.SAFE,
            Kind.HOST,
            icon="pointer",
            keywords=_("right click explorer context menu"),
            doc=LAUNCHER_SELF,
            optional=True,
            windows=True,
        ),
        Step(
            "explorer-remove",
            space,
            _("Remove Media Hygiene from the right-click"),
            _("The Explorer's menu is as it was."),
            "explorer --remove",
            Risk.SAFE,
            Kind.HOST,
            icon="pointer",
            keywords=_("right click remove delete"),
            doc=LAUNCHER_SELF,
            optional=True,
            windows=True,
        ),
        Step(
            "people-forget",
            space,
            _("Forget every face"),
            _(
                "Deletes them from the cache and shows that none is left; your "
                "photos do not change."
            ),
            "people --forget",
            Risk.SAFE,
            icon="face",
            keywords=_("privacy faces forget delete gdpr"),
            doc=Doc("commands/people/", "#your-privacy", "#votre-vie-privée"),
            inline=True,  # 0740: seconds; the names' question stays the terminal's
            optional=True,
        ),
        Step(
            FORGET_NAMES,
            space,
            _("Forget every face and every name"),
            _(
                "The names of config.toml and the faces ignored go too, after a "
                "confirmation that lists them; the previous file is kept."
            ),
            "people --forget --names",
            Risk.FINAL,
            icon="face",
            keywords=_("privacy faces names forget delete gdpr"),
            doc=Doc("commands/people/", "#your-privacy", "#votre-vie-privée"),
            inline=True,  # 0795: its confirmation states the names (`home_forget`)
            optional=True,
        ),
        Step(
            "config",
            space,
            _("See each setting and where it comes from"),
            _("And the state of each folder mounted."),
            "config",
            Risk.SAFE,
            icon="sliders",
            keywords=_("configuration settings config toml ai model"),
            doc=Doc("commands/config/"),
            inline=True,
        ),
        Step(
            "config-tidy",
            space,
            _("Tidy config.toml"),
            _(
                "Lists the entries pointing at nothing any more (folders gone, rules "
                "matching no photo); removes them with --apply, after a copy."
            ),
            "config tidy",
            Risk.SAFE,
            icon="sliders",
            keywords=_("tidy clean config toml stale rules folders"),
            doc=Doc("commands/config/"),
            optional=True,
        ),
        Step(
            "status",
            space,
            _("Where am I, in the console"),
            _("The same summary as the home page, in a few lines."),
            "status",
            Risk.SAFE,
            icon="info",
            keywords=_("status state summary"),
            doc=Doc("commands/status/"),
            optional=True,
            web=False,
        ),
        Step(
            "menu",
            space,
            _("The menu in the console"),
            _("Every step numbered; Enter runs the next one."),
            "menu",
            Risk.SAFE,
            icon="terminal",
            keywords=_("menu console powershell numbers"),
            doc=Doc("commands/menu/"),
            optional=True,
            web=False,
        ),
        Step(
            "launcher",
            space,
            _("Write mh again"),
            _("Advanced: the short command that keeps your folders."),
            "launcher",
            Risk.SAFE,
            icon="terminal",
            keywords=_("launcher script mh ps1 write again"),
            doc=Doc("commands/launcher/"),
            optional=True,
        ),
        Step(
            "home",
            space,
            _("The home page"),
            _("mh alone opens it; so does the Desktop shortcut."),
            "home",
            Risk.SAFE,
            Kind.PAGE,
            icon="home",
            keywords=_("home page start"),
            doc=Doc("commands/home/"),
            optional=True,
            web=False,
        ),
    )
