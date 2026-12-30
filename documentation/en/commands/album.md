# `album`: an album as a folder on the disk, without a copy

[Documentation](../README.md) › [Commands](../reference-commands.md) › `album` · 🇫🇷 [Français](../../fr/commands/album.md)

## In short

**Give an album its own folder in the Explorer ("Crete 2023", "My best photos") without copying
a photo: no extra space used.**

An **album** is the named list of photos you make in [`library`](library.md#put-photos-in-an-album),
[the folders of `library`](library.md#walk-through-your-folders) or the burst review, saved in `albums.json`. It has several uses, all under
*Share* in the home page and `mh menu`. An album is **a selection to keep** and show again: to
show photos on the TV once, no album is needed (**▶ Slideshow ▾** in the bar of `library`, see [`slideshow`](slideshow.md)).

| Use | Command |
|---|---|
| On the TV | [`slideshow --album "Crete 2023"`](slideshow.md) |
| On your phone, at home | [the albums' page](home.md#your-albums-on-the-phone) |
| Ready to send by mail | [`share --album "Crete 2023"`](share.md) |
| A folder of links on the disk | `album "Crete 2023"`, this page |

`album` makes that folder of **hard links**: a second name for the same file, neither copied nor
moved, in one folder whatever folders the photos come from. Without `--apply`, it only shows
what it would do.

**When**: once the album exists, after an [`audit`](audit.md) (a photo of the album moved since
is found again by its content).

**Try it**:

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\reports:/reports" `
  -v "$HOME\media-hygiene\config:/config" `
  cavo789/media-hygiene album "Crete 2023"
```

## At a glance

| | |
|---|---|
| Your photos | ✋ Acts with `--apply` only: adds second names (hard links); no photo is copied, moved nor deleted. |
| Needs | `/reports` (the albums, `albums.json`); with `--apply`, your folders **without** `:ro` and `/journal`. |
| Recommended | `/cache` (to find a photo moved since; needed for `--rating`), `/config` (the `[album]` folder). |
| Writes | The album folder, its links and a `.media-hygiene-album` file; the journal. `albums.json` is only read. |
| Undo | [`undo <run>`](undo.md) removes the links and the folders it created; the originals stay. |
| With `mh` | `mh album "Crete 2023"`. |

## Run it

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "C:\Photos:/data/c/Photos" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\journal:/journal" `
  -v "$HOME\media-hygiene\reports:/reports" `
  -v "$HOME\media-hygiene\config:/config" `
  cavo789/media-hygiene album "Crete 2023"
```

It shows the album folder, the files of the album, the links to make, those already in the
folder, and those it cannot link (*Not found*: moved or deleted since they were added, *On another
disk or mount*), then *💡 Nothing was changed: add --apply to make the links*. Add `--apply` to
make them. The name is the album's, whatever its case: `album "crete 2023"` makes the folder
`Crete 2023`.

## From the albums page

On the PC, open an album and click **📁 Make the folder in Explorer**, for instance to upload
its photos to a print service in full quality. No photo is copied, no extra space, no duplicate.
It first shows what it will do (links to make, to remove, files not found) and states the count
on its button; nothing happens before that click. The answer gives the `mh undo <run>` line.

It needs your photos without `:ro` and a persistent `/journal`: otherwise it says so in one line.
A retouch of a photo in the folder changes the original too: it is the same file.

With a paired TV, each card of the albums page has a **📺**: one click starts that album on the TV
and opens its remote in a new tab; no TV paired, no button.

The **📁 Albums folder** line of the albums page says the folder as read back from
`config.toml`; **Change** sets it: pick a drive (or mounted folder) in the list, which starts the path with `_Albums` after it, then type another name to make a new folder. **📂 Pick in my folders…** opens the same tree of folders as the library in a window: a click on a folder saves it, read back from `config.toml` and shown (the typed field stays the fast path). It asks where the albums go only when no folder is known (with the same 📂 button). The
folder must be on the same disk and in the same `-v` as the photos, outside the protected folders;
exFAT refuses hard links. Folders made in the old folder (or in `Albums`, the default before
`_Albums`) are offered **Move the N album folders made in …**: each album is made again in the
new folder (one run per album, `mh undo <run>`), the old one emptied of what media-hygiene made. A
file you put there yourself stays, said, and so does its folder. These controls are on the PC
only, never on a phone nor a 24 h link.

## Without an album: a selection of the classify plan

After [`classify`](classify.md), `album` can also gather a selection of its plan, without an
album saved first: `album "Christmas" --category Christmas`. Each option below picks from the
plan **instead of** `albums.json`; given together, every option must match: `--category Christmas
--rating 4` gathers the best Christmas photos. Case does not matter. More:
[Sorting, step 12](../sort/12-albums.md#choose-what-the-album-gathers).

## Options

| Option | What it does |
|---|---|
| `NAME` | The album's name, as `library` saved it: the folder holding its links (required). |
| `--category NAME` | Instead of a saved album: the files of this category, as the edited `classify` workbook says. |
| `--event EVENT` | The files of this event: its id (Events sheet) or its name. |
| `--rule NAME` | The files the `[[classify.rules]]` entry of this name decided. |
| `--rating N` | The files given at least N stars (1 to 5) in Windows, as the audit read them. |
| `--workbook PATH` | The `classify` workbook to read; the latest `classify` run's by default. |
| `--apply` | Make the links; without it, only show what the album gathers. |

## Good to know

- **Where the albums go**: `root` in the `[album]` section of `config.toml`; empty, an `_Albums`
  folder in the `target` of `[classify]`.
- **A read-me at the root of the albums' folder**, `READ-ME - managed by Media Hygiene.txt`, says
  what the folder is; never in an album, so it never lands in a selection you send. Written once,
  in the language of that run; `undo` removes it unless other albums remain.
- **A hard link never leaves its disk, nor its `-v`**: mount the folder holding both the photos
  and the albums (`C:\Photos` for `C:\Photos\_Albums`).
- **Run it again** later, after adding photos to the album: only the new photos are added; a
  photo is never linked twice. The link of a photo taken out of the album is removed (listed
  first under *Links to remove*; the photo stays where it is, `undo` links it again). A file
  copied into the folder by hand (its only copy) is never touched, nor a link whose photo lies
  outside the analysed folders; while a photo of the album is not found, no link is removed.
- **Never seen as duplicates**: `audit`, `clean`, `classify` and `sort` skip every folder holding
  `.media-hygiene-album`. Keep that file.
- A photo edited in the album is edited in its sorted folder too: it is the same file.
- A disk that refuses hard links (FAT, exFAT, some network shares) stops `album` at the first
  refusal, with the reason.

## Go further

- [`library`: put photos in an album](library.md#put-photos-in-an-album)
- [`share`: the album ready to send](share.md)
- [Sorting, step 12: albums](../sort/12-albums.md)

## The built-in help

<details>
<summary><code>album --help</code></summary>

<!-- capture: help-album.txt -->
```text
 Usage: media-hygiene album [OPTIONS] {name}

 Make an album's folder on the disk, as hard links: nothing is copied nor moved
 (journaled, undoable).

╭─ Arguments ──────────────────────────────────────────────────────────────────╮
│ *    name      NAME  The album's name, as search saved it: the folder        │
│                      holding its links.                                      │
│                      [required]                                              │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --category          NAME  Instead of a saved album: the files of this        │
│                           category, as the edited classify workbook says.    │
│ --event             NAME  The files of this event: its id or its name.       │
│ --apply                   Make the links; without it, only show what the     │
│                           album gathers.                                     │
│ --help      -h            Show this message and exit.                        │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Advanced options ───────────────────────────────────────────────────────────╮
│ --rule            NAME             The files the classify rule of this name  │
│                                    decided.                                  │
│ --rating          STARS [1<=x<=5]  The files given at least these stars in   │
│                                    Windows (1 to 5).                         │
│ --workbook        FILE             The classify workbook to read; the latest │
│                                    classify run's by default.                │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Advanced: folders (override folders.* of config.toml) ──────────────────────╮
│ --backup        FOLDER  A backup or an old disk, mounted read-only: never    │
│                         changed, and not refused for being read-only (mh     │
│                         passes your backups). Repeatable.                    │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [All commands](../reference-commands.md) · [Documentation](../README.md)
