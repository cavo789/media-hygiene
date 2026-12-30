# `status`: where am I?

[Documentation](../README.md) › [Commands](../reference-commands.md) › `status` · 🇫🇷 [Français](../../fr/commands/status.md)

## In short

**Back after a few days? Know in a second where you stand, and the one next step to take.**

You no longer remember which run is in the [quarantine](../reference-glossary.md#quarantine), nor whether a review was applied?
`status` reads the tool's own folders, without scanning your photos (about a second), tells you
where you stand, then gives **one** next step, as a full command.

**When**: whenever you come back to your photos, or are unsure of what was done.

**Try it**:

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v media-hygiene-cache:/[cache](../reference-glossary.md#cache) `
  -v "$HOME\media-hygiene\reports:/reports" `
  -v "$HOME\media-hygiene\journal:/journal" `
  -v "$HOME\media-hygiene\quarantine:/quarantine" `
  cavo789/media-hygiene status
```

## At a glance

| | |
|---|---|
| Your photos | 🔒 Never changed, not even read: no scan. |
| Needs | Nothing; it reads what you mount. |
| Recommended | The same tool folders as for `clean`: `/reports`, `/journal`, `/quarantine`, `/cache`. |
| Writes | Nothing. |
| Undo | Nothing to undo. |
| With `mh` | `mh status`: every folder is mounted for you. From the home page, this step shows what it prints in the page itself (nothing in the terminal); typed, it prints as before. |

## Run it

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\reports:/reports" `
  -v "$HOME\media-hygiene\journal:/journal" `
  -v "$HOME\media-hygiene\quarantine:/quarantine" `
  cavo789/media-hygiene status
```

## What it says

Under the title *Where you are*:

- **the last audit or clean**: when, and what it found;
- **the quarantine**: how many files, how much space, since when;
- **the runs `undo` can still restore**, with the full `undo` command: those of the last 7
  days, and the newest run always ([`history`](history.md) lists the older ones);
- **the burst series still to see** and the decisions of `review` not applied yet;
- **the last `classify` proposal**, and whether `sort` applied it;
- **how far the sorting is, read from the tree itself**
  ([the convention](../sort/04-classify.md#the-convention-year-month-event)): *Sorted: 62 % ·
  nothing special: 9 % · left: 16,400 files in 214 folders.* A file in `year/year-month/<name>`
  is sorted, one directly in `year/year-month` was looked at (nothing special), anything else is
  left — whoever put it there, a move in Explorer included (after the next audit). Your
  protected folders and backups are counted apart. Then **the ten largest folders left**, with
  `mh library --folder "<folder>"` to open one in the search page, pick, and *📂 Move to an event…*;

then, under *Are my photos safe?*, one line per safety net, 🟢 fine, 🟠 to look at, 🔴 missing,
⚪ not known from here ([the card](../reference-safety.md#are-my-photos-safe)): the last
[`push`](push.md) and the files missing from its copy, whether that copy is off this PC, the last
[`backup`](backup.md) and whether it is off this PC too, the way back of [`undo`](undo.md), the
quarantine, the damaged files and how far the re-read went, the last restore
[tried](pull.md#try-a-restore);

then **one** next step, as a full command ready to paste. A quarantine older than 30 days is the
first thing it suggests to [`purge`](purge.md).

## Good to know

- `status` has no option.
- A folder not mounted is said, never an error: mount the one it names to learn more.
- The 30 days are `purge_hint_days`, in the `[clean]` section of `config.toml`.

## Go further

- [9. Undo, history, purge: Where am I?](../clean/09-undo-history-purge.md#where-am-i-status)
- [`history`](history.md): every run, in detail.

## The built-in help

<details>
<summary><code>status --help</code></summary>

<!-- capture: help-status.txt -->
```text
 Usage: media-hygiene status [OPTIONS]

 🔒 Read-only: never changes your photos. Where am I? The last audit, the
 quarantine, what is left: no scan.

╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --help  -h        Show this message and exit.                                │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [All commands](../reference-commands.md) · [Documentation](../README.md)
