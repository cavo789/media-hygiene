# `home`: the home page, in your browser

[Documentation](../README.md) › [Commands](../reference-commands.md) › `home` · 🇫🇷 [Français](../../fr/commands/home.md)

## What are you looking for?

- 📱 [Open this page on a phone](#from-a-phone-on-the-home-wi-fi-mh---lan)
- 🖼 [My albums on the phone](#your-albums-on-the-phone)
- 🧳 [My photos away from home](#seeing-your-photos-away-from-home)
- 📺 [The TV's address](slideshow.md#the-tvs-address)
- 💻 [I'm on the PC: run a step](#run-a-step)

> `mh` alone opens this page; `mh home` is still there for a script, but `mh --help` no longer lists it.

## In short

**One page in your browser: where your photos stand, the next step as a big button, every
action of the tool a click or <kbd>Ctrl</kbd>+<kbd>K</kbd> away.**

`home` shows in your browser what [`status`](status.md) and [`menu`](menu.md) show in the
terminal, laid out as the cycle of your photos: **Import** (a phone, your NAS or an old disk),
**Clean**, **Sort**, **Find**, **Back up** (planned); then, apart from the cycle, **Share**
(your photos on the TV: [`slideshow`](slideshow.md), a folder or an
[album](library.md#put-photos-in-an-album)) and three tools: **History and undo**,
**Reports**, **Settings**. Each space has its page: its guide, numbered, then "Go further". Every
action shows its `mh` command, copyable, and links to its chapter of this documentation. The
page can also run the audit itself, its progress shown in the page.

**When**: whenever you prefer clicking to typing, or no longer know what comes next.

**Try it**:

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -p 127.0.0.1:8088:8088 `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v media-hygiene-cache:/[cache](../reference-glossary.md#cache) `
  -v "$HOME\media-hygiene\reports:/reports" `
  -v "$HOME\media-hygiene\journal:/journal" `
  -v "$HOME\media-hygiene\quarantine:/quarantine" `
  -v "$HOME\media-hygiene\config:/config" `
  cavo789/media-hygiene home
```

![The home page: the sidebar with the five stages of the cycle and the tools, the cycle, the next step in one compact card, the tiles of where you are, what the last audit found and the recent reports](../images/home.webp)

## At a glance

| | |
|---|---|
| Your photos | 🔒 Nothing moves without your GO on a page (search), journaled: `undo` puts it back. `mh home` mounts them writable, with `/journal`; the audit run from the page only reads them. |
| Needs | The tool's folders (`/reports`, `/journal`, `/quarantine`, `/cache`), as `status` does; your folders for the audit; `-p 127.0.0.1:8088:8088` for the page. |
| Writes | Nothing by itself; the audit run from the page writes its cache and its report, as `audit` does; the [albums' page](#your-albums-on-the-phone) changes `albums.json` alone. |
| Undo | Nothing to undo; each step keeps its own undo. |
| While it works | On every page, a button that saves turns grey with a spinner until the answer (a second click does nothing more); a grid being loaded shows grey tiles first, so it never jumps. After 10 s, a line says it is still working. Results and errors show at the bottom of the page: a result fades away, an error stays until you close it. |
| With `mh` | `mh home`. |

## What the page shows

- **The language**: a *Language* list in the sidebar of the home page and in the top bar of every other page (PC only) writes `[general] locale` of `config.toml` and says what the file holds, read back from the disk; it applies at once: the page reloads in that language, and so do every other open page and the console's messages at their next load.
- **The sidebar**: the five stages of the cycle, **Share** (a goal, not a stage: no number) and the tools, each with its count (*9* extra
  copies to set aside, *214* files only the NAS keeps), *Your folders* (each found or not), the
  version (*0.5.0 available* when a newer one is published, [`mh update`](launcher.md#a-new-version-mh-update)),
  and the theme switch.
- **A banner when `mh` is older than its image** (a new image pulled or built, `mh` not
  written again): the line the console says, and an **Update** button that runs
  [`mh update`](launcher.md#a-new-version-mh-update); gone once `mh` is written again.
- **The top bar**: *What do you want to do?* (the palette), **Undo the last run** while a run is
  undoable, and **Documentation**: the chapter of the page you are on, and its English twin.
- **The cycle of your photos**: the five stages, the next one highlighted (*You are here*), each
  with one line (*9 copies to set aside*, *A proposal to apply*) and how many steps of its
  guide are done.
- **Your favourites**: a row of large cards, the actions you starred. Every action of a space,
  and every line of the palette, has a ☆ that adds or removes it; drag a card by its ⋮⋮ (mouse
  or finger), or <kbd>Alt</kbd>+<kbd>←</kbd> / <kbd>→</kbd> on it, to move it. The list is
  written into `config.toml` (`[home] favorites = ["search", "import"]`, your comments kept)
  and drawn as read back from the file; a name a newer version no longer knows is skipped.
  Nothing starred: three are suggested (the library, an import, an audit). Not on a phone.
- **The next step**, one compact card under the cycle: why, what it risks in words (*Undoable*), the button that runs it and its
  command: *the last audit found extra copies: 'clean' sets them aside*, **mh clean**. Its
  button has the focus when the page opens: <kbd>Enter</kbd> runs it, as in `mh menu`. When
  everything is applied, the page says so.
- **Where you are**: one tile per fact (the last audit, the extra copies, the intruder files,
  the quarantine, the files only on the NAS, the sort, the words, the faces), each leading to
  its space; a tile whose figure one page shows opens that page: *Intruder files* the page that
  sets them aside, *Faces* the `people` page, *Words* the Library (once there is something). **Edit**
  hides a tile (✕) or moves it (← →); **Reset** brings the default back. The choice is saved at
  once in `config.toml` (`[home] tiles`), read back and shown; a hidden tile stays hidden, even
  when it asks for something. A phone shows the PC's arrangement and cannot change it.
- **What the last audit found**: each finding with its button (*9 identical copies*: **Set the
  extra copies aside**; *3 unreadable files*: the report).
  Before any audit: three things to know (nothing moves without you, everything that moves can
  be undone, one thing only is for good).
- **Random photos**: about ten photos drawn from your index at each visit, to look at; a click
  opens the Library on that photo's folder. No index, no block.
- **Recent reports**.
- **Audit in this page** 🔒, at the top of the *Clean* stage (its first step, the audit, has
  **In this page** too): **Audit now** reads your folders as
  `mh audit` does, with the same settings. Each step shows with its counts as it goes; at the
  end, the audit's figures, the time each step took, *What you can do*, and a link to the new
  report. One audit at a time; **Stop the audit** stops it between two files: the cache keeps
  what it has read, and the next audit starts from there.
- **One page per space**: its guide, numbered, then "Go further" as cards. Each action says what
  it risks (🔒 *Photos untouched*, ↩️ *Undoable*, ⚠️ *For good*), *Optional*, *Windows*, *Local
  AI* (🤖), *Planned*; **Done** when the tool's folders prove it; when it cannot run yet, why
  instead of its text (*Nothing to undo yet.*). *History and undo* shows the run still undoable
  (of the last 7 days, or the newest one) and the quarantine run by run; *Settings* your folders, the update, Windows, the local AI,
  privacy, the advanced actions and *About*.
- **Your folders, a disk not plugged in included**: *Settings*, *See your folders* shows what
  `mh folders` prints ([what `mh` saw, and when](launcher.md#change-your-folders-mh-folders)).
  *Your folders* of the sidebar lists only those this page can read.
- **What the page already shows stays in the console**: the page does not offer `mh home`, `mh status`, `mh menu` (this page itself), nor
  `mh open` and `mh reports` (the page's *Every report* link opens the same index, always
  current). `mh menu` and `mh --help` keep them.

Opened by a right-click on a folder (or `mh --photos "E:\Folder"`), the page names that folder
first: *This page also analyses: E:\Folder*; the audit of the page and every step run from it
analyse it too.

The audit panel says what the audit analyses and ignores: *Analysed: photos, RAW, videos ·
ignored folders: …* (`[scan] extensions` and `excluded_names` of `config.toml`). *Change*
offers the kinds as checkboxes and the folder names as a list, one per line (`*` allowed); *Save*
writes `config.toml` (your comments kept) and shows what the file holds once read back. The last
audit was made with the former settings: the page says so and offers *Run the audit again*.

## Disk space

The *Disk space* tile opens a page with the room the previews and the quarantine take. Each limit
sits next to its effect, saved into `config.toml` and read back before being shown: *Keep at most
(GB)* (`[cache] previews_max_gb`) and *Suggest purging after (days)* (`[clean] purge_hint_days`).
*Empty the previews* states the size it frees; they are made again when shown. Each run of the
quarantine says how many of its files exist **nowhere else** (near duplicates, burst shots, junk
or unreadable files: not exact copies, whose kept twin stays in your photos; counted from the
index, `?` without one), and the total is said under the title: the backup does not hold them.
Its *Only on the NAS* column counts the files whose only other copy is the one the last
[`push`](push.md) found on the NAS: the next push moves that copy into `.removed`, which does not
count as a copy.
Each run has its *See the photos* link, its files as tiles ([`undo --pick`](undo.md#put-back-a-few-photos)),
and its *Purge* link: the same tiles first, then a button stating how many files it erases and the
room it frees. It asks once there, `mh` runs [`purge`](purge.md) in its window, and the page comes
back to say what the disk now says: the run gone, the room freed. With another `mh`, type the command.

## Every setting

*⚙ Settings*, in the menu on the left of every page, lists the settings the pages change: the
language, the slideshow pace, the events grouping, the local AI, the disk space limits, what the
audit analyses, the phones, the steps after an import, the folder roles, the sorting, the
strictness of the reviews, the places, the event rules and the tags. Each row shows the value
`config.toml` holds now (read from the disk at each opening, *default* when the file does not hold
it), one line of what it does, and a link that opens the setting **on its own page**: nothing is
changed on this list. The search field narrows the rows as you type (the text stays in the
address: a reload keeps it). At the bottom, *In config.toml only* lists and counts the settings no
page changes yet: edit `config.toml`, then start `mh` again. PC only: a phone does not open it.

## Fast paths and what shows the files first

These verbs act on files they do not show; they stay, for large collections. Each says so in one line
before its question, and the home page offers the page first (*See them first*, or *Go on without
seeing them*):

| Fast path | What shows the files first |
|---|---|
| `clean`, `clean --delete` | The audit's report; `review --near` for `--tier near`, `near-all` |
| `sort` | The classify report; 🗂 Events of `library`, one event at a time |
| `undo` | `undo --pick` |
| `purge` | `undo --pick` |
| `import`, `import <folder>` | `import --pick` |
| `upkeep` | The report, then the line each step says first |

## 10 minutes of tidying

The *10 minutes of tidying* tile opens the bursts then the near duplicates, biggest gain first. The
bar counts the time beside the share of the gain seen, and *Next page* moves on. At 10 minutes it
asks: go on, or stop on the summary, with *Apply now* still in the bar. Nothing moves before you
apply.

## Run a step

The goal is one interface: everything from this page, PowerShell only to start `mh`. The pages,
the steps that answer in a dialog and most of the steps that change files are there already; the
others (`tags`, `classify`, `xmp`, `album`, `import --phone`…) still ask you to switch to the
PowerShell window, as said below. The console stays a full interface, for scripts and for those who
prefer it: it will not be removed.

The page never changes your photos itself. What a step's button does depends on the `mh` that
opened the page:

- **`mh` alone** (and so the Desktop shortcut and the right-click of a folder) runs the steps of
  the page: **Start** (or the big button) hands the step to `mh`, in the window where `mh` runs
  (PowerShell on Windows), with the folders that step needs. With reports in a folder of your
  disk (the default), the page **stays open** while a step runs in that window: *mh clean runs
  in the PowerShell window of mh (in the taskbar): answer it if it asks something. This page
  stays open and shows the result at the end*; then *mh clean: done.* and the page shows its
  new state, without reloading. *search* opens at once in this very tab, served
  by the home page itself; a step that opens another page of its own (review, people…) closes
  this one meanwhile: *Back to the home page* brings it back. A second step asked while
  one runs waits: *A step is running in the window of mh: wait for its end.* Otherwise (reports
  in a named volume, an older `mh`) the page closes and comes back by itself after the step.
  In both cases the page says at once, in bold, *Switch to the
  PowerShell window of mh (in the taskbar) now (Alt+Tab, or its button in the taskbar): it may
  ask you something*. `mh` also rings the terminal's bell and plays Windows' sound, often
  unheard (speakers off). What you can see: Windows Terminal makes its taskbar button flash on
  that bell once its settings say so (its default is the sound only): *Settings* → *Open JSON
  file*, then `"bellStyle": "taskbar"` in `profiles` → `defaults` (`["audible", "taskbar"]` to
  keep the sound). With the classic console, `mh` also brings its window forward when Windows
  allows it (a minimised window stays minimised). After 30 seconds the page adds
  *Nothing moves? Look at the PowerShell window of mh (in the taskbar) (Alt+Tab)*. The step
  chosen reaches `mh` through `.mh-step.json` of your reports folder, as the words of a form
  below: `mh` runs them at once (it used to start `mh menu` in a container of its own first,
  2 s per click). With reports in a named volume it is the command's exit code, `20 + n` for
  step `n` of `mh menu`. The tab shows the next page as soon as its server answers.
  Ctrl+C during a step (or on a page it opened) gives the prompt back: the home page does not
  come back, and no other step runs.
- **A step that needs no answer from you runs without the window** (`audit`, `share`, `push`,
  `pull`, the shortcuts, the folders): the page shows its output as it comes, and says how it
  ended. `clean`, `import`, `sort`, `undo`, `purge`, `shrink` and **Apply all** are asked **in the
  page**, once, with the figures it knows: *Set 128 extra copies aside?*, where they go, how to
  take them back; *Undo the run …?* names its run. The count is read again when you say yes: if it
  changed meanwhile, the page asks again with the new one. **Cancel** starts nothing. For `sort`,
  *Try with the latest month* starts the trial instead. The output's last lines stay in the
  dialog, with *To take it back: mh undo …*. **Stop** asks a step to stop: the file under way is
  finished first, and what was done stays journaled. `push`, `pull` and the steps run by Windows
  itself stop from the window only (Ctrl+C). The window of `mh` still shows every line. An `mh`
  written before this version runs them in its window, as before: `mh update` writes it again.
- **A step that takes words** (an album's name, your NAS's folder, a folder to
  remove, how many reports to keep): **Fill in** opens its form, the example filled in. The
  server checks each value and says why it refuses one (*no double quote*, *no control
  character*, *it cannot start with '-'*, *a folder as the Explorer shows it*); then it writes
  the words into `.mh-step.json` of your reports folder and ends with `199`. `mh` reads that file
  once, removes it, and runs those words: `Christmas 2025` stays one word. With reports in a
  named volume, or an older `mh`, the page gives the command to copy instead.
- **A short step that asks nothing** (*See each setting and where it comes from* `config`,
  *Back up the index and the settings* `backup`, *See what each run did* `history`, *Keep only
  the recent reports* `reports --prune`, *Forget every face* `people --forget`): the home page runs it **itself**, whatever `mh`
  opened it, and shows what it wrote in a dialog (*Runs in the page*, then *Done. What it
  wrote:*): no window to switch to. One at a time (*Another step runs: wait for its end.*); a
  step past 2 minutes is stopped; an error shows its message only. *Forget every face* deletes the faces
  only, read back. *Forget every face and every name* (`people --forget --names`) first opens a
  confirmation stating how many names go and listing them; it is offered only when
  `config.toml` names someone. Once it ran, its dialog shows `config.toml` read back (*0 names*),
  the names removed and where the previous file is kept (`/config/.history/`).
- **A long step** (`audit`, `clean`, `import`…) runs in the window of `mh` while the page stays
  open: its dialog shows the stage, a bar, how many files are done and how many a second. Close
  or reload the tab meanwhile: the step goes on, and the page, opened again, shows it again
  (*A step still runs*) until its end. Your browser asks once whether to notify you: say yes, and
  the end of the step is told by a notification while you are on another tab.
  **Every page** of the home server shows it too, not only the home page: a chip in its top bar
  (*⏳ Audit · 45 % · 3 min left*; nothing while no step runs) opens the same follow dialog,
  the tab's title starts with the progress (*45 % · Audit — …*), so the tab bar is the loader
  while you work elsewhere, and its end is said on the page shown (*Done: Audit.*, then the last ✅ line the step printed, then its 👉 *What next* line
  when it printed them; a step that stopped shows no ✅ line), or by the notification when the tab is hidden. A phone on the home Wi-Fi sees the chip too, read-only.
- **Choices waiting on several pages** (burst series, near duplicates, folder pairs, unwanted
  photos, files gone, intruder files, the faces of `people`, `library`): the home page says how many wait (*Choices waiting to be
  applied: 3*), each page named with its count and a link to it, and **Apply all** runs one
  `clean --decisions` for all of them: one run, so one `mh undo` takes them all back. The count
  is read from the decisions file each time; once applied, it is gone.
- **⚠️ For good**: `clean --delete` is asked once, in red, in the page; for
  `import --phone --free` the page asks first and `mh` asks again in its window before touching
  anything. `purge` opens the run's files first, and its
  page asks once: nothing is asked in the window.
- **Otherwise** (`mh home` typed, an older `mh`, or `docker run` alone): the button copies the
  command (*Command copied*) and the page keeps running; stop it with Ctrl+C in the window where
  `mh` runs, paste the command there (right click) and press Enter. When the browser refuses to
  copy (an address other than `127.0.0.1` or `localhost`), the command is selected: press Ctrl+C.

Every other page ([`review`](review.md), [the 🗂 Events tab of `library`](library.md#the-events-of-the-latest-classify),
[`places`](places.md), [`library`](library.md), [`people`](people.md))
wears the home page's look and theme, under a bar: **Documentation** opens that page's chapter,
next to its French twin (*En français*). When the home page opened it, the page shows in the
**same tab** (no new tab), and **⌂ Back to the home page** closes it (what you decided there is
already saved) and brings that tab back to the home page, on the space you left (*Clean*,
*Sort*…). A page typed in the console (`mh review`) has the same button and the same
**✅ Apply now**: `mh` runs the step, then opens the home page in that tab. Closing the tab instead ends the page and `mh` with it: the prompt comes back, or, started
from the desktop icon, its PowerShell window closes too.

The documentation itself is inside the image: every **Doc** and **Documentation** link of these
pages opens its chapter served by the tool, in the same look, offline, and written for the version
you run (the website may already describe a newer one). Its sidebar lists every chapter, its top
bar switches to the other language (**FR**), each page lists its sections and ends on the previous
and next ones. The links the terminal prints, and the HTML reports opened from the disk, still
lead to the [website](https://cavo789.github.io/media-hygiene/): no page of the tool answers there.

## From a phone on the home Wi-Fi: `mh --lan`

In Windows, **`mh` and its desktop shortcut open the home page to the phones of the same
Wi-Fi too**, until `mh` stops: this is the default (`lan = true`). You prefer the page on this
PC only? See [Keep the page on this PC only](#keep-the-page-on-this-pc-only) below.

1. `mh` finds the PC's address on the home network (*192.168.1.20*) and says *The home page opens
   to the phones of the home network too*. Windows may ask whether **Docker Desktop** may accept
   connections: allow it on **private networks** only.
2. The PC's page shows, in its sidebar, *On your phone*: the address, a **code** of 8 digits
   and its **QR code** (the window of `mh` says the same address and code).
3. On the phone, scan the QR code, or open the address and type the code: the home page opens.
   The phone stays paired **for good** (a cookie of its own, 400 days): the next `mh --lan`
   opens on it without a code. Without HTTPS, until `mh` stops only.

On the phone, the home page is the family's door, **Our photos**: *Find a photo* (search and
your folders), the albums, *See the places on a map* (read-only: look at the places and their photos, nothing is saved) and where you are; the stages that change photos (import, clean, sort, back
up) and the tools are not shown there, the PC keeps the whole cycle. Its title is yours with
`[home] family_title = "The Smiths"` in `config.toml` (empty: *Our photos*).

🔒 **The phone is read-only: every change is made on the PC.** From the phone: the page, where you are, the reports, the progress of an audit started on the PC,
[your albums](#your-albums-on-the-phone), and **search** (its photos opened at
the phone's size, and their videos; the originals only when the *Phones may download the originals* switch of the home page's sidebar is on (`lan_phone_originals` under `[review]` of `config.toml`), off by default: full size, GPS position included; *set aside*, *Apply now* and a move stay the PC's). Only a paired
phone reaches them: any other device of the Wi-Fi (a guest, a TV) gets the pairing page, or
nothing, on every address. While the phone shows a page, `mh` keeps running even with the
PC's tab closed; once `mh` stops, the phone's page says so.
Every other step stays on the PC (*Run this step on the PC*): its questions are asked in the
window of `mh`, which nobody sees from the sofa. One exception: **Show on the TV**, on the
phone's page, offers four choices: **🎲 At random** (a long show through the years, see
[slideshow](slideshow.md)), an album saved on the PC, **a folder** (one of the folders
analysed, the most recent photos first, shown by its last part: `2024-08 Holidays`) or, below
it, **a month** (by the date the audit read, across every folder). However many albums, the page stays
short: one **Albums (N)** button and, above it, the 3 albums last shown on the TV, whichever phone showed them (the PC keeps that date in `albums.json`); the albums
page it opens lists them all with a box to find one by its name, the last shown first, and a
tap on an album shows it on the TV. A tap starts that
[slideshow](slideshow.md) in the home page's own server, and the phone opens its remote at once.
It only shows: no photo moves, and the phone itself writes nothing. No album saved: the folder and the month are
still there.
The TV's bookmark (`http://<PC address>:8089/`: a welcome page, **📺 Slideshow**, then its
page) waits for a show and stays paired while
`mh` runs.

The *Show your photos on the TV* step, chosen on the PC, opens the [slideshow](slideshow.md) to
the home network too: the phone already paired reloads its page and gets the slideshow's remote.

| | |
|---|---|
| Who | A device on the same Wi-Fi **with the code**. After 3 wrong codes, **that device** waits 30 s (doubling at each new wrong code, 10 min at most): the others still pair. 20 wrong codes in a run close the pairing for all. The PC's card shows each attempt (*⚠ 5 wrong codes from 192.168.1.37 at 14:02*) with **Open pairing again** (a new code, the old one opens nothing; phones already paired stay paired; no restart of `mh`) and **It was me** (the line put away). Each device paired during the run is listed there with its time, and a message says so on the PC. |
| Load | One device keeps 48 connections open at most and the home network's doors 128 together; beyond, the connection is closed at once and the PC's card says it (*⛔ 52 connections refused from 192.168.1.37 at 14:02*). A phone loading a page of tiles uses 6, a TV as many: they never meet these caps. A request has 5 s to send its first lines there (30 s for a body), a phone 10 s to set up HTTPS. The PC's own page is never capped. Under Docker Desktop every device may show one address (the gateway's): the 48 are then shared by all of them, enough for several phones and a TV at once. |
| Where | The PC's private address only (`10.x`, `172.16–31.x`, `192.168.x`): never every interface, never the internet; `mh` opens no port on your router. It opens by itself [at home only](#on-another-wi-fi-than-yours). |
| How | HTTPS (`https://192.168.1.20:8088`), signed by a certificate authority `mh` makes on your PC: the phone installs it once (below); the code and the cookie never travel in clear. |
| Kept | `C:\Users\<you>\media-hygiene\lan\` holds that authority and the page's certificate; its keys never leave it ([what it vouches for, how to renew or revoke it](#the-phones-certificate-what-it-vouches-for-renew-it-revoke-it)). |
| Next time | A paired phone opens the page directly. The PC's card lists the **phones paired for good** (Android, iPhone… and the date) with **Forget this phone**: its cookie opens nothing any more. `phones.json` (in the `lan` folder) keeps only a hash of each phone's token. |
| Who came, and when | Each device on the card shows its **last seen** date and address, and its last 30 days: **pages opened** and **pictures viewed** (counts only, never which photos; `activity.json`, written every few minutes and when mh stops). Type a name (*Léa's phone*) then **Rename**. A phone **unseen for 90 days** is forgotten at the next start, and the card says which (TVs stay paired for good). **Forget every device** asks first in a window of the page (Esc or **Cancel** keep them all), then forgets all phones and TVs at once: each must type a code again. A device forgotten while it is connected is refused at its next request. If the `lan` folder is restored from an older copy, its list applies from then on; a new, empty folder means pairing again. |

### Once per phone: install the certificate

The PC's card says *First time on this phone? Install the certificate first:*
`http://192.168.1.20:8089/`. Open it on the phone (the TV's welcome page: tap **📱 Install on my
phone**), then on
Android tap **Download the certificate (Android)**, on an iPhone **Download the profile**:

- **Android**: in the **phone's Settings app** (the gear on the home screen, not Chrome's
  settings). Do not tap *Open* after the download: Android 11 and later refuse it (*cannot
  install CA certificates*).
  1. **Samsung**: *Settings › Security and privacy › More security settings › Install from
     device storage › CA certificate › Install anyway*.
     **Other phones** (Pixel…): *Settings › Security › More settings › Encryption and
     credentials › Install a certificate › CA certificate › Install anyway*.
  2. Open the *Download* folder and tap `media-hygiene-ca.crt`.

  Android warns that the network may be monitored: it is your own PC.
  Downloading is not enough, and **CA certificate** matters (not *VPN and app*, not *Wi-Fi*).
  Check: *Trusted credentials › User* shows *Media Hygiene (this PC)*, and Chrome shows `https`
  without a red cross; otherwise *Install* fails (*This app cannot be installed*).
- **iPhone, iPad** (in Safari): tap **Download the profile (iPhone, iPad)** and allow it, install
  *Media Hygiene (this PC)* in *Settings › General › VPN and device management* (the iPhone says
  *Not signed*: it comes from your own PC, and holds its public certificate only), then turn **Media Hygiene** on in *Settings › General › About ›
  Certificate trust settings*.

The page says, above the button, what installing it means and until when it is valid.

Then tap **Done: open Media Hygiene**, and pair with the code as above. When the PC's address
changes, or in the last 60 days of the page's certificate, `mh` signs a new one with the same
authority: nothing to install again. To keep the phone's
bookmark too, ask your box for a **DHCP reservation** of the PC, or open the page
[by the PC's name](#the-same-address-every-day-the-pcs-name). The [slideshow](slideshow.md) stays in plain HTTP: a TV cannot install a
certificate.

### The same address every day: the PC's name

Your box may give the PC another address one day, and the phone's bookmark then opens nothing.
The PC's name stays: Windows 10 and 11 answer for it on the home network, so the page also opens at
`https://<name of the PC>.local:8088`. The card *On your phone* writes it in full (*The same page by
this PC's name*).

- **The phones' certificate must know the name.** One made before this version does not: the card
  says so (*Renewed, the certificate also lets the phones open this page as…*). Nothing changes by
  itself: [renew it](#the-phones-certificate-what-it-vouches-for-renew-it-revoke-it) when you want,
  then install the new one on each phone.
- **Pair again under the name**, once: for a browser it is another page than the one at the
  address. An app already on the home screen keeps the address: remove it, and add it again.
- **iPhone, or Android 12 and later.** If the name opens nothing (an older Android, a box that
  separates its devices, *Private DNS* on the phone), the address still does: the QR code gives it.
- **At home only**: not [through a VPN](#through-your-own-vpn-mh---lan---vpn), where names of this kind do not pass.
- The PC renamed in Windows: the address keeps working, the name asks to renew the certificate.

### The phones' certificate: what it vouches for, renew it, revoke it

Installing a certificate authority on a phone is an act of trust: the phone then accepts every
page signed by it. So the one `mh` makes is limited:

- **home and Tailscale addresses only** (`10.x`, `172.16–31.x`, `192.168.x`, and `100.64–127.x`),
  and the name of this PC (`<name>.local`), never a website's name: whoever stole its key could imitate a page of your home network or of
  your Tailscale network, not your bank. `mh` opens its page on a Tailscale address
  [only when you ask](#through-your-own-vpn-mh---lan---vpn);
- **five years**; the PC's card and the phone's page give the date, and the card warns 60 days
  before the end, so that you can renew it and visit each phone in time;
- the key of what the phone installs (`ca.crt`) is **kept nowhere**: it signs once, in memory. The
  key that signs the page, `issuer.key`, stays in `C:\Users\<you>\media-hygiene\lan\authority-1\`.
  Neither [`mh backup`](backup.md) nor [`mh push`](push.md) copies it. Do not copy the `lan`
  folder to a share or a cloud folder yourself.

**Made by an earlier version (0.5 or before)**, the authority has no such limit and lasts 20 years:
whoever copied `ca.key` could imitate any website to your phones. It keeps working, nothing changes
by itself, and the PC's card says it (*⚠ The phones' certificate was made by an earlier version*).

**Renew it**, on the PC only: **Renew the certificate** on the card *On your phone*. It asks first,
as each phone then needs its new certificate (the phones stay paired):

1. On the phone, remove the former one. **Android**: in *Settings*, search for *User certificates*
   (or *Trusted credentials › User*), then *Media Hygiene (this PC)* › *Remove*. **iPhone, iPad**:
   *Settings › General › VPN and device management*, the profile *Media Hygiene (this PC)* ›
   *Remove*.
2. Install the new one [as the first time](#once-per-phone-install-the-certificate).

The former authority works until the new one is written whole, then its key is deleted. Cut short
(a power cut), the renewal leaves either the former one or the new one, never a mix: the card says
which.

**Revoke it** (a phone given away, a key copied, no more `mh --lan`): remove the certificate **from
each phone**, step 1 above. Only that ends the phone's trust. On the PC, stop `mh` and delete the
`lan` folder: the next `mh --lan` makes a new authority, to install and pair again.

### Media Hygiene as an app on the phone

Once paired over HTTPS, the phone may keep the home page as an app, with the meerkat as its
icon: **Android** (Chrome) offers *Install app* (or ⋮ › *Add to Home screen*); on an
**iPhone**, Safari says how in one line: *Share*, then *Add to Home Screen*. The icon then
opens the home page directly, no QR code, no code. When Media Hygiene is not running on the
PC, the app shows the asleep meerkat, *Media Hygiene is asleep*, instead of the browser's
error, and opens the page again by itself once `mh` runs. While it opens, an iPhone shows the
meerkat of the startup screen rather than a blank page. The app keeps that page only:
never a photo. Nothing is published: no store, no account, no internet.

The phone cannot open the page? The card *On your phone* says why: *No home network found*
(the page opens for the PC alone, nothing fails), or Windows counts the Wi-Fi as **public**: set
it to private in *Settings › Network & Internet › Wi-Fi › Private network*. The first time,
Windows may ask about Docker Desktop once: tick **Private networks**, then **Allow**.

### Keep the page on this PC only

No phone at home, or you do not want one? Turn it off once with the **Open this page to phones** switch in the home page's sidebar (it writes `config.toml`, reads it back, and applies the next time `mh` starts), or by hand in `config.toml`:

1. In Windows PowerShell, open the file (`mh config` creates it the first time):

   ```powershell
   mh config
   notepad "$HOME\media-hygiene\config\config.toml"
   ```

2. Find the line `lan = true` (under `[review]`) and change it to:

   ```toml
   lan = false
   ```

3. Save, close Notepad, then type `mh update` (it writes the change into `mh` and the shortcut).

From then on, `mh` and its shortcut keep the page on this PC: no card *On your phone*, no
question from Windows' firewall. For one evening with a phone, type `mh --lan`: the page opens
to the Wi-Fi for that run only. To open it again every time, put back `lan = true`, then
`mh update`.

Windows PowerShell only for now.

## Your albums, on the phone

At home, show an album to the family **on your own phone**, without the TV: pair it once with
`mh --lan` (above), then open **Open the albums** on its home page (or, on the PC, *Share ›
Your albums*). The relatives look at your screen and pair nothing.

- **The list**: each [album](library.md#put-photos-in-an-album), its cover, its dates, its
  place and how many photos it holds.
- **An album**, as the big photo apps show it: a **cover** (the sharpest photo of the first
  day), the album's name, its dates and its place (named offline, from the photos' GPS), then
  a **mosaic** grouped by day, *Monday 10 July 2023 · Heraklion*.
- **A tap** opens the photo full screen; **a swipe** goes to the next or the previous one;
  **a tap** (or the phone's *Back*) closes it. The next photos are loaded in advance.
- **Videos** play in place, as on the TV: H.264 as it is; another format (HEVC, AVI) is
  labelled, never converted.
- 🔒 **Read only**: albums are made and changed on the PC (*➖ Take out*, *➕ Add*, *🖼 Cover*,
  [the albums' reference](../reference-albums.md)); the phone shows them.

| | |
|---|---|
| Your photos | 🔒 Only read. The phone gets pictures sized for it (1440 pixels at most, kept in `/cache`), an original only with `[review] lan_phone_originals = true`. |
| What the phone reaches | The albums and **their** files; the rest of your library through *Search* and *Browse* only (read only). |
| Where | The home Wi-Fi only, while `mh` runs on the PC (said on the page). |

## Seeing your photos away from home

| Where you are | What to do |
|---|---|
| Your phone is far from home, the PC is on at home | [`mh --lan --vpn`](#through-your-own-vpn-mh---lan---vpn): your phone reaches the PC through your own private network |
| You took the laptop with you (at the in-laws') | `mh`, then [answer the card](#on-another-wi-fi-than-yours): that Wi-Fi sees the page for this session only |

⛔ **Never forward a port of your router to `mh`**, nor put it behind a public address: its pages are
made for a home network, not for the whole internet. `mh` refuses a public address in every case.

### Through your own VPN: `mh --lan --vpn`

A VPN such as **Tailscale** or **WireGuard** links your own devices as if they were on the same
Wi-Fi, wherever they are. The PC stays at home, switched on; the page is reached by your devices
only.

1. Install the VPN on the PC **and** on the phone, and connect both (see its own site; it is
   another publisher's software, not a part of Media Hygiene).
2. On the PC, in Windows PowerShell:

   ```powershell
   mh --lan --vpn
   ```

3. Before you leave, on the phone, the VPN switched on: scan the QR code of the card
   *On your phone*, or open its address and type the code. The phone must have
   [the certificate](#once-per-phone-install-the-certificate); one that has it already for the home
   Wi-Fi installs nothing more.
4. Away from home, switch the VPN on and open the same address.

| | |
|---|---|
| For this launch only | Nothing is saved: the next `mh` opens to the home Wi-Fi as usual, and a VPN's address is refused again. Type `--vpn` each time. |
| Instead of the Wi-Fi | The page opens on the VPN's address **only**: a TV or a phone without the VPN does not reach it, at home either. |
| Paired | Once more on this address, then for good like at home. Family, guests, read-only: the same rules. |
| No VPN found | The card says it and the page stays on this PC: connect the VPN, then type the command again. |

### On another Wi-Fi than yours

The first time the page opens to a network, `mh` remembers it as **your home**. On another one (the
in-laws', a hotel), the page stays on the PC and the card *On your phone* asks:

- **Open for this session only**: until `mh` stops. The devices paired at home must type the code
  shown, unless you tick **Accept the devices paired at home without a code**;
- **This is my home: open here each time**: after a move or with a new router. It is added to the
  networks remembered.

The page starts again and comes back by itself in a few seconds; an audit under way stops, what it
read is kept. A network Windows counts as **public** is never remembered without your click.
[`mh slideshow --lan`](slideshow.md) asks the same in its window (Enter: no).

`mh` recognises your home by the hardware address of its router. It stays in
`C:\Users\<you>\media-hygiene\home-network.txt`: never sent, never shown, never copied by
[`mh push`](push.md) or [`mh backup`](backup.md). Delete the file to forget every home: the next
private network is then the new one.

## A USB stick or a NAS that comes and goes

`mh` starts the home page with what is there, and follows the rest while the page is open.

| | What happens |
|---|---|
| **A disk or a stick not plugged in** | The page starts without its folder (one line in the window: *not plugged in, shown once it is*). `mh` checks your folders every 3 seconds: plugged in, the page starts again with it (2 to 3 seconds, estimated). |
| **A disk pulled out** | The same, the other way: the page starts again without it. |
| **A NAS off when the page starts** (your backup) | The page starts without it. `mh` knocks at its door once a minute, without waiting for it; as soon as it answers, the page starts again with it. Only when its password is kept, or was typed in this window: nothing is asked again. |
| **A NAS that falls asleep** | The page stays open, and nothing knocks to wake it up. A photo of it that you open is given a few seconds, then said out of reach. |

The page never starts again while it works on your photos (an audit, a step): it waits for the
end. **An open tab follows by itself**: it reloads once the page has started again, where you
were. *Media Hygiene stopped* shows only when nothing has answered for 5 seconds.

**A photo whose disk is away** stays in the library: its tile shows a grey *Not plugged in* (or
*NAS not reachable*) in place of the picture when no preview was kept, and the large view says
which folder to plug in, or that the NAS does not answer. Nothing is deleted, and nothing is
noted as unreadable: plug it in, the photo is back. On the TV, such a photo is passed over.

**To remove a USB stick**, use **⏏ Remove the USB stick (E:)** at the top of the page: it lets go
of the stick, you eject it in Windows, and the page says when you can pull it out
([`mh eject`](launcher.md#remove-a-usb-stick-mh-eject)).

## Showing photos to visitors

A tablet at the in-laws', a friend's phone at home: pair it as a **guest**, and it sees only
the albums you chose for guests, never the rest of your library.

1. On the PC, open an album (*Share › Your albums*, then the album) and tick
   **🧳 Show to guests**. Tick as many albums as you like; the tick is saved in `albums.json`
   and read back.
2. On the home page's card *On your phone*, choose **🧳 Guest**: the card shows the guests'
   code and its QR code (the **👪 Family** one stays for your own phones).
3. On the visitor's device, scan the QR code or type the code, as for a phone.

| | 👪 Family | 🧳 Guest |
|---|---|---|
| Sees | The whole library (*Search*, *Browse*), the albums, the reports | The albums ticked **Show to guests**, their photos and videos |
| Anything else | Read only | Nothing: every other address answers *not found* |
| Paired | 400 days (HTTPS) or this run | Until midnight of the day it paired: the next day it gets the pairing page and types the guests' code again (*Forget* it sooner on the PC's card) |

Untick an album and it disappears from the guests' devices at their next tap. The card on the
PC lists each device with *Guest* and the time its pairing ends next to its name. For a one-off, an album's 🔗 link (24
hours, no pairing) is still there.

## The keyboard, the palette, the theme

| Key | What it does |
|---|---|
| <kbd>Enter</kbd> | When the page opens, runs the next step: its button has the focus. |
| <kbd>Ctrl</kbd>+<kbd>K</kbd> or <kbd>/</kbd> | *What do you want to do?*: every action and every space, found by everyday words (*phone*, *NAS*, *undo*), then the sections of the documentation (opened in a new tab); <kbd>↑</kbd> <kbd>↓</kbd> choose, <kbd>Enter</kbd> runs. |
| <kbd>↑</kbd> <kbd>↓</kbd> | In the sidebar, from one space to the next (one <kbd>Tab</kbd> stop for the whole sidebar). |
| <kbd>?</kbd> | The keys. |
| <kbd>Esc</kbd> | Closes what is open. |

A keyboard-only walk: <kbd>Tab</kbd> once shows *Skip to the content*; <kbd>Enter</kbd> on it
jumps over the sidebar. <kbd>Shift</kbd>+<kbd>Tab</kbd> back to the sidebar, <kbd>↓</kbd> to
*Clean*, <kbd>Enter</kbd> opens its page. <kbd>Ctrl</kbd>+<kbd>K</kbd>, type *phone*,
<kbd>Enter</kbd>: the phone's step runs. Reload the page: <kbd>Enter</kbd> runs the next step.
The focus ring shows only for the keyboard; the toasts are read by screen readers.

The theme follows Windows (light or dark); **Auto**, **Light** and **Dark** at the bottom of the
sidebar choose for this browser. Animations stop when Windows asks for reduced motion. The
fonts and pictures come from the image itself: the page asks nothing of any other site.

## Options

| Option | What it does |
|---|---|
| `--port PORT` | Port of the page, 8088 by default; publish the same one. |

## Good to know

- **A USB stick, a disk or a NAS that comes and goes**: the page follows it
  ([above](#a-usb-stick-or-a-nas-that-comes-and-goes)). A command typed alone still refuses a
  missing folder.
- The page answers only at `127.0.0.1` or `localhost` (and, under `mh --lan`, at the PC's address
  to a paired phone), and only to its own buttons: another site cannot choose a step for you.
- Closing the page's browser tab, or Ctrl+C in the terminal stops the page
  and gives the prompt back; an audit running stops between two files. A closed tab is noticed
  about 10 seconds later (*The home page's tab was closed: the home page stopped.*); a reload, or
  a tab left in the background, never stops it.
- The steps are read again from the tool's folders each time the page loads: what another
  window did shows at the next reload. A button of a page drawn before such a change is refused
  (*The steps changed since the page was shown*) and the page shows the steps again.
- `config.toml` is read again when you change it, the next audit run from the page included. A
  typo that makes it unreadable is said at the top of the page (*…config.toml cannot be read: …
  The last good settings stay until it is fixed.*); the line goes once the file is fixed.
- If the page stops unexpectedly (a bug, Docker out of memory), `mh` starts it again by itself
  (*The home page stopped unexpectedly: started again.*); a second stop within a minute gives the
  prompt back.

## Go further

- [`menu`: the same steps in the terminal](menu.md)
- [`status`: where you are, in one second](status.md)

## The built-in help

<details>
<summary><code>home --help</code></summary>

<!-- capture: help-home.txt -->
```text
 Usage: media-hygiene home [OPTIONS]

 The home page in your browser: where you are, the next step as a button, every
 step of the guides, the reports.

╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --port          PORT [x>=1]  Port of the page. docker run publishes it under │
│                              the same number on your computer: -p            │
│                              127.0.0.1:9000:9000 for --port 9000. Default:   │
│                              port in config.toml, 8088.                      │
│ --help  -h                   Show this message and exit.                     │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [All commands](../reference-commands.md) · [Documentation](../README.md)
