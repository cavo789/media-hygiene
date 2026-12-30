"""The parts of the home page's state around the actions: tiles, findings, folders.

Built by `cli/home_*.py`, sent by `GET /api/state`; the page only draws them.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class Frozen(BaseModel):
    """A part of the state: frozen, no field left unknown."""

    model_config = ConfigDict(frozen=True, extra="forbid")


class Pill(StrEnum):
    """The mark of a tile: what it asks of the user."""

    NONE = ""
    OK = "ok"
    TODO = "todo"
    CHECK = "check"
    PLANNED = "planned"


class HomeLink(Frozen):
    """A chapter of the documentation, in the page's language and in English."""

    url: str
    url_en: str


class HomeTile(Frozen):
    """A "where you are" tile: it leads to its space."""

    id: str  # stable: `[home] tiles` names it (0516)
    label: str
    value: str
    sub: str
    space: str
    pill: Pill = Pill.NONE
    url: str = ""  # leads to this page instead of the space (never on a phone)
    tidy: bool = False  # starts the "10 minutes of tidying" session (0528)
    step: str = ""  # opens this action's page, as its button does (0515)


class HomeSample(Frozen):
    """A random photo (0485): its thumbnail, its folder, the Library opened on it."""

    thumb: str
    folder: str
    url: str


class HomeFinding(Frozen):
    """What the last audit found, and the action it calls for."""

    icon: str
    title: str
    sub: str
    action: str | None = None  # the action's name
    ok: bool = False
    level: str = ""  # good, warn, bad, unknown: a line of the safety card (0689)


class HomeFindings(Frozen):
    """The findings of the last audit or clean, its time and size."""

    title: str
    note: str
    rows: tuple[HomeFinding, ...]


class HomeFolder(Frozen):
    """A folder `mh` knows: photos, a backup, the quarantine."""

    path: str
    role: str
    note: str
    ok: bool = True


class HomeQuarantine(Frozen):
    """The quarantine of one run."""

    run_id: str
    files: str
    size: str
    since: str


class HomeUndo(Frozen):
    """The newest run still undoable."""

    run_id: str
    text: str
    command: str  # `mh undo <run>`
    number: int | None = None  # its step in `mh menu`


class HomeUpdate(Frozen):
    """A newer version published (0267): the banner, its notes and its step."""

    version: str  # e.g. "0.5.0"
    notes: str  # the release notes
    number: int | None  # the step `mh update` in `mh menu`
    command: str  # `mh update`


class HomeReport(Frozen):
    """A report the page links to, served under `/reports/`."""

    label: str  # e.g. "Last audit", translated
    when: str
    url: str


class HomeAsk(Frozen):
    """The page's question before a step that writes (0586): it replaces `mh`'s own."""

    title: str  # states the count: sent back with the answer, checked again
    lines: tuple[str, ...]  # where the files go, how to take it back
    yes: str  # the button's verb
    danger: bool = False  # nothing goes to the quarantine
    trial: str = ""  # a second button: only a sample (`sort`, 0640)


class PendingPage(Frozen):
    """A page whose choices wait in `decisions.json` (0522): its count and link."""

    label: str  # e.g. "Burst series", translated
    count: int
    url: str = ""  # the page, when the home server serves it; empty: named, no link


class HomePending(Frozen):
    """Every choice waiting to be applied, read from disk: one `clean --decisions`."""

    total: int
    pages: tuple[PendingPage, ...]
