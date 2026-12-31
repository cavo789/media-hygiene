# `import`: bring in what only a folder holds (NAS, USB disk, SD card)

[Documentation](../README.md) › [Commands](../reference-commands.md) › `import` · 🇫🇷 [Français](../../fr/commands/import.md)

## In short

**Copy into your photos the photos and videos only a folder has: your NAS, a USB disk, an SD
card, an old disk. Never the ones you set aside or deleted on purpose.**

Your NAS (or an old disk) is a [backup folder](../clean/05-choose-the-kept-copy.md#compare-a-backup-or-an-old-disk):
the audit compares it with your photos and says what only it holds. `import` copies those
files into your photos, each one checked, so the NAS is never needed to keep them. Matched by
content (SHA-256), whatever their name or place.

**When**: once a backup folder is added (`mh folders add --backup \\NAS\Photos`), after an
[`audit`](audit.md) said *files are only in it, never in your photos*. Or at once, for a folder
you plug in now (an SD card, a friend's USB disk): name it on the command, nothing to add first.
A phone over USB has no drive letter: [`mh import --phone`](#from-a-phone-mh-import---phone)
copies its new photos, Windows reading it itself.

**Try it**:

```powershell
mh import            # your backup folders (the NAS)
mh import E:\DCIM    # that folder only: read, never added to mh
mh import --phone    # a phone over USB, Windows only: below
```

## At a glance

| | |
|---|---|
| Your photos | ✋ Acts: copies files **into** your photos (below `From NAS`, `From E`…), never changes one there. |
| The folder | Only read (mounted `:ro`): nothing on the NAS, the disk or the card is written, moved nor deleted. |
| Needs | A backup folder, or a folder named on the command; your photo folders **without** `:ro`; `/journal`; `/cache`. |
| Undo | [`undo <run>`](undo.md) removes the copies (a copy you edited since is kept). |
| With `mh` | `mh import`, `mh import E:\DCIM`, `mh import --yes`. |

## See them first: `mh import --pick`

The page to start with: the files only the folder holds, **as photos**, before anything is copied.
Pick photos as on every page of tiles: a click picks one, Ctrl+click adds or takes out one,
Shift+click every file from the last one clicked, a drag draws a rectangle, Ctrl+A picks every
file shown, I inverts the picking, Enter or a double click shows a photo large. **⊘ Leave out** keeps them out of the copy (saved, read back from the disk, in
`import-left-out.json` of the reports folder: still left out next time, until **↩ Bring back**). **📥 Copy these N files** states its count and copies those: each one checked, journaled,
`mh undo <run>` removes them. The folder is only read. Then the steps of `[imports] then` run, as
after a phone: in the window of `mh`, each with its own question, followed on the home page
([below](#from-a-phone-mh-import---phone)), when the page was opened from the home page or once a page typed in a
console ends (Windows; with the `mh` of WSL, the page says to audit again).

```powershell
mh import --pick            # your backup folders; on the home page: See what only the NAS holds
mh import --pick E:\DCIM    # that folder only
```

Plain `mh import` stays the fast path, for a large collection: it copies them all without showing
them, and says so.

## What is copied, what is not

`import` audits first, with the backup, then sorts what only the backup holds:

- **Copied**: the files whose content was never in your photos.
- **Not proposed, counted apart**: the ones you **set aside** before (a burst shot, a near copy,
  a photo chosen or unwanted, in the quarantine or purged since), and the ones you **deleted**
  in the Explorer, confirmed or still waiting for [`review --gone`](review.md). The audit says
  how many: *2 other files are ones you set aside or deleted before: not proposed.* A deletion by
  mistake? The file is still on the NAS: copy it by hand.
- **Listed apart**: a photo whose **near copy** is in your photos (another size or format, a
  HEIC on the NAS and its JPG on the PC): *probably in your photos already*, not copied.
- **Once**: two identical files of the backup (same size, same start and end) are copied once.

The copies go to **`From <source>`** in your first photo folder: `From NAS` for a network
share, `From E` for a folder of drive `E:`, its folders kept below it
(`C:\Photos\From NAS\2019\Été\IMG_0007.jpg`, `C:\Photos\From E\100CANON\IMG_0008.jpg`), or to
the folder of `--to`. A file already copied by an earlier import, wherever it is now, is in
your photos: never copied twice. Sort them later
with [`classify`](classify.md) and [`sort`](sort.md), as any folder.

## How a copy is made

Each file is journaled first, copied under a temporary name (the NAS is read once, hashed as it
is read), read back and compared with the source (SHA-256), then given its name and its
modification time. A name taken meanwhile is never replaced. The next audit sees the copies as
your photos: nothing is left to import.

## Speed

Over the network, only the list of the NAS's files is read for most of them (size, date: 253
files in 0.1 s, measured). Of a file of the same size as one of your photos, only its first and
last 64 KB are read: same size and same start and end, it is in your photos. The NAS is never
read whole, only the files really copied are. Through Docker Desktop a NAS is read at about
**15 MB/s** (measured on a Synology over Ethernet): 300 GB of photos of 5 MB, about 8 minutes for
a first comparison instead of 5 h 30 read whole (estimated from that rate); the next ones only
read what changed.

The trade-off: a NAS file whose start and end match one of your photos but whose middle differs
counts as in your photos. It stays on the NAS: nothing is lost.

## From a phone: `mh import --phone`

```powershell
mh import --phone                       # into <your first photo folder>\Phone\<the phone's name>
mh import --phone --to "D:\From phones" # elsewhere, then a folder per phone
mh import --phone --only Camera         # only the folder DCIM\Camera of the phone
mh import --phone --free                # then free the phone: below
mh import --phone --since today         # only today's photos (week, month, all, 2026-10-29)
```

**A period** (`--since`): without it, `mh import --phone` takes what came **since the last
import** (the first one takes all); `--since today`, `week` (the last 7 days), `month` (this
month), `all` or a day (`2026-10-29`). A file's day is the date in its name (`IMG_20261029_…`,
`Screenshot_2026-10-29…`), else its modified time on the phone. The older new files stay on the
phone and are counted: *Left on the phone: 1,240 older photos and videos*. `--since` works for a
folder too (`mh import E:\DCIM --since month`), whose default stays every file. On the home page,
*Copy the new photos of the phone* asks it first with one button each: **Since the last import**
(the default), **Today**, **This week**, **This month**, **All**; `mh menu` runs it since the last
import.

**One folder per phone**: the copies go to a folder named after the phone, the name Windows
shows in *This PC* (the phone's own device name). Two phones of the same model left at their
factory name (*Galaxy A71*) would share one folder: give each its own name first (Samsung:
*Settings › About phone › Edit*; Pixel: *Settings › About phone › Device name*), then plug it
in again. `mh` says so (💡) when the name looks like a factory one. Folders already made are
not renamed.

Plug the phone in over USB, unlock it and choose *File transfer* (iPhone: *Trust this
computer*), and **keep it unlocked, screen on** until `mh` is done: asleep or locked, a phone
shows Windows no storage at all. Then `mh import --phone` says *answers but shows no storage: wake it up
and unlock it…* and waits for it, up to a minute. It finds the phone (several phones: it asks
which one), lists its `DCIM` folder
(about 30 seconds per 1,000 files), then copies **only** what your library does not hold yet:

- **already in your library**: a file of the same name (case ignored) and the same size that an
  audit has seen, on any of your disks, plugged in or not;
- **set aside on purpose before**: a burst shot, a near copy, a photo you chose to remove
  ([cleaning, step 9](../clean/09-undo-history-purge.md#what-you-set-aside-stays-set-aside)),
  whether its quarantine is still there or purged;
- **already copied** into that folder by an earlier `mh import --phone`.

It ends with what it read back from the folder: *New photos and videos copied: 212 (1.40 GB,
18.5 MB/s)*, then each count left out (*Also on the phone, skipped: 164 you set aside earlier*:
files of the phone, not of the copy). Then it runs the steps of `[imports] then` in
`config.toml` (one box per step under *Copy the new photos of the phone* on the home page: a box switched
writes the file, and the page shows what it read back), said first (*After the import: audit > copies > bursts > tags > places*): **audit**, so that the new
files join your library and [`library`](library.md) (in the home page when it is open and the audit
is the only step, else in the console); **copies** (the new files that are exact copies of
another, the same photo twice or one your library already holds, go to the quarantine like a
[`clean`](clean.md), before the tags: *🧹 3 copies among the new files set aside*, `mh undo` puts
them back); **bursts** (the [burst review](review.md) opens in the browser on the **new photos'
series only** while the next steps run; no series, no page); **tags** 🤖 (the local AI model
describes the new photos; when it is not running, `tags` says so and the chain goes on);
**places** 🌐 (the new spots named online, after their own question). With `tags` switched off, nothing runs beside the burst page: it stays in front, and the chain goes on
when it closes, with no question to answer first. With `tags` on, when the burst page was
open: *Done on the burst page? Press Enter*, then the shots you set aside go to the quarantine
(`clean --decisions import-bursts.json`, its own question). Last, *✨ All done: 42 new photos and
videos in your library, 4 copies set aside, 2 burst series reviewed (3 shots set aside)* (the copies the `copies` step set aside, kept in a small file of `/reports` for this line; the series once the burst page
saw them), the name proposed for the new photos and the slideshow of **this import
only**: *📺 Your slideshow "Walk in Liège" is ready: mh slideshow --folder "…" --since today*, then *Show it on the TV now? (y/N)*.
Remove a step from `then` to switch it off (`then = []`: nothing runs). 🔒 Without `--free`, the phone is only read: nothing on
it is deleted, moved or renamed.

**The steps stay followed.** Each step writes where it is in `import-chain.json` (your cache
folder): under *Copy the new photos of the phone*, the home page shows ✅ what ran, ⏳ the step
running, ⚠ a step that failed, without you asking. A chain stopped (Ctrl+C, the window closed:
said stopped after 24 hours without news) is offered again: **▶ Run again from: …** on the home page,
or in the console `mh import --chain` (from where it stopped) or `mh import --chain --from-step tags`
(`audit`, `copies`, `bursts`, `tags`, `places`). The questions stay in the window of `mh`.
When a page of `mh` already holds the PC, the **bursts** step leaves its series to that page: once it
is reached, the line shows **📸 Its burst series**, the [burst review](review.md) of the new photos
only (*Only the series holding a new photo of the last import*, **See every series** one click
away; an import without a series says so and offers it too); what you set aside there goes through `clean --decisions`, *Apply now* in the bar.

- **Run `mh audit` once first**: the library is what the cache knows. Without an audit, every
  photo of the phone is new (it says so).
- **The phone only gives a name and a size**, not its content. A different photo that happens to
  have the name and size of one of yours stays on the phone, not copied; a photo copied twice
  under another name is found by the next audit as an identical copy, which `clean` handles.
- **Unplugged in the middle?** The file being copied is removed, the import stops and says how
  many were copied. Type `mh import --phone` again: what is already copied is skipped.
- **Never a Windows question**: each file is copied into an empty folder
  (`.mh-phone-<date>`), then moved to its place; a name already taken gets `_1`, said on screen.
  That folder is removed at the end.
- The phone's folders below `DCIM` are kept (`Camera`, `Screenshots`). Other folders of the phone
  (WhatsApp) are not read. With `--to` outside your photo folders, `mh folders add` it for the
  audits to see it.
- Windows only: from WSL, Linux or macOS, Docker and bash cannot reach a phone over USB.

### Free the phone: `mh import --phone --free`

After the import, a page opens in your browser with what the PC may hold, **grouped by the
phone's folders** (`Camera`, `WhatsApp`, a folder you made…, in the order of their names; only
the phone's `DCIM` is listed). A badge on each tile says why the PC holds it, explained at the top
of the left column:

- **📚 Already in your library** and **📥 Copied by `mh import --phone`** (now or before): ticked for you;
- **⚠️ Set aside before, on purpose**: never ticked for you. While its quarantine is there, the
  tile shows the photo itself (its copy in the quarantine, only read) and says *Set aside on
  <date>, still recoverable with `mh undo <run>` until `mh purge`*; once purged, *Purged on
  <date>: it is nowhere else. Deleted from the phone, it is lost for good* (a purge older than
  this version gives no date: *purged since*).

A tile left with 📷 has no picture to show: hold the mouse over it to read why. When the PC's copy
could not be read, the page has already asked for it twice, and the window of `mh` names the file and
the reason (*No preview of …*).

A ticked file carries a red *🗑️ leaves the phone* label. To change what is ticked, the page works
as [the folders of `library`](library.md#walk-through-your-folders):

- **Pick**: a click picks one file; the ☑ box of each thumbnail (or Ctrl+click) adds or removes
  one; Shift+click picks every file from the last one clicked; a rectangle dragged with the mouse
  over the grid picks what it touches, over several rows (with Ctrl, it adds to the picking);
  Ctrl+A every file of the page. **Invert the picking** (or I) picks the others. Then, in the bar,
  **🗑️ Tick: leaves the phone** or **Untick: stays on the phone**. A file set aside before is
  never ticked with others: the bar says *1 file set aside before was left unticked*; tick it
  alone, after reading its warning.
- **A whole folder**: the box beside its name ticks every file of it (not those set aside
  before), or unticks them all; ▣ when only some are ticked. ▾ folds a long folder (kept for the
  next visit in this browser); the list of the folders, on the left, leads to each one.
- **Large view**: a double click or Enter, ← → the previous or next one, **Space ticks or
  unticks the file shown**, F full screen, Esc closes. It shows the PC's copy; *Open the
  original* opens it untouched.
- **📚 Album ▾** in the bar adds the PC's copies of the files picked to an album (a file the
  index does not know yet is left out: run an audit first). Started from the home page, the page
  is served by the home page itself: **▶ Slideshow ▾** shows the files picked *On this PC* or *On
  the TV*, and **✅ Apply** appears when other pages set files aside. Typed in a console, the page
  has its own server: no slideshow there.
- There is no Delete key here: the only deletion is the red button. The keys are listed at the
  bottom left (⌨ **Keyboard**, then *More keys*).

Every tick is saved at once in `phone-decisions.json` (in your reports folder), read back from the
disk and shown. **Nothing leaves the phone before you press *Delete N files from the phone***;
*Leave everything on the phone* ends it with nothing deleted. Opened from the home page (*Make
room on the phone*), the page has **⌂ Back to the home page** at the top right, as every page:
it ends the page in the same way, nothing deleted, and the home page comes back in the same tab.
After *Delete*, the tab says to switch to the PowerShell window and counts the minutes gone by
against the estimate (*2 min gone by, of about 4*), then **the page comes back by itself, in the same
tab, with what is left on the phone**: free one folder, then the next ([round after
round](#round-after-round)). Started from the home page while it stays open (no second server), the
tab opens the page by itself, and goes back to the home page after *Leave* or *Done*; the ⏳ chip of
every page follows the deletion in the window of `mh`, and a click on it reopens the page when it
waits for you. If the page stopped meanwhile (ended in another tab,
the window of `mh` closed), a tick says so plainly — *The page is not running any more* — and the red
button is refused: nothing more is saved there. Then, for each file ticked:

1. it is **copied again** from the phone into an empty folder (`.mh-phone-<date>`);
2. its **content is proven** (SHA-256) equal to a file of your library that is still there, to
   the import's own copy, or to what you set aside before; **otherwise it stays on the phone**,
   with its reason (*Not the same content as `2025\07\IMG_0001.jpg`*). A name and a size are
   never enough;
3. only then is it **moved off the phone** into a PC folder (`.mh-moved-<date>`), the phone's
   folder listed again to see it gone, and that moved copy dropped once equal to the proven one
   (one that differs is kept there, said on screen).

It says the time first (each file is read twice from the phone, about 24 MB/s: *about 6 min for
4.2 GB*), and ends with what it saw gone: *Phone freed: 4,980 files deleted (21.3 GB)*, then the
files kept on the phone and why. Each deletion is written in the journal before and after it
happens (a run of kind `phone` in `mh history`).

- ⚠️ **Deleted over USB, a file is gone for good from the phone**: the phone's gallery has no
  trash for it, and `undo` cannot put a file back on a phone (it says so). Its content is on the
  PC: that is what was proven.
- **Unplugged in the middle?** It stops and says what was deleted; the rest is still on the
  phone. Type `mh import --phone --free` again: it starts over from a fresh listing.

#### Round after round

Once the ticked files have left the phone, `mh` **reads the list of the phone again** (nothing is
deduced from what was deleted) and the page comes back with what is left:

- **What the last round did**, at the top: *19 files deleted from the phone (51 MB), read from the
  journal*, then how many ticked files are still on it. The PowerShell window named each one, with its
  reason.
- **Your ticks are kept**, by the file's place on the phone. A folder you renamed on the phone
  meanwhile starts again from the usual ticks (a file set aside before: never ticked for you).
- **Delete** starts another round; **✔ Done: the rest stays on the phone** ends it, and the
  PowerShell window says the counts of the whole session.
- It also ends by itself when nothing is left to offer, and when the phone no longer answers
  (unplugged, or locked: keep its screen on). A locked phone shows Windows an empty list: `mh` never
  takes it for a photo deleted.

Only the files shown on the page can leave the phone: a photo taken in between waits for the next
`mh import --phone`. Listing the phone takes about 30 s per 1,000 files, at each round.

## Options

| Option | What it does |
|---|---|
| `FOLDER` | The folder to import from (host path), instead of your backup folders: an SD card, a USB disk. Only read for this run, never added to `mh`. |
| `--to PATH` | Folder receiving the copies (host path); default: `From <source>` in your first photo folder. |
| `--pick` | [The files as photos first](#see-them-first-mh-import---pick), copied from the page. |
| `--yes`, `-y` | Copy without asking first. |
| `--backup PATH` | The backup folder to import from, when not in `config.toml` (`mh` passes yours). |
| `--phone` | A phone over USB instead of a folder, Windows only: the `mh` of PowerShell copies its new photos itself ([above](#from-a-phone-mh-import---phone)); with it, `--only <folder of DCIM>` and `--free`. |
| `--since PERIOD` | Only the files of a period: `today`, `week`, `month`, `all` or a day (`2026-10-29`), by the date in their name, else their modified time. Default: every file of a folder; with `--phone`, since the last import. |

## Good to know

- **A NAS with an old SMB**: Docker Desktop reads a NAS through SMB 3 only. If `mh` says the NAS
  offers an older version, in DSM (Synology): *Control Panel → File Services → SMB → Advanced
  Settings → Maximum SMB protocol: SMB3*.
- **The NAS powered off**: `import` says so; the audit goes on without it.
- **The names of the new places, online, only if you say Yes**: after the copies, when the new
  photos were taken somewhere none of your places covers, `import` asks *2 new places found.
  Look up their names online (OpenStreetMap)?* The answer is **No** unless you type `y`; then
  one position per group of photos, rounded to about 100 m, is sent to `[places] nominatim_url`
  (one request per second), and the names found (*Kasteel Den Halder*) are kept in `/cache`:
  the [slideshow](slideshow.md) shows them on the TV, and a place already asked is never asked
  again. `[places] reverse_lookup = "never"` (or an empty `nominatim_url`) never asks;
  `"always"` no longer asks; the [places](places.md) page switches it (*After an import, name the
  new photos' places online*: ask, always, never), saved in `config.toml` and read back. With `--yes`, no one is there to say Yes: nothing is sent. This
  is the only time a position of your photos leaves your PC, and never without your consent.
- **Safe**: refused without a journal, or with your photo folders read-only, like every command
  that changes files.

## Go further

- [Compare a backup or an old disk](../clean/05-choose-the-kept-copy.md#compare-a-backup-or-an-old-disk)
- [Several folders](../start/03-several-folders.md)

## The built-in help

<details>
<summary><code>import --help</code></summary>

<!-- capture: help-import.txt -->
```text
 Usage: media-hygiene import [OPTIONS] [folder]

 Copy into your photos what only a folder holds (your NAS, a USB disk, an SD
 card), never what you set aside or deleted before; each copy proven
 (journaled, undoable).

╭─ Arguments ──────────────────────────────────────────────────────────────────╮
│   folder      FOLDER  Folder to import from (host path): your NAS, a USB     │
│                       disk, an SD card, an old disk; only read. Default:     │
│                       your backup folders.                                   │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --to             FOLDER       Folder receiving the copies (host path);       │
│                               default: 'From <source>' in your first photo   │
│                               folder (From NAS, From E), its folders kept    │
│                               below it.                                      │
│ --yes    -y                   Copy without asking first.                     │
│ --phone                       A phone over USB instead of a folder: Windows  │
│                               only, the mh of PowerShell copies its new      │
│                               photos itself; --free then makes room on it.   │
│ --since          PERIOD       Only the files of a period: today, week,       │
│                               month, all or a day (2026-10-29), by the date  │
│                               in their name, else their modified time.       │
│                               Default: every file of a folder; with --phone, │
│                               since the last import.                         │
│ --pick                        See the files as photos in the browser first:  │
│                               unpick those you do not want, then copy from   │
│                               the page.                                      │
│ --port           PORT [x>=1]  Port of the page. docker run publishes it      │
│                               under the same number on your computer: -p     │
│                               127.0.0.1:9000:9000 for --port 9000. Default:  │
│                               port in config.toml, 8088.                     │
│ --help   -h                   Show this message and exit.                    │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Advanced: folders (override folders.* of config.toml) ──────────────────────╮
│ --backup        FOLDER  A backup or an old disk: compared, never changed.    │
│                         Says what it lacks and what only it holds.           │
│                         Repeatable.                                          │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [All commands](../reference-commands.md) · [Documentation](../README.md)
