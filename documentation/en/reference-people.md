# People

[Documentation](README.md) › Reference · 🇫🇷 [Français](../fr/reference-people.md)

`people` finds the **faces** in your photos, groups those that look alike, and shows the groups
in your browser: probably one person per group. It reads the photos the audits listed, from the
cache: run an [audit](start/01-first-audit.md) first, with `/cache` mounted
([step 2](start/02-keep-the-cache.md)). The faces stay **in the cache**, on your computer.

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\config:/config" `
  -p 127.0.0.1:8088:8088 `
  cavo789/media-hygiene people
```

```text
🔒 Read-only: your photos and videos are not touched.
🔒 Faces are personal data: they stay in the cache (/cache), nothing is sent anywhere.
'people --forget' deletes them all.
Downloading the two face models into the cache, once (39 MB): they run on this computer,
nothing about your photos is sent.
2,000 photos of 2,000 to analyse; the next runs analyse new ones only.
✅ 2,000 photos analysed: 1,436 faces, 0.21 s per photo.
✅ 1,436 faces in 2,000 photos: 37 groups of faces alike, the largest 212, 140, 96, 51, 33; 288
seen once.
Left out: 301 faces smaller than 40 pixels, 64 blurrier than 30.
✅ Named: Chloé: 412 photos, Manon: 236 photos.
✅ Faces ready, open http://127.0.0.1:8088/ in your browser to name them; each name is saved at
once in config.toml. Ctrl+C stops it; the photos are not changed.
```

The page shows the people already named first, then the groups, largest first, a few dozen faces
each; a click on a face opens its photo. **Type a name** on a group to name it (below). The
photos are never changed: the names go into your `config.toml` (`/config`). Without `/config`
mounted, the page shows the groups and the names already given, and saves none.

## Name the groups

![The people page: the largest group named Chloé, the name read back from config.toml at the top (Saved in config.toml, read back: Chloé, 7 confirmed faces), her seven faces below; then Group 2 and Group 3, not named yet, each with its field to type a name and its buttons Name, Name with others, Ignore this group](images/people.webp)

| On a group | What it does |
|---|---|
| Type a name, then Enter | The faces shown (a few dozen, spread over the group) are confirmed as this person's: they show under **✓ verified**. The other faces of the group, and the faces that look like them, show under **attributed**. To check every face of a group before naming it, click **and N more faces**. The names already given are suggested as you type. A second group named like an existing person **adds** to their faces: a child at every age. |
| Pick (`x`), then name | Name several groups at once: the same person split in two groups. |
| × on a face | This face is someone else's: it is **marked**, greyed and framed in red, and stays in place (nothing moves; ↺ puts it back). The next button of the group saves the marks with what it does: the name, *Yes, these N faces are …*, or *Not … : take out these N faces*. A marked face is never given this name again. |
| ✎ on a face, Ctrl+click, Shift+click | **Name one face, or a few**, not the whole group: ✎ picks this face only, Ctrl+click adds or takes out a face, Shift+click a range of the section (a plain click still opens the photo large). A line then asks *Not Chloé, these N faces are… [name]*: type or choose a person, existing or new. One save confirms the faces as that person's and rules them out of the group they were in, read back from `config.toml`. The large view offers the same line for the face shown, then goes on with the next one; its **👤 Identify someone** opens [`person`](commands/person.md) on that photo, and the line under it lists every face of the photo, each named with a click, as in every large view. The other faces like those named are then suggested to that person, so naming a few faces of Manon pulls the others out of Chloé's group. |
| 📁 on a face, 📁 Show the N faces whose folder or file names … | The photo's folder or file name holds the name of a person you named (*Avril 2004 - Manon 5 mois*, *Petite Manon.png*; whole words, without case or accents) and the face is **alone on its photo** (on a group photo the folder says who is there, not which face is them): the face says **📁 Manon**, in red when it is not the section's name. Among the faces shown, a section offers first **📁 Show the N faces whose folder or file names Manon** for its own name: the section shows those faces only, picked, and **✓ Yes, these N faces are Manon** confirms them. Then, for the other names, **📁 Show the N faces whose folder or file names Chloé: not Manon?**: those faces only, picked, *Chloé* typed in *Not Manon, these N faces are…*; check them, then Enter. The button looks through **every face of the group**, not only those shown (they load on the first click): done once, it does not come back for the same faces. In that view the group's own buttons (*Yes, these 60 faces are…*) wait, so that nothing acts on faces you do not see; **×** on a face leaves it out of the count, and the confirmation saves it as *not Manon*. **✕ Show all the faces** comes back. A hint only: nothing is named from a path without that click. |
| S M L XL, ◀ | In the bar (S M L XL) and on the left panel's edge (the ◀ handle), as on every page of photos ([`library`](commands/library.md), [`person`](commands/person.md), the reviews): the size of the faces (XL to tell small children apart) and the left panel hidden, kept in this browser. |
| Ignore (`i`) | Strangers, posters, statues: the group is not shown again, nor the faces close to it. |
| Yes, these N faces are … (`y`) | On an **attributed** section: the faces shown are this person's. They move to **✓ verified**, and the next ones show: take out the wrong ones with ×, confirm, again. An empty attributed section is not shown. |

