"""`/person` (TODO 0351): one photo, its faces, the photos of a face, set aside."""

from __future__ import annotations

import asyncio
import dataclasses
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from http import HTTPStatus
from pathlib import PureWindowsPath
from typing import TYPE_CHECKING

import pytest

from media_hygiene.index.drawn_faces import add_drawn
from media_hygiene.index.repository import FactsRepository
from media_hygiene.people.config_file import read_people, save_people
from media_hygiene.people.person_actions import RenameDoor
from media_hygiene.person import name_save
from media_hygiene.person.app import PersonApp
from media_hygiene.person.door import with_person
from media_hygiene.person.shelf import ShelfFace
from media_hygiene.report.decisions import read_decisions
from media_hygiene.review.apply_api import ApplyOffer, ApplyStep, applying_door
from media_hygiene.review.http import Request, Response
from media_hygiene.services import people_models
from media_hygiene.services.page_undo import PageUndo
from media_hygiene.share.album_route import WithAlbums
from tests.support.asset_pages import page_text
from tests.support.cli import run
from tests.support.faces import FakeRecipe, face_of
from tests.support.json_calls import JSON, answer, call
from tests.support.pick_pages import PICK_PARTS
from tests.support.runtime import make_runtime, thread_pool

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from PIL import Image
    from typer.testing import CliRunner

    from media_hygiene.config.people_settings import PeopleSettings
    from media_hygiene.faces.models import Face
    from media_hygiene.paths.locations import Locations
    from media_hygiene.review.ending import EndingDoor


NAMES = "POST /person/api/names"
FORGET = "POST /person/api/forget"
GONE = "%IMG_2.png"  # a photo whose faces the audit never looked for
CLIP = "C:\\Holidays\\DSC_0008.AVI"


@dataclass(frozen=True, slots=True)
class TurnedFinder:
    """Sees person 0 on a picture taller than wide only: a photo lying on its side."""

    def find(self, picture: Image.Image) -> tuple[Face, ...]:
        """Find the face of a picture turned upright.

        Args:
            picture: The picture.

        Returns:
            One face when it stands, none otherwise.
        """
        width, height = picture.size
        return (face_of(0, picture.size),) if height > width else ()


@dataclass(frozen=True, slots=True)
class TurnedRecipe:
    """Builds the finder of lying photos."""

    def build(self) -> TurnedFinder:
        """Build it.

        Returns:
            The finder.
        """
        return TurnedFinder()


@dataclass(frozen=True, slots=True)
class Nothing:
    """A page that answers nothing: only its door matters here."""

    async def handle(self, _request: Request) -> Response:
        """Answer every request with 404.

        Returns:
            Not found.
        """
        return Response(HTTPStatus.NOT_FOUND)


@pytest.fixture
def person(
    cli: CliRunner, apps: list[object], doors: list[EndingDoor]
) -> Iterator[PersonApp]:
    """The `/person` of the people page, with a worker pool of its own."""
    assert run(cli, "people").exit_code == 0
    assert apps
    found = _unwrapped(doors[-1].person)
    assert isinstance(found, PersonApp)
    with ThreadPoolExecutor(2) as executor:
        yield dataclasses.replace(found, executor=executor)


def _unwrapped(person: object) -> object:
    """The person page inside its rename (0827) and albums (0657) routes."""
    while isinstance(person, WithAlbums | RenameDoor):
        person = person.app
    return person


def photo(app: PersonApp, typed: str) -> dict[str, object]:
    """The faces of a photo, by its path."""
    return answer(app, "POST /person/api/photo", {"path": typed})


def names(files: object) -> list[str]:
    """The names of the files of the grid."""
    assert isinstance(files, list)
    return [file["name"] for file in files]


def test_a_typed_path_finds_the_photo_its_face_and_that_persons_photos(
    person: PersonApp,
) -> None:
    r"""`C:\\...` → its one face → the four photos of person 0, that one first."""
    found = photo(person, '"C:\\Holidays\\IMG_2.png"')
    assert (found["photo"], found["scanned"]) == ("C:\\Holidays\\IMG_2.png", True)
    faces = found["faces"]
    assert isinstance(faces, list)
    assert len(faces) == 1
    key = faces[0]["key"]
    box = faces[0]["box"]  # where it is on the photo, for the large view (0838)
    assert set(box) == {"x", "y", "w", "h"}
    assert all(0 <= value <= 1 for value in box.values())
    assert call(person, f"GET {faces[0]['face']}").status is HTTPStatus.OK
    liked = answer(person, "POST /person/api/like", {"key": key})
    files = liked["files"]
    assert names(files)[0] == "IMG_2.png"
    assert sorted(names(files)) == ["IMG_0.png", "IMG_1.png", "IMG_2.png", "IMG_3.png"]
    assert liked["known"] is None
    assert call(person, f"GET {files[1]['thumb']}").status is HTTPStatus.OK  # type: ignore[index]


