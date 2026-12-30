r"""The `mh` launcher: a shell function holding the mounts of one run, written once.

`docker run … launcher > mh.ps1` writes a PowerShell (or bash) function `mh` that runs
the image with the folders of that run: the photo folders read-only (`:ro`) unless the
command changes them, the tool folders always, a default folder of the user's home for
each tool folder the run lacked, a quarantine on each photo drive (0183,
`launcher_drives.py`), and the port of the review pages for the commands
that serve one. `mh audit`, `mh clean`, `mh review` then replace the long commands.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from media_hygiene.config.windows_zones import WINDOWS_ZONE_VARIABLE
from media_hygiene.constants import ExitCode
from media_hygiene.i18n.templates import translated_environment
from media_hygiene.paths.docker_run import Shell, Volume, guess_shell, running_image
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.review.going_home import TYPED_VARIABLE
from media_hygiene.review.home_fields import RELAY_FIELDS
from media_hygiene.review.home_views import (
    DOCKER_EXIT_BASE,
    FIELDS_STEP,
    SIGNAL_EXIT_BASE,
    STEP_EXIT_BASE,
)
from media_hygiene.review.step_watch import WATCH
from media_hygiene.services.launcher_ascii import ascii_powershell
from media_hygiene.services.launcher_cloud import cloud_check
from media_hygiene.services.launcher_drives import with_drive_quarantines
from media_hygiene.services.launcher_drives_away import drives_away
from media_hygiene.services.launcher_file import header
from media_hygiene.services.launcher_folders import checked_folders
from media_hygiene.services.launcher_guards import launcher_guards
from media_hygiene.services.launcher_host import host_commands
from media_hygiene.services.launcher_kept import CACHE_VOLUME, kept_run
from media_hygiene.services.launcher_lan import lan_command
from media_hygiene.services.launcher_launch import launch_texts
from media_hygiene.services.launcher_memory import locale_option
from media_hygiene.services.launcher_menu import DESKTOP_WAIT, menu_texts
from media_hygiene.services.launcher_nas import SMB_OPTIONS, nas_texts
from media_hygiene.services.launcher_phone import phone_command
from media_hygiene.services.launcher_privilege import PrivilegeOptions
from media_hygiene.services.launcher_pull import pull_command
from media_hygiene.services.launcher_push import push_command
from media_hygiene.services.launcher_script import LauncherCommands, LauncherScript
from media_hygiene.services.launcher_share import backup_mount, share_mount
from media_hygiene.services.launcher_stale import stale_texts
from media_hygiene.services.launcher_stamp import launcher_stamp
from media_hygiene.services.launcher_step import quiet_step
from media_hygiene.services.launcher_update import update_texts
from media_hygiene.services.next_command import (
    LAUNCHER_FUNCTION,
    LAUNCHER_PHOTOS_VARIABLE,
    LAUNCHER_STEPS_VARIABLE,
    LAUNCHER_VARIABLE,
    TOOL_KINDS,
    data_volumes,
    environment,
    tool_host,
)

if TYPE_CHECKING:
    from media_hygiene.services.runtime import Runtime

# Kept importable from here: every reader of the launcher imports them so.
__all__ = ["LauncherCommands", "LauncherScript", "launcher_script", "render_script"]
_TEMPLATE_PACKAGE: Final = "media_hygiene.cli"
# The pages that may end on a step `mh` runs: the home page (0243);
# any other page opened from home gets the relay too: its way back home (0280).
_RELAYED: Final = ("home",)
_TEMPLATES: Final = {Shell.POWERSHELL: "mh.ps1.j2", Shell.BASH: "mh.sh.j2"}


def launcher_script(
    runtime: Runtime, shell: Shell | None, commands: LauncherCommands
) -> LauncherScript:
    """Gather the folders of this run, and a default for each tool folder it lacks.

    Args:
        runtime: Settings, mount points and output.
        shell: The shell the script is for; None guesses it from the photo folders.
        commands: The commands of the CLI.

    Returns:
        The script, ready to render.
    """
    mounted = runtime.mounts.mount_points
    data = tuple(
        volume
        for volume in data_volumes(runtime, read_only=False)
        if volume.point in mounted
    )
    shell = shell or guess_shell(tuple(volume.host for volume in data))
    tools: list[Volume] = []
    created: list[str] = []
    for kind in TOOL_KINDS:
        host = tool_host(runtime, kind)
        if host is None and kind is MountKind.CACHE:
            host = CACHE_VOLUME
        if host is None:
            host = shell.home_folder(kind.value)
            created.append(host)
        tools.append(Volume(host, runtime.locations.path_of(kind)))
    return LauncherScript(
        shell=shell,
        data=data,
        tools=tuple(tools),
        created=tuple(created),
        environment=(*environment(), *locale_option(runtime)),
        commands=commands,
        data_dir=runtime.locations.data_dir,
    )


def render_script(script: LauncherScript) -> str:
    """Write the script, its header translated; `mh.ps1` in ASCII only.

    Args:
        script: What the script holds.

    Returns:
        The text of `mh.ps1` or `mh.sh`.
    """
    script = with_drive_quarantines(script)
    environment_ = translated_environment(_TEMPLATE_PACKAGE, escaped=())
    template = environment_.get_template(_TEMPLATES[script.shell])
    text = template.render(
        script=script,
        function=LAUNCHER_FUNCTION,
        variable=LAUNCHER_VARIABLE,
        image=running_image(),
        header=header(script.shell),
        texts=menu_texts(),
        guards=launcher_guards(),
        desktop_wait=DESKTOP_WAIT,
        kept=kept_run(script),
        update=update_texts(),
        stale=stale_texts(),
        stamp=launcher_stamp(),
        host=host_commands(script),
        launch=launch_texts(),
        checked=(*checked_folders(script), *(v.host for v in script.backups)),
        cloud=cloud_check(script.commands.names),
        phone=phone_command(),
        push=push_command(),
        pull=pull_command(),
        lan=lan_command(),
        share=share_mount(script.shell),
        keep=backup_mount(script.shell),
        zone=WINDOWS_ZONE_VARIABLE,
        relay=LAUNCHER_STEPS_VARIABLE,
        relay_fields=RELAY_FIELDS,
        watch=WATCH,
        quiet=quiet_step(),
        privilege=PrivilegeOptions(),
        photos=LAUNCHER_PHOTOS_VARIABLE,
        relayed=tuple(dict.fromkeys((*_RELAYED, *script.commands.pages))),
        step_base=STEP_EXIT_BASE,
        fields_code=STEP_EXIT_BASE + FIELDS_STEP,
        signal_base=SIGNAL_EXIT_BASE,
        docker_errors=DOCKER_EXIT_BASE,
        page_closed=int(ExitCode.PAGE_CLOSED),
        go_home=int(ExitCode.GO_HOME),
        typed_page=TYPED_VARIABLE,
        gone_review=int(ExitCode.GONE_REVIEW),
        nas=nas_texts(),
        eject=drives_away(script.commands.pages),
        smb=SMB_OPTIONS,
    )
    return ascii_powershell(text) if script.shell is Shell.POWERSHELL else text