The keyboard is enough: ↑ ↓ (or `j` `k`) move between groups, Enter types a name. Each change is
written into `config.toml`, then **read back from the file** and shown at the top of the page
("Saved in config.toml, read back: Chloé, 58 confirmed faces."). `config.toml` lists the people;
the faces of each one live in a file of their own, in the `people` folder next to it, so that
`config.toml` stays short however many faces you confirm:

```toml
# config.toml
[[people.person]]
name = "Chloé"
file = "people/Chloé.toml"
```

```toml
# people/Chloé.toml
faces = [
    {path = 'C:\Photos\2019\IMG_0412.jpg', id = "3f9a0c41d2e8b7a5:2841337", face = 0},
    {path = 'C:\Photos\2023\IMG_7781.jpg', id = "a07be3349c1f0d62:3120554", face = 1},
]
rejected = [
    {path = 'C:\Photos\2008\IMG_0042.jpg', id = "d41c88e07a9b3f10:1904210", face = 1},  # taken out with ×
]
```

Each face names its photo three ways: `path`, where it is on your PC; `id`, the start of its
SHA-256 and its size, what media-hygiene trusts; `face`, its number in the photo. `sort`, `undo`
and the quarantine rewrite `path` at once; a folder renamed in Explorer is found again by its
`id` at the end of the next audit (`audit`, `import`, or the home page's), between identical
copies the one of the same file name. A photo edited since is another photo: its faces lose
their name. Faces still written `"/data/c/…#0"` (before this version) load as they are and get
their `id` at the next audit; over 50 photos the cache has not read, that audit says first
*N named photos read once…*.

The faces of strangers go to `people/ignored.toml`; the faces left unnamed by a **×** on a wrong
guess, to `people/unguessed.toml` (no name is guessed for them; naming one takes it out). Keep the `people` folder with
`config.toml` when you copy or back it up: a missing file stops the next run, with the line to
fix. A `config.toml` written before this version, the faces inline, still loads; the page moves
them to the files on its first save.

Each face is written by its photo and its number in it, never by its group: a new grouping (new
photos, another `similarity`) keeps every name. The other faces get the name of the **nearest
confirmed face**, when they look alike enough (`similarity`); below that, they stay unnamed.
These **attributed** faces count for `library` and `classify` like the verified ones: the page
shows them apart so that you can check them.

## Find them: `library`

Once named, people are words of [`library`](commands/library.md), with nothing else to run:

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges -v "C:\Photos:/data/c/Photos:ro" -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\config:/config" `
  cavo789/media-hygiene library Chloé montagne
```

`Chloé montagne` finds the photos with Chloé where "montagne" comes from any source (folder,
town, what the vision model saw); `person:chloe` looks among the people only (case and accents
do not matter); `person:"Mamie Jeanne"` is a name of two words. A name nobody has yet is said in
one line: name the group on the page first.

On the search page, a click on a name under a photo says **why** the photo has it: *confirmed by
you* (a face you named on the people page, a face of reference), or *close to a face you
confirmed*: then the face of the photo and that reference are shown side by side, with the
score, e.g. *resemblance 0.41, a name is given from 0.36 (`[people] similarity`)*. The score is
the likeness of the two faces (cosine, 0 to 1): the higher, the surer. A face just above the
threshold is the one to check; when another person comes close too, the panel says so. **Yes, it
is …** confirms the face (it becomes a reference too), **Not …** takes the name off it, as the ×
does. When many names just above the threshold are wrong, raise `similarity` a little (`0.40`,
then `0.45`): fewer faces get a name, and fewer wrong ones.

## File them: a `person` rule

Once named, people can also sort the photos: a `person` rule of `classify`
([sorting, step 6](sort/06-write-down-what-you-know.md#people)) gives a category to the events
where someone shows.

```toml
[[classify.rules]]
name = "With Chloé"
match = "person"
names = ["Chloé"]
category = "People/Chloé"
```

An event goes to the rule when at least **10 %** of its photos show Chloé (`min_share = 10`:
she may be the one taking the pictures); a photo outside any event goes when it shows her.
`names = ["Chloé", "Manon"]` takes the events with either of them; add `all = true` for those
with both. The names are those of the page: the faces confirmed, and the faces close enough to
them (attributed), as `library` finds them. A name nobody has yet stops `classify`
before anything is read, and names the rule.

The whole path, from the first `people` to the sorted folders, step by step: [sorting, step
10](sort/10-sort-by-person.md).

## During the audit: `audit --people`

`audit --people` runs the audit, then counts the photos not looked at for faces yet, measures a
few of them on your computer, says how long the rest takes, and **asks** before going on.
`--yes` does not ask; without a terminal (no `-it`), nothing waits: the audit ends without faces.
No page opens: run `people` afterwards to see the groups; when there is no copy to clean nor
burst to review, 👉 *What next* gives its full command. `[people] with_audit = true` does it
at every audit.

## How it works

| Step | What happens | Where |
|---|---|---|
| Find | YuNet (OpenCV Zoo, MIT licence) finds each face: a box and five points (eyes, nose, mouth). | Your computer |
| Describe | SFace (OpenCV Zoo, Apache 2.0 licence) turns each face, set upright, into 128 numbers: close numbers, probably the same person. | Your computer |
| Group | Faces whose numbers are close enough are grouped, again at every run, in seconds: a new setting groups differently without analysing anything again. | Your computer |
| Show | The page cuts each face out of its photo when your browser asks for it; nothing is written. | `127.0.0.1` only |

Each photo is analysed **once**: the next runs analyse only the new or changed photos. Ctrl+C
stops between two photos and keeps what is done. Videos are not analysed yet. A large collection
takes a while the first time: measure first (below).

The faces have one more use: in a burst series that `people` has looked at entirely, the ⭐ of
[the burst review](clean/10-review-bursts.md) goes to the shot whose faces are sharpest.

## Your privacy

The numbers that describe a face are **biometric data**, the most sensitive kind of personal
data (GDPR, article 9). The tool treats them so:

- they stay in the index of the cache (`/cache`), never in your photos, never in the reports;
- nothing is sent anywhere: the models run on your computer, the page is served on `127.0.0.1`
  only, and the faces it shows are cut from the photos on request, never saved;
- the telemetry of the ONNX Runtime library, which runs the models, is on by default in its
  official builds (its `Privacy.md` says so): since November 2026 we turn it off
  (`ORT_DISABLE_TELEMETRY`), so that this promise holds;
- the only access to the network is the **one-time download of the two models** from OpenCV Zoo
  on GitHub, checked by their SHA-256. It sends nothing about your photos. Without network, the
  error names the two files to save by hand into the `models` folder of the cache;
- the names are in your `config.toml`, as text: the faces they name are written by photo and
  number, never as numbers that describe a face;
- **`people --forget`** deletes every face from the cache (their place in the file is
  overwritten), then reads the index again to show that none is left. It then asks whether the
  names of `config.toml` go too, and reads the file back to show it.

## Measure first: `--sample`

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges -v "C:\Photos:/data/c/Photos:ro" -v media-hygiene-cache:/cache `
  cavo789/media-hygiene people --sample 200
```

`--sample N` analyses N photos at random, prints the time per photo and the estimate of a full
run, and stops. The faces found are kept: the full run goes on from there.

## One folder first: `--path`

`--path "C:\Photos\2019"` analyses and groups only the photos below that folder (host path, as
you mounted it); repeat it for several folders.

## Settings: `[people]`

| Setting | Default | Meaning |
|---|---|---|
| `similarity` | `0.363` | How alike two faces must be (cosine, 0 to 1) to be the same person. Higher: more, smaller groups; lower: people mixed. `0.363` is SFace's documented value. |
| `min_face` | `40` | Faces smaller than this many pixels (shorter side of their box) are left out: too small to recognise. |
| `min_sharpness` | `30` | Faces blurrier than this are left out: a blurred face drifts away from the same face seen sharp. |
| `with_audit` | `false` | `true`: every `audit` looks for faces too, after asking, as `audit --people` does. |
| `videos` | `false` | `true`: faces are looked for in videos too, on five frames of each (10 % to 90 % of its length); one person seen on several frames counts once. About one second per video, a few times a photo's. *Identify someone* then shows a video's faces like a photo's. |
| `ignored`, `[[people.person]]` | none | Written by the page: the faces ignored, and each person's name, confirmed faces (`faces`) and faces taken out (`rejected`). |

They choose which faces are grouped, and how: changing them analyses nothing again. `min_face`
and `min_sharpness` decide which faces count **at all**, not only which are grouped: a face left
out of the page is named by nobody (in `library`, `classify`, the inventory, the XMP sidecars), so
no name is ever given that you cannot see and correct; a face you confirmed keeps its name. To try
another value once: `-e MEDIA_HYGIENE_PEOPLE__SIMILARITY=0.45`.

## Not there yet

- A column in the inventory; the names in the `.xmp` sidecars.
- The faces of videos.

To **find** the photos of someone, a photo manager such as Immich already does it well; `people`
is here to **file** them by who is in them, with `classify` and `sort`.