@pytest.mark.parametrize(
    "typed", ["C:\\Holidays\\nope.png", "C:\\..\\..\\etc\\passwd", "C:\\Holidays"]
)
def test_a_path_that_is_not_a_photo_here_is_said_in_one_sentence(
    person: PersonApp, typed: str
) -> None:
    """Missing, outside the photo folders, a folder: a sentence, never an error."""
    found = photo(person, typed)
    assert found["faces"] == []
    assert "is not a photo of the folders this page shows" in str(found["said"])


def test_a_second_look_finds_a_face_on_a_photo_lying_on_its_side(
    person: PersonApp, locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No face upright; turned by 90°, one: kept in the index, then named like any."""
    lying = locations.data_dir / "c" / "Holidays" / "IMG_0.png"
    found = photo(person, "C:\\Family\\IMG_9.png")  # nobody on it, upright
    assert (found["faces"], found["scanned"]) == ([], True)
    assert lying.is_file()
    monkeypatch.setattr(people_models, "models_present", lambda _runtime: False)
    absent = answer(person, "POST /person/api/look", {"path": "C:\\Family\\IMG_9.png"})
    assert "audit --people" in str(absent["said"])
    monkeypatch.setattr(people_models, "models_present", lambda _runtime: True)
    monkeypatch.setattr(people_models, "face_recipe", lambda _runtime: TurnedRecipe())
    looked = answer(person, "POST /person/api/look", {"path": "C:\\Family\\IMG_9.png"})
    faces = looked["faces"]
    assert isinstance(faces, list)
    assert len(faces) == 1  # found at -90° and 90°: the same face, once
    picture = call(person, f"GET {faces[0]['face']}")
    assert (picture.status, picture.content_type.value) == (HTTPStatus.OK, "image/jpeg")
    liked = answer(person, "POST /person/api/like", {"key": faces[0]["key"]})
    assert names(liked["files"])[0] == "IMG_9.png"
    assert len(names(liked["files"])) == 5  # its photo, then person 0's four
    again = photo(person, "C:\\Family\\IMG_9.png")  # read back from the index
    assert len(again["faces"]) == 1  # type: ignore[arg-type]
    twice = answer(person, "POST /person/api/look", {"path": "C:\\Family\\IMG_9.png"})
    assert len(twice["faces"]) == 1  # type: ignore[arg-type]  # nothing new: not doubled
    assert "No new face" in str(twice["said"])


def test_the_photos_set_aside_are_saved_read_back_and_the_person_remembered(
    person: PersonApp, locations: Locations
) -> None:
    """In `chosen`; the face remembered: the same face then names that person."""
    key = photo(person, "C:\\Holidays\\IMG_0.png")["faces"][0]["key"]  # type: ignore[index]
    files = answer(person, "POST /person/api/like", {"key": key})["files"]
    keys = [file["key"] for file in files]  # type: ignore[attr-defined]
    body = {"action": "add", "faces": keys, "label": "Person of IMG_0.png"}
    said = answer(person, "POST /person/api/aside", body)["aside"]
    assert isinstance(said, dict)
    assert (said["count"], said["remembered"]) == (4, 1)
    chosen = read_decisions(locations.reports_dir / "decisions.json").chosen
    assert {PureWindowsPath(file.path).name for file in chosen} == {
        "IMG_0.png",
        "IMG_1.png",
        "IMG_2.png",
        "IMG_3.png",
    }
    again = answer(person, "POST /person/api/like", {"key": key})
    assert all(file["chosen"] for file in again["files"])  # type: ignore[attr-defined]
    known = again["known"]
    assert isinstance(known, dict)
    assert (known["aside"], known["label"]) == (said["person"], "Person of IMG_0.png")
    back = {"action": "remove", "faces": keys}
    assert answer(person, "POST /person/api/aside", back)["aside"]["count"] == 0  # type: ignore[index]
    assert answer(person, "POST /person/api/like", {"key": key})["known"] is None


def test_the_page_answers_on_the_loopback_only_and_from_any_page(
    person: PersonApp, doors: list[EndingDoor]
) -> None:
    """The page, its query; another host refused; the people page's door routes it."""
    for path in ("/person", "/person?path=C%3A%5Cx.jpg"):
        page = call(person, f"GET {path}")
        assert page.status is HTTPStatus.OK
        # The naming combo reaches the page's script, not only the album bar's.
        assert page_text(page.body).count("function comboAttach(") == 2
        assert 'id="confirmGuesses"' in page_text(page.body)  # one click: the ≈ names
        assert "function guessedName(" in page_text(
            page.body
        )  # unnamed seed: its ≈ name
        assert '<option value="todo" selected>' in page_text(page.body)
        assert 'data-size="xl"' in page_text(page.body)  # tiles big enough for children
        assert "function pathNames(" in page_text(page.body)  # 📁 the names of the path
        for part in PICK_PARTS:  # the shared parts of a page of photos to pick
            assert page_text(page.body).count(part) == 1, part
    far = Request("GET", "/person", {"host": "example.com"}, b"")
    assert asyncio.run(person.handle(far)).status is HTTPStatus.FORBIDDEN
    assert call(person, "POST /person/api/like", {"key": "x"}).status is (
        HTTPStatus.BAD_REQUEST
    )
    door = doors[-1]
    routed = asyncio.run(door.handle(Request("GET", "/person", JSON, b"")))
    assert b'id="grid"' in routed.body


def test_apply_now_shows_when_the_page_serving_it_was_opened_from_home(
    locations: Locations,
) -> None:
    """The host's step, ended the same way; refused while nothing is set aside."""
    offer = ApplyOffer(lambda: ApplyStep(7, "mh clean"), lambda: True)
    door = with_person(
        applying_door(Nothing(), offer), make_runtime(locations), thread_pool()
    )
    person = _unwrapped(door.person)
    assert isinstance(person, PersonApp)
    assert b'id="applyNow"' in call(person, "GET /person").body
    refused = call(person, "POST /person/api/apply", {})
    assert refused.status is HTTPStatus.CONFLICT  # the host had something, not /person
    assert "Nothing set aside." in refused.body.decode()
    assert door.ending.asked is None
    alone = with_person(
        applying_door(Nothing(), ApplyOffer(None, lambda: True)),
        make_runtime(locations),
        thread_pool(),
    )
    bare = _unwrapped(alone.person)
    assert isinstance(bare, PersonApp)
    assert b'id="applyNow"' not in call(bare, "GET /person").body
    assert call(bare, "POST /person/api/apply", {}).status is HTTPStatus.NOT_FOUND


def test_the_person_page_undoes_the_run_of_its_host(locations: Locations) -> None:
    """A host that stays open: toast and route; no Undo given: neither (0621)."""
    runtime = make_runtime(locations)
    offer = ApplyOffer(
        lambda: ApplyStep(7, "mh clean"), lambda: True, PageUndo(runtime)
    )
    door = with_person(applying_door(Nothing(), offer), runtime, thread_pool())
    person = _unwrapped(door.person)
    assert isinstance(person, PersonApp)
    page = call(person, "GET /person").body
    assert b'id="mhUndoToast"' in page
    assert b'"/person/api/undo-run"' in page
    latest = call(person, "GET /person/api/undo-run")
    assert latest.status is HTTPStatus.OK
    assert b'"run_id"' in latest.body


def test_each_photo_found_opens_the_page_again_on_itself(person: PersonApp) -> None:
    """Its host path rides with it: the 👤 of the card and of the large view."""
    key = photo(person, "C:\\Holidays\\IMG_0.png")["faces"][0]["key"]  # type: ignore[index]
    files = answer(person, "POST /person/api/like", {"key": key})["files"]
    assert isinstance(files, list)
    assert {file["path"] for file in files} == {file["where"] for file in files}
    assert "C:\\Family\\IMG_1.png" in {file["path"] for file in files}
    page = page_text(call(person, "GET /person").body)
    assert '"/person?path=" + encodeURIComponent(file.path)' in page


def _named(item: object) -> object:
    """The name tag of a face or a tile."""
    assert isinstance(item, dict)
    return item["named"]


def test_a_face_named_on_person_is_saved_read_back_and_shown_named(
    person: PersonApp, locations: Locations
) -> None:
    """0714: "This is Juliette" → config.toml; the face then says ✓ Juliette."""
    found = photo(person, "C:\\Holidays\\IMG_0.png")
    assert found["writable"] is True
    face = found["faces"][0]  # type: ignore[index]
    assert _named(face) is None
    body = {"action": "name", "name": "Juliette", "faces": [face["key"]]}
    saved = answer(person, "POST /person/api/names", body)
    assert "Juliette, 1 confirmed face" in str(saved["saved"])
    assert saved["people"] == ["Juliette"]
    assert "Juliette" in locations.config_file.read_text(encoding="utf-8") or any(
        (locations.config_file.parent / "people").glob("*.toml")
    )
    again = photo(person, "C:\\Holidays\\IMG_0.png")["faces"][0]  # type: ignore[index]
    assert _named(again) == {"name": "Juliette", "how": "confirmed", "not": []}


def test_confirming_n_tiles_records_exactly_those_and_not_someone_elses(
    person: PersonApp,
) -> None:
    """Two tiles confirmed: 3 faces; "not Ann" then drops a tile."""
    key = photo(person, "C:\\Holidays\\IMG_0.png")["faces"][0]["key"]  # type: ignore[index]
    answer(
        person,
        "POST /person/api/names",
        {"action": "name", "name": "Ann", "faces": [key]},
    )
    files = answer(person, "POST /person/api/like", {"key": key})["files"]
    assert isinstance(files, list)
    two = [file["key"] for file in files[1:3]]
    body = {"action": "name", "name": "Ann", "faces": two}
    assert "Ann, 3 confirmed faces" in str(
        answer(person, "POST /person/api/names", body)["saved"]
    )
    last = files[3]["key"]
    body = {"action": "reject", "name": "Ann", "faces": [last]}
    assert "is not Ann" in str(answer(person, "POST /person/api/names", body)["saved"])
    after = answer(person, "POST /person/api/like", {"key": key})["files"]
    assert isinstance(after, list)
    assert last not in [file["key"] for file in after]
    assert [_named(file)["how"] for file in after] == ["confirmed"] * 3  # type: ignore[index]


def test_a_face_of_a_second_look_or_without_config_cannot_be_named(
    person: PersonApp,
) -> None:
    """An unknown shelf number names no face: said, nothing written."""
    body = {"action": "name", "name": "Ann", "faces": [999]}
    assert "error" in answer(person, "POST /person/api/names", body)
    assert call(person, "POST /person/api/names", {"action": "x"}).status is (
        HTTPStatus.BAD_REQUEST
    )


def test_a_face_said_not_to_be_the_name_leaves_the_likeness_too(
    person: PersonApp,
) -> None:
    """0714 step 6: the cross "not Ann" takes that face out of the mean too."""
    key = photo(person, "C:\\Holidays\\IMG_0.png")["faces"][0]["key"]  # type: ignore[index]
    every = len(person.finder.kept(str(key)))
    answer(
        person,
        "POST /person/api/names",
        {"action": "name", "name": "Ann", "faces": [key]},
    )
    files = answer(person, "POST /person/api/like", {"key": key})["files"]
    assert isinstance(files, list)
    body = {"action": "reject", "name": "Ann", "faces": [files[-1]["key"]]}
    answer(person, "POST /person/api/names", body)
    assert len(person.finder.kept(str(key))) == every - 1


def test_the_large_view_and_the_people_page_lead_to_person(
    person: PersonApp, doors: list[EndingDoor]
) -> None:
    """Who is on the photo (`#viewerWho`, asked when opened), the people page's link."""
    page = page_text(call(person, "GET /person").body)
    assert 'id="viewerWho"' in page
    assert "/person/api/photo" in page  # pick_who.js.j2: one request per photo opened
    assert "&face=" in page
    home = asyncio.run(doors[-1].handle(Request("GET", "/", JSON, b"")))
    assert b'id="personPage" href="/person"' in home.body
    assert "function pathPickLine(" in page_text(
        home.body
    )  # 📁 pick the faces a path names
    assert 'data-key="mh-people-view"' in page_text(
        home.body
    )  # S M L XL and the panel, as /person
    assert 'personLink").remove()' not in page_text(
        home.body
    )  # 👤 in its large view too


def test_the_person_verb_refuses_a_path_that_is_not_a_photo(cli: CliRunner) -> None:
    """`mh person` on a path outside the photo folders: said, exit 2, nothing served."""
    result = run(cli, "person", "C:\\nowhere\\x.jpg")
    assert result.exit_code == 2
    assert "is not a photo" in result.output


def test_a_face_drawn_by_hand_is_kept_searched_and_a_blank_box_writes_nothing(
    person: PersonApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0715: the photo to draw on; a box on a face → that person's photos."""
    monkeypatch.setattr(people_models, "models_present", lambda _runtime: True)
    monkeypatch.setattr(people_models, "face_recipe", lambda _runtime: FakeRecipe())
    draw = "POST /person/api/draw"
    picture = answer(person, draw, {"path": "C:\\Family\\IMG_9.png"})["picture"]
    assert call(person, f"GET {picture}").status is HTTPStatus.OK
    shown = int(
        str(picture).partition("?")[0].rsplit("/", maxsplit=1)[-1].removesuffix(".jpg")
    )
    assert answer(person, "POST /person/api/like", {"key": shown})["files"] == []
    blank = {"path": "C:\\Family\\IMG_9.png", "box": [0.1, 0.1, 0.8, 0.8]}
    said = answer(person, draw, blank)
    assert (said["faces"], "Too small or blurred" in str(said["said"])) == ([], True)
    assert photo(person, "C:\\Family\\IMG_9.png")["faces"] == []  # nothing written
    empty = {"path": "C:\\Family\\IMG_9.png", "box": [0.5, 0.5, 0.0, 0.0]}
    assert answer(person, draw, empty)["faces"] == []
    before = len(photo(person, "C:\\Holidays\\IMG_2.png")["faces"])  # type: ignore[arg-type]
    again = {"path": "C:\\Holidays\\IMG_2.png", "box": [0.2, 0.2, 0.6, 0.6]}
    twin = answer(person, draw, again)  # the face the audit found: chosen, not added
    assert "already on the photo" in str(twin["said"]), twin
    assert twin["faces"][0]["drawn"] is False  # type: ignore[index]
    assert len(photo(person, "C:\\Holidays\\IMG_2.png")["faces"]) == before  # type: ignore[arg-type]
    box = {"path": "C:\\Holidays\\IMG_2.png", "box": [0.0, 0.0, 0.4, 0.4]}
    kept = answer(person, draw, box)
    assert kept.get("drawn") is True, kept
    key = kept["faces"][0]["key"]  # type: ignore[index]
    assert len(photo(person, "C:\\Holidays\\IMG_2.png")["faces"]) == before + 1  # type: ignore[arg-type]
    liked = answer(person, "POST /person/api/like", {"key": key})
    assert names(liked["files"])[0] == "IMG_2.png"
    assert sorted(names(liked["files"])) == [
        "IMG_0.png",
        "IMG_1.png",
        "IMG_2.png",
        "IMG_3.png",
    ]


def test_a_face_drawn_by_mistake_is_forgotten_with_its_name_read_back(
    person: PersonApp, locations: Locations
) -> None:
    """The cross of a face drawn: its name leaves config.toml, its row the index."""
    path = person.finder.place.resolve("C:\\Holidays\\IMG_2.png")
    index = person.finder.faces
    assert path is not None
    assert index.file is not None
    with FactsRepository.open(index.file) as repository:
        drawn = (path, face_of(1, (40, 40)))
        assert add_drawn(repository.connection, index.model, drawn) is not None
    index.refresh()
    faces = photo(person, "C:\\Holidays\\IMG_2.png")["faces"]
    assert isinstance(faces, list)
    assert [face["drawn"] for face in faces] == [False, True]
    found, mistake = faces[0]["key"], faces[1]["key"]
    body = {"action": "name", "name": "Ann", "faces": [mistake]}
    assert "Ann, 1 confirmed face" in str(answer(person, NAMES, body)["saved"])
    said = answer(person, FORGET, {"key": mistake})
    assert "this photo has 1 face now" in str(said["saved"]), said
    assert not read_people(locations.config_file).person  # Ann had that face only
    left = photo(person, "C:\\Holidays\\IMG_2.png")["faces"]
    assert isinstance(left, list)
    assert [face["key"] for face in left] == [found]
    refused = answer(person, FORGET, {"key": found})  # the audit's: never forgotten
    assert "Only a face drawn by hand" in str(refused["error"])
    assert len(photo(person, "C:\\Holidays\\IMG_2.png")["faces"]) == 1  # type: ignore[arg-type]
    assert call(person, FORGET, {"key": -1}).status is HTTPStatus.BAD_REQUEST


def test_two_faces_drawn_too_blurred_are_named_and_forgotten_apart(
    person: PersonApp,
) -> None:
    """Two blurred faces drawn share an empty vector: each keeps its own key."""
    path = person.finder.place.resolve("C:\\Holidays\\IMG_2.png")
    index = person.finder.faces
    assert path is not None
    assert index.file is not None
    person.finder.shelf.add(ShelfFace(path, b""))  # the photo shown to draw on
    for one in (1, 2):
        blurred = dataclasses.replace(face_of(one, (40, 40)), sharpness=1.0)
        with FactsRepository.open(index.file) as repository:
            assert add_drawn(repository.connection, index.model, (path, blurred))
    index.refresh()
    faces = photo(person, "C:\\Holidays\\IMG_2.png")["faces"]
    assert isinstance(faces, list)
    keys = [face["key"] for face in faces if face["drawn"]]
    assert len(set(keys)) == 2, faces
    for key, name in zip(keys, ("Steph", "Paula"), strict=True):
        body = {"action": "name", "name": name, "faces": [key]}
        assert "1 confirmed face" in str(answer(person, NAMES, body)["saved"])
    said = answer(person, FORGET, {"key": keys[1]})
    assert "this photo has 2 faces now" in str(said["saved"]), said
    left = photo(person, "C:\\Holidays\\IMG_2.png")["faces"]
    assert isinstance(left, list)
    assert [face["named"]["name"] for face in left if face["drawn"]] == ["Steph"]


def test_a_name_is_on_a_photo_once_and_its_cross_takes_a_confirmed_name_off(
    person: PersonApp,
) -> None:
    """Naming a face Ann takes Ann off its photo's other face; the cross clears it."""
    path = person.finder.place.resolve("C:\\Holidays\\IMG_2.png")
    index = person.finder.faces
    assert path is not None
    assert index.file is not None
    with FactsRepository.open(index.file) as repository:
        assert add_drawn(
            repository.connection, index.model, (path, face_of(1, (40, 40)))
        )
    index.refresh()
    faces = photo(person, "C:\\Holidays\\IMG_2.png")["faces"]
    assert isinstance(faces, list)
    first, second = faces[0]["key"], faces[1]["key"]
    for key in (first, second):
        answer(person, NAMES, {"action": "name", "name": "Ann", "faces": [key]})
    named = photo(person, "C:\\Holidays\\IMG_2.png")["faces"]
    assert isinstance(named, list)
    assert [(face["named"] or {}).get("name") or None for face in named] == [
        None,
        "Ann",
    ]
    body = {"action": "unname", "name": "Ann", "faces": [second]}
    assert "is not Ann" in str(answer(person, NAMES, body)["saved"])
    left = photo(person, "C:\\Holidays\\IMG_2.png")["faces"]
    assert isinstance(left, list)
    assert [(face["named"] or {}).get("name") or None for face in left] == [None, None]


def test_a_photo_never_analysed_gets_its_faces_now_kept_in_the_index(
    person: PersonApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Not scanned → `/api/scan` finds its face, keeps it: the photo is scanned now."""
    typed = "C:\\Holidays\\IMG_2.png"
    index = person.finder.faces.file
    assert index is not None
    with FactsRepository.open(index) as repository:  # as if the audit never saw it
        repository.connection.execute("DELETE FROM faces WHERE path LIKE ?", (GONE,))
        repository.connection.execute(
            "DELETE FROM face_scans WHERE path LIKE ?", (GONE,)
        )
        repository.connection.commit()
    person.finder.faces.refresh()
    before = photo(person, typed)
    assert (before["faces"], before["scanned"]) == ([], False)
    monkeypatch.setattr(people_models, "models_present", lambda _runtime: True)
    monkeypatch.setattr(people_models, "face_recipe", lambda _runtime: FakeRecipe())
    scanned = answer(person, "POST /person/api/scan", {"path": typed})
    assert scanned["scanned"] is True
    assert isinstance(scanned["faces"], list)
    assert len(scanned["faces"]) == 1
    again = photo(person, typed)  # read back from the index
    assert (len(again["faces"]), again["scanned"]) == (1, True)  # type: ignore[arg-type]


def test_a_video_is_said_to_be_one_never_analysed(
    person: PersonApp, locations: Locations
) -> None:
    """A video's path: one sentence (faces in photos only), for every route."""
    clip = locations.data_dir / "c" / "Holidays" / "DSC_0008.AVI"
    clip.write_bytes(b"RIFF0000AVI ")
    for route in ("photo", "scan", "look"):
        said = answer(person, f"POST /person/api/{route}", {"path": CLIP})
        assert said["faces"] == []
        assert "This is a video" in str(said["said"])


def test_a_photo_scanned_before_0841_is_topped_up_its_face_not_doubled(
    person: PersonApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Scanned, not topped: offered again; the scan adds nothing it has already."""
    typed = "C:\\Holidays\\IMG_2.png"
    index = person.finder.faces.file
    assert index is not None
    with FactsRepository.open(index) as repository:
        repository.connection.execute("DELETE FROM face_tops")
        repository.connection.commit()
    before = photo(person, typed)
    assert (len(before["faces"]), before["scanned"]) == (1, False)  # type: ignore[arg-type]
    monkeypatch.setattr(people_models, "models_present", lambda _runtime: True)
    monkeypatch.setattr(people_models, "face_recipe", lambda _runtime: FakeRecipe())
    scanned = answer(person, "POST /person/api/scan", {"path": typed})
    assert scanned["scanned"] is True
    faces = scanned["faces"]
    assert isinstance(faces, list)
    assert [face["box"] for face in faces] == [  # the same face, not doubled
        face["box"]
        for face in before["faces"]  # type: ignore[attr-defined]
    ]


def test_names_confirmed_together_are_saved_in_one_write(
    person: PersonApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    """*Confirm the names guessed: N*: one request, `[people]` written once."""
    key = photo(person, "C:\\Holidays\\IMG_0.png")["faces"][0]["key"]  # type: ignore[index]
    files = answer(person, "POST /person/api/like", {"key": key})["files"]
    assert isinstance(files, list)
    keys = [file["key"] for file in files[:3]]
    writes: list[object] = []

    def counted(config_file: Path, wanted: PeopleSettings) -> None:
        writes.append(wanted)
        save_people(config_file, wanted)

    monkeypatch.setattr(name_save, "save_people", counted)
    body = {
        "action": "move",
        "name": "Ann",
        "faces": [keys[0]],
        "source": "",
        "also": [
            {"name": "Bob", "faces": [keys[1]]},
            {"name": "Cy", "faces": [keys[2]]},
        ],
    }
    saved = answer(person, "POST /person/api/names", body)
    assert len(writes) == 1
    people = saved["people"]
    assert isinstance(people, list)
    assert sorted(people) == ["Ann", "Bob", "Cy"]
    for name in ("Ann", "Bob", "Cy"):
        assert f"{name}, 1 confirmed face" in str(saved["saved"])


def test_a_face_nobody_named_is_ignored_for_good_then_taken_back(
    person: PersonApp, locations: Locations
) -> None:
    """0843: the cross of "? nobody" → ignored, read back; ↩ → to name again."""
    face = photo(person, "C:\\Holidays\\IMG_0.png")["faces"][0]  # type: ignore[index]
    body = {"action": "ignore", "faces": [face["key"]]}
    saved = answer(person, NAMES, body)
    assert "never offered again" in str(saved["saved"])
    files = (locations.config_file.parent / "people").glob("*.toml")
    assert any("IMG_0" in one.read_text(encoding="utf-8") for one in files)
    again = photo(person, "C:\\Holidays\\IMG_0.png")["faces"][0]  # type: ignore[index]
    assert _named(again) == {"name": "", "how": "ignored", "not": [], "own": True}
    body = {"action": "unignore", "faces": [face["key"]]}
    assert "no longer ignored" in str(answer(person, NAMES, body)["saved"])
    back = photo(person, "C:\\Holidays\\IMG_0.png")["faces"][0]  # type: ignore[index]
    assert _named(back) is None
