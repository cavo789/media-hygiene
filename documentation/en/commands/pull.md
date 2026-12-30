# `pull`: your photos back from the NAS, after a crash

[Documentation](../README.md) › [Commands](../reference-commands.md) › `pull` · 🇫🇷 [Français](../../fr/commands/pull.md)

> **Windows only.** Type it in **Windows PowerShell**: `mh pull`. Windows copies back what it
> copied with [`mh push`](push.md); the `mh` of WSL or Linux refuses it and says this same command.

## In short

**A disk lost, a folder erased: `mh pull` puts back in your photo folders what they lack from the
folder [`push`](push.md) filled, each file checked, nothing on the PC replaced.**

**When**: after a crash, or a folder deleted by mistake. A single photo is quicker with
[`import`](import.md) or a copy by hand.

**Try it**:

```powershell
mh pull
```

It says what it would copy and asks before the first file.

## At a glance

| | |
|---|---|
| Your photos | ✋ Files added where they were; none replaced, moved nor deleted. |
| The backup folder | 🔒 Only read (mounted `:ro`): never written, never deleted. |
| Needs | Windows PowerShell; the folder `mh push` filled; `/journal`; `/cache`. |
| Undo | `mh pull --undo <run>` (the same as `mh undo <run>`): removes the copies you have not edited since. |
| With `mh` | `mh pull`; `--from <the folder of mh push>`; `--folder <a photo folder>`; `--undo <run>`; `--try`. |

## After a crash

A new disk, Windows installed again: in this order, in **Windows PowerShell**.

1. Install Docker Desktop, then [write `mh`](../start/01-first-audit.md#write-mh-once) with the
   folder where your photos were (create it, empty).
2. The index and the settings, so that the audits need not start again:

    ```powershell
    mh restore --config --from \\NAS\backup_photos\.mh-backups
    ```

3. The photos:

    ```powershell
    mh pull --from \\NAS\backup_photos
    ```

    `--from` is needed this time: the PC no longer knows the folder of `mh push`.
4. `mh audit`: a file whose size and date match the restored index is not read again.

**The drive has another letter**, or there is no `D:` any more: `mh pull` names the letter and
prints the command to type, with a drive that exists:

```powershell
mh pull --from \\NAS\backup_photos --folder "D/Photos=E:\Photos"
```

The folder `D\Photos` of the backup goes back to `E:\Photos`. A folder `mh` does not know yet is
said at the end, with its `mh folders add` line.

## Try a restore

A backup never tried is a hope. This checks yours, with nothing at risk:

```powershell
mh pull --try
```

It draws 20 photos at random in the backup, copies them with `robocopy` into a new folder of
Windows' temporary files, compares each one byte for byte (SHA-256) with the backup's file, and
with the photo of the PC when it has not been edited since, then removes that folder. Your photos and the backup are
mounted read-only: nothing is put back, nothing is written there.

The result is the line *A restore tried* of [*Are my photos safe?*](../reference-safety.md#are-my-photos-safe),
which also gives the command: green when every photo came back, red when one did not (named in the
window). Only a try counts there, not a real `mh pull`. After 180 days, the line turns amber.

## What a run does

1. **Compares** the backup with the PC (sizes and dates, then the index), and says how many files:
    - **to copy back**: missing at their place, and nowhere else in your photo folders;
    - **already at their place**: same size and date;
    - **moved on the PC since** (by [`sort`](sort.md), or by you): recognised by their content, not
      copied a second time. The identical copy of a photo still there counts as such too;
    - **another version on the PC**: edited since the last `push`; named, left alone;
    - **set aside on purpose** (`.removed` of the backup): counted, never back. Copy one by hand if
      you miss it.
2. **Asks once**, and writes each copy in the journal before it is made.
3. **Copies** with `robocopy` into a waiting folder, `.mh-pull`, beside the photos. Interrupted
   (Ctrl+C, a power cut), no cut file lies among your photos: type `mh pull` again, it goes on.
4. **Checks** the SHA-256 of each copy against the one the index knew, else against the file of the
   backup, read again.
5. **Renames** each copy proven to its place; Windows refuses the rename when a file came there
   meanwhile. A copy that differs is erased and named.

The dates are those of the originals. What could not be copied is named; the same command goes on
from there.

## Options

| Option | What it does |
|---|---|
| `--from FOLDER` | The folder `mh push` filled (`\\NAS\backup_photos`, or a drive's folder); by default the one `mh push` kept. |
| `--folder FOLDER` | Only this photo folder: `C:\Photos`, or `"D/Photos=E:\Photos"` to put it back elsewhere. Repeatable. |
| `--undo RUN` | Remove the copies of that run (`mh` only). |
| `--try` | Copy 20 photos to a temporary folder, compare them, remove them (`mh` only): [try a restore](#try-a-restore). |

Run by hand (`docker run … media-hygiene pull --from …`), the command only shows the plan.

## Good to know

- A backup on a FAT or exFAT disk rounds the times: the next audit may read those photos again.
- The undo leaves the folders it empties.
- Files robocopy copies at once: `[push] threads` (`8`).

## Go further

- [`push`](push.md): copy your photos to the NAS
- [`restore`](restore.md#after-a-lost-disk): the index and the settings
- [`import`](import.md): copy only what your photos lack from any folder

## The built-in help

<details>
<summary><code>pull --help</code></summary>

<!-- capture: help-pull.txt -->
```text
 Usage: media-hygiene pull [OPTIONS]

 Windows only, as mh pull: after a crash, put back in your photo folders the
 files mh push copied to the NAS, each one checked; never over a file
 (journaled, undoable). Run here, it shows the plan.

╭─ Options ────────────────────────────────────────────────────────────────────╮
│ *  --from            FOLDER  The folder mh push filled, as Windows writes it │
│                              (\\NAS\backup_photos).                          │
│                              [required]                                      │
│    --folder          FOLDER  Only this photo folder (C:\Photos).             │
│                              D/Photos=E:\Photos puts the folder that was on  │
│                              D: back on E:. Repeatable.                      │
│    --help    -h              Show this message and exit.                     │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [All commands](../reference-commands.md) · [Documentation](../README.md)
