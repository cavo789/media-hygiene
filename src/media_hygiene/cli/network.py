"""Which commands reach the network: `mh` runs every other one with none (0686).

An audit decodes every photo and video, and a file may come from anywhere: were one made
to exploit a decoder, a container without a network has nowhere to send what it reads.
A command serving a page keeps the network, whatever is said here: Docker publishes no
port without one. `True` says the command itself calls a service: a model downloaded
once, the local Ollama, OpenStreetMap after its question, the version check of the menu.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Final

from media_hygiene.constants import BACKUP_SENT
from media_hygiene.services.phone_plan import (
    PHONE_DONE,
    PHONE_PLAN,
    PHONE_PROVE,
    PHONE_REVIEW,
)
from media_hygiene.services.pull_lines import PULL_STEP
from media_hygiene.services.push_lines import PUSH_STEP

if TYPE_CHECKING:
    from collections.abc import Mapping

# Every command says it: a new one without its line fails `test_launcher_privilege`.
NEEDS_NETWORK: Final[Mapping[str, bool]] = MappingProxyType(
    {
        "album": False,
        "audit": False,  # but `--people`, whose models are downloaded once
        "backup": False,
        BACKUP_SENT: False,
        "classify": True,  # `[classify.ai]`: Ollama; but `--no-describe`
        "clean": False,
        "config": False,
        "crosscheck": False,
        "history": False,
        "home": True,
        "import": True,  # the new spots' names, asked first
        "inventory": False,
        "launcher": False,
        "library": True,
        "menu": True,  # is there a newer version?
        "people": True,  # its models
        "person": True,
        PHONE_DONE: False,
        "phone-end": True,  # the new spots' names, asked first
        PHONE_PLAN: False,
        PHONE_PROVE: False,
        PHONE_REVIEW: True,  # a page
        "places": True,
        "pull": False,
        PULL_STEP: False,
        "purge": False,
        "push": False,
        PUSH_STEP: False,
        "reports": False,
        "restore": False,
        "review": True,
        "search": True,
        "share": False,
        "shrink": False,  # but its page
        "slideshow": True,
        "sort": False,
        "spots": True,  # Ollama
        "status": False,
        "tags": True,  # Ollama
        "undo": False,  # but its page
        "upkeep": True,  # it may run `tags`
        "xmp": False,
    }
)
ONLINE_OPTIONS: Final = ("--people",)  # `audit --people` downloads the face models
OFFLINE_OPTIONS: Final = ("--no-describe",)  # `classify` without its model
