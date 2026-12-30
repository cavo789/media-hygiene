# How your photos stay safe

[Documentation](README.md) › Reference · 🇫🇷 [Français](../fr/reference-safety.md)

Before touching family photos, everyone asks the same question: *can I lose one?* This page
answers it plainly: which commands never touch your photos, which ones act and how they stay
reversible, and the only command that erases anything.

## Our promise: these commands never change your photos

We guarantee it: when you run one of these commands, your photos and videos are **never
modified, moved nor deleted**.

| Command | What it writes, and where |
|---|---|
| `audit`, `crosscheck` | The HTML report (`/reports`) and the cache (`/cache`). |
| `classify` | The proposal and its workbook (`/reports`), the cache. |
| `review`, `library` (🗂 Events) | Your choices, in a small `.json` file next to the report (`/reports`). |
| `places` | The places you name, in `config.toml` (`/config`). |
| `inventory` | The workbook (`/reports`), read from the cache alone. |
| `tags`, `people` | The words and the faces, in the cache (`/cache`): never in your photos. |
| `library` | The small previews of its page, in the cache (`/cache`). |
| `history`, `reports`, `config`, `status`, `launcher` | Nothing in your folders (`reports --prune` deletes old reports only). |

All of them work with your photo folders mounted **read-only**: add `:ro` to their `-v`
(`-v "C:\Photos:/data/c/Photos:ro"`). Then it is not only our promise: the operating system
itself refuses any change. Their `--help` starts with *Read-only*, and those reading your photos say so
with 🔒 when they start.

## Nothing is erased unless you run `purge`

The commands that act on your files never erase anything, and every one of them can be undone:

- **`sort`** moves the files where the workbook says. On one disk, a move is a simple rename:
  nothing is copied, no space is used.
- **`album`** only adds second names (hard links); no photo is copied, moved nor deleted.
- **`xmp`** only writes small `.xmp` sidecars next to the photos, never a photo; a sidecar of
  another application is copied into the quarantine before it is completed.
- **`clean`** moves the extra copies to the quarantine, each one compared byte for byte with
  the copy kept just before. Their space is freed by `purge`, once you have checked.
- **`clean --decisions`** may also replace a copy by a second name of the kept file (a hard
  link), for a [pair keeping both names](clean/12-decide-pair-by-pair.md#keep-both-names-a-link):
  same byte comparison first, and the name is never missing.
- **`undo`** puts the files of a run back where they were.

**`purge` is the only command that erases**: it empties the quarantine, for good, after
telling you how many files and how much space, and asking you. Until then, `undo` brings
everything back.

**On a phone, `mh import --phone --free` deletes**, and only what you ticked on its page: each file is
first copied again from the phone and proven (SHA-256) equal to what the PC holds; a file that
differs stays on the phone. A deletion over USB is final on the phone (no trash), and `undo`
cannot put a file back on a phone: [free the phone](commands/import.md#free-the-phone-mh-import---phone---free).

Need the space at once? `clean --delete` deletes the extra copies instead of moving them, after
the same byte comparison. The copy kept stays, so nothing is lost: `undo` rebuilds each deleted
copy from it. Empty files (0 bytes) are deleted too: they hold nothing.

## The safety nets, always on, at no cost in space

- **Read-only commands**, and `:ro`, enforced by the operating system.
- **Never over another file.** A move, a copy or an undo never replaces a file: if a file
  appeared at the destination meanwhile, the action is refused, and both files stay as they are.
- **Checked twice.** A copy is compared with the copy kept right before it is set aside; a move
  across disks is copied, proven identical (SHA-256), and only then removed from where it was.
- **The journal.** Every action is written down *before* and *after* it happens: an
  interruption never loses track, and `undo` reverses any run.
- **The quarantine.** What `clean` sets aside waits there, whole, until you `purge` it.
  [`push`](commands/push.md) does not copy it: a file set aside that is not an exact copy (a near
  duplicate, a burst shot, junk) exists nowhere else, and `purge`, `push`, the *Disk space* page
  and the home page's card say how many. A file pushed before it was set aside is counted
  apart, *only on the NAS*, until the next push moves that copy into `.removed` (emptied after
  `[push] keep_removed_days`: never counted as a copy).
- **Your settings keep their previous versions.** Each save of `config.toml`, of a person's or
  an event file, or of `albums.json` first copies the file it replaces into `.history/`
  (`C:\Users\<you>\media-hygiene\config\.history\`, and beside `albums.json`): the last 20
  of each, 30 days at most. To bring one back: ⚙ Settings, *Versions*: each file, its versions
  with the keys each one changed, *Restore this one*; the file is read back from the disk and
  shown, and the toast's *Undo* (or Ctrl+Z) puts back what it held (a restore is itself kept
  as a version).
- **The tool's folders stay out of your photos.** A quarantine, journal, cache or reports
  folder placed inside a photo folder (or around one) is refused, with how to mount it instead.

## A file damaged by the disk

A disk can damage a file without changing its size or date (a failing sector, a bad USB cable):
the audit, which trusts what did not change, keeps saying *fine*. The `reread` step of
[`upkeep`](commands/upkeep.md) (`mh audit --reread`) reads again in full the files read longest
ago, `reread_gb` per run (20 GB by default, in `[routine]` of `config.toml`): set it to about your
library's size divided by the runs in a year, so that each file is read about once a year. A
file whose content changed while its size and date did not is never taken for an edit: it is
listed as *changed* with the day it was found, the last day it read fine, and where a good copy
is — a duplicate, a backup folder, the quarantine (each read in full first). A program that
rewrites a photo and puts its date back looks the same: look before restoring.
The home page's card *Are my photos safe?* opens their page: each damaged file beside its good
copy, pick the ones to restore (the same gestures as [`library`](commands/library.md)), *Restore
these files*; each is read back from the disk, and the toast's *Undo* (or Z) puts the damaged
ones back. A copy gone or changed meanwhile refuses its file, said, nothing moved. The fast
path, every file at once: `mh clean --repair` lists them again, asks, copies the good copy beside the file, reads it back,
moves the damaged file to the quarantine and gives the copy its name and date; `mh undo` puts
the damaged one back. [`push`](commands/push.md) never replaces a backup copy by a file found
damaged. A file read for the first time is compared with what the audit kept of it (the whole
content for a file with a copy, else its first and last 64 KB): a change elsewhere is found from
its second reading on.

## Are my photos safe?

The home page and [`status`](commands/status.md) answer it in one card, read from the disk each
time, one line per safety net: 🟢 fine, 🟠 to look at, 🔴 missing, ⚪ not known from here. A
line with a fix has its button on the page (the phone shows the card without buttons).

| Line | Green when |
|---|---|
| A second copy of the photos | the last [`push`](commands/push.md) finished less than 30 days ago. The files of your photo folders missing from the list it kept of that copy are counted: added, edited or moved since |
| The copy is off this PC | its target is a NAS or another drive than `C:` (unknown until a push copied a file) |
| The tool's memory | the last [`backup`](commands/backup.md) is less than 30 days old, and its copy on the NAS (or the folder of `--to`) was [read back](commands/backup.md#a-copy-off-the-pc) after it was written; amber while the last archive is on this PC only |
| The way back | every run in the quarantine still has its journal, and every quarantine is mounted |
| Waiting in the quarantine | it is empty, or younger than `[clean] purge_hint_days`; the files that exist nowhere else are counted |
| Damaged files / Files read again in full | the re-read of [`upkeep`](commands/upkeep.md) found nothing ([above](#a-file-damaged-by-the-disk)) |
| A restore tried | the last [`mh pull --try`](commands/pull.md#try-a-restore) brought every photo back from the folder of the last push, less than 180 days ago; red when one did not come back |

## What if a photo is malicious?

An audit opens every photo and every video, and some came from a mail, a chat or a download. A
file can be built to exploit a bug of the program that decodes it. `mh` limits what such a file
could do:

- **Nothing leaves**: `audit`, `clean`, `sort`, `purge`, `inventory` and the other commands
  that need no service run with **no network** (`--network none`).
- **Your photos cannot be changed** by a command that only reads: they are mounted read-only.
- **No privilege to use**: the container runs as an ordinary user, without any Linux capability
  nor a way to gain one, and with a cap on its processes.

What keeps the network: a command that serves a page (the browser could not reach it otherwise),
the home page and the audit started from it included, and those that call a service: `tags`,
`classify` (not with `--no-describe`), `spots`, `people`, `audit --people`, `import`. For the files
you trust the least, type `mh audit` in the console rather than starting it from the page.

With `docker run` typed by hand, the commands of these pages hold the same two options; add
`--network none` yourself for an audit. As root in WSL or Linux (`id -u` says 0), add
`--cap-add DAC_OVERRIDE --cap-add FOWNER` too, or the tool cannot write in its cache: `mh.sh` does it
by itself.

## Who can open the page?

- **The PC, and at home the devices you paired** with the code shown on the PC. They only read.
- **Another network** (the in-laws', a hotel): nobody, until you answer *yes* on the PC, for that
  session. `mh` knows your home by its router; that stays in a file on your PC.
- **The internet: never.** `mh` takes no public address and opens no port on your router. Do not
  forward one to it: the pages are made for a home network. Away from home, use your own VPN, asked
  at each launch: [`mh --lan --vpn`](commands/home.md#seeing-your-photos-away-from-home).

## Good habits

- **Start small.** Audit one subfolder, look at the report, then widen.
- **Read the report before `clean`**: the folder pairs first, then a few groups.
- **Pause cloud synchronisation** (OneDrive, Google Drive, Dropbox, iCloud) while cleaning or
  sorting: otherwise every change is copied to the cloud and to your other devices.
- **The journal is saved by `mh backup`**: `undo` needs it, and the archive keeps a copy off the
  volume (on the NAS too when `mh push` has a target). Each run's journal is also copied beside
  its quarantine folder (`quarantine\<run>.jsonl`, on each drive's quarantine too): `/journal`
  wiped, `undo` takes that copy back first (never over a journal), and `purge` erases it with
  the run. Lost anyway, `mh undo <run>
  --from-quarantine` brings the files of the quarantine back from its layout (the copies a
  `clean --delete` erased cannot come back without it). Run `purge` only once you have checked: it lists first the files set aside that exist nowhere
  else, then asks once.

If you can, a **backup on an external disk** is the extra net against what no software can
prevent: a failing disk, a mistake made outside the tool. It is welcome, not required.

## What counts as a duplicate

Only **byte-for-byte identical** files. The tool first compares sizes, then a SHA-256
fingerprint of the first and last 64 KB, then a SHA-256 fingerprint of the whole content. In
practice, two different files never share a SHA-256: the odds are far lower than those of a disk
error.

- **The name and the date do not matter.** `IMG_1234.jpg` and `Marie et Paul.jpg` with the same
  bytes are duplicates. Two `IMG_0001.jpg` with different content are not.
- **Looking the same is not enough.** A resized, recompressed, rotated or re-tagged copy is a
  different file. The audit lists it as a [near duplicate](clean/11-near-duplicates.md), but `clean`
  leaves it alone unless you ask with `--tier near` (the sure groups and those you decided) or
  `--tier near-all`, and then only moves it to the quarantine.
- **Only photos, RAW files and videos** are analysed, recognised by their extension. Other files
  of your photo folders are only [counted and listed](clean/06-file-types.md#files-that-are-not-photos-or-videos)
  by the audit: never moved.

## Every guarantee, step by step

| Step | Guarantee |
|---|---|
| `audit` and the other [read-only commands](#our-promise-these-commands-never-change-your-photos) | Mount your folders with `:ro` and the system itself forbids any write. |
| Which copy is kept | Deterministic: the [keep rules](clean/05-choose-the-kept-copy.md#how-the-tool-chooses) always give the same choice, and the report says which rule decided. Your [decisions in the report](clean/12-decide-pair-by-pair.md) come on top. |
| One file, two paths | A folder mounted twice is refused; a file reachable through two paths (hard link) is analysed once, never a duplicate of itself. |
| Before each copy is set aside | The kept copy must still exist, be another file (not the same file seen through two paths), and still be byte-for-byte identical; otherwise the copy is skipped. |
| Each action | Written to the journal *before* (`pending`) and *after* (`done`) it happens: an interruption never loses track. |
| Duplicates | Moved to the quarantine; `undo` puts them back, `purge` frees their space. With `clean --delete`, deleted at once; `undo` rebuilds them from the kept copy, date included, even across disks. |
| Unreadable files | Moved to the quarantine, never deleted outright; `purge` deletes them for good when you are sure. |
| Files the disk or the cloud could not read | A read that fails (a disk unplugged during the audit, a network drive, an online-only OneDrive file while offline) never makes a file "unreadable": it is listed as *could not be read this time*, never moved, and the next audit reads it again. |
| Moves | Never over another file: an atomic rename that refuses an existing name, or, across disks, a copy into a new file, proven identical, before the original goes. |
| Near duplicates | Photos and [re-encoded videos](clean/11-near-duplicates.md#videos-too-re-encoded-copies). Never touched by default. With `--tier near`, moved to the quarantine (never deleted) once checked: the kept photo or video still exists, the copy is the very file the audit saw. `undo` puts them back. |
| Burst series | Never touched by default. The shots you [set aside with `review`](clean/10-review-bursts.md) are moved to the quarantine (never deleted) by `clean --decisions`, once checked: a shot you kept is still there, the shot set aside is the very file the review showed. `undo` puts them back. |
| Other file types | Only when asked for with `--ext`: their copies are moved to the quarantine (never deleted), and software folders (`.git`, `node_modules`, `AppData`, …) are skipped. |
| Sidecars | Never touched next to their photo. An orphan is moved to the quarantine (never deleted) once checked: unchanged since the audit, and no file of the same name next to it. `undo` puts it back. |
| Pairs keeping both names | Only on [your decision](clean/12-decide-pair-by-pair.md#keep-both-names-a-link), between two folders of one drive, never to a protected folder. Each copy is compared byte for byte with the kept file, then a hard link to it, made under a temporary name next to the copy, replaces it in one rename: the name always holds the copy or the link. Journaled; across disks, refused. A link is one photo under two names: an edit saved in place shows under both. `undo` makes the name an independent file again (a copy proven identical, its date back), and leaves alone a name that is no link any more. |
| Albums | [`album`](sort/12-albums.md) only adds hard links (second names) in its own folder, journaled, never over a file; every scan skips that folder. `undo` removes an album's name only when the original it names is still there and is the very same file; otherwise the name stays, and `undo` says why. |
| XMP sidecars | [`xmp`](reference-tags.md#carry-the-words-with-the-photos-xmp) never writes into a photo nor into a protected folder. Each sidecar is journaled, written to a temporary file then renamed (never over a file that appeared), read back and parsed; one of another application is completed (its edits kept), its previous bytes kept in the quarantine. `undo` removes or restores a sidecar only while it holds what the run wrote. |
| `sort` junk files | Only the names of `[sort] junk_files` (`Thumbs.db`, …) go to the quarantine with an emptied folder; a photo, video or sidecar name there is refused. |
| Freeing a phone | [`mh import --phone --free`](commands/import.md#free-the-phone-mh-import---phone---free): only the files ticked on its page, a set-aside one never ticked for you. Each one copied again from the phone, its SHA-256 proven equal to a library file still there, the import's copy or a content set aside before (else kept on the phone); journaled before it is moved off the phone (no dialog), the phone listed again, the moved copy dropped once equal. `undo` cannot put a file back on a phone. |
| The pages | A file, folder, album, person, tag or place name, or an EXIF field, is always shown as text: a name such as `<img onerror=…>` received with a photo runs nothing. Each page runs only the scripts it was sent with (a code drawn for each page, checked by the browser), so even a name shown by mistake could not act for you. |
| Protected folders | Never modified, whatever happens. |
| Every group | Always keeps at least one copy. |

## Check it yourself

The [HTML report](clean/04-html-report.md) is built for that:

- The **folder pairs** come first. A badge marks a folder that is *entirely a copy* of another
  one, and each pair has a page listing every copy.
- A **random sample** of photo groups comes with previews.
- **Check it yourself**, on every group, gives a PowerShell `Get-FileHash` command. Paste it:
  every copy shows the same SHA-256, computed by Windows, not by media-hygiene.
- **`plan.csv`** lists every file of the plan with its SHA-256, ready for Excel.
- **[A second opinion](clean/13-second-opinion.md)**: Czkawka, an independent tool, compares its
  results with media-hygiene's, group by group.

## Recommendations

- **Check which copy stays.** The kept file keeps its name and folder; the name of a copy set
  aside is lost once purged. Not the one you want?
  [Choose it](clean/05-choose-the-kept-copy.md), then audit again.
- Read the [troubleshooting page](reference-troubleshooting.md) too: a real backup must be
  excluded, and each folder must be mounted only once.
