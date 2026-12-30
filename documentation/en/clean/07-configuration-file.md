# 7. The configuration file

[Documentation](../README.md) › Cleaning, step 7 of 15 · 🇫🇷 [Français](../../fr/clean/07-configuration-file.md)

Your preferred folders, your backup, your language: rather than typing them in every
command, write them once in a file, `config.toml`. The tool reads it at every run.

## Create the file

The tool only sees the folders you mount: it reads the file in a folder of yours mounted on
`/config` (`mh` mounts `$HOME\media-hygiene\config`). Run the `config` command once:

```powershell
mh config
```

<details>
<summary>Without <code>mh</code>: the full command</summary>

```powershell
mkdir -Force "$HOME\media-hygiene\config"
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges -v "$HOME\media-hygiene\config:/config" cavo789/media-hygiene config
```

</details>

A commented `config.toml` has appeared in `C:\Users\<you>\media-hygiene\config`. Open it with any
text editor, Notepad is fine:

```powershell
notepad "$HOME\media-hygiene\config\config.toml"
```

<details>
<summary>What <code>config</code> printed (its first line says the file was created, then every setting)</summary>

<!-- capture: config-first.txt|A commented configuration file| -->
```text
💡 A commented configuration file was created: /config/config.toml.
Effective settings
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┓
┃ Setting                       ┃ Value                         ┃ Origin       ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━┩
│ general.locale                │ en                            │ command line │
│ general.timezone              │                               │ default      │
│ general.verbosity             │ info                          │ default      │
│ general.color                 │ never                         │ command line │
│ general.check_updates         │ True                          │ default      │
│ folders.preferred             │ []                            │ default      │
│ folders.protected             │ []                            │ default      │
│ folders.excluded              │ []                            │ default      │
│ folders.backups               │ []                            │ default      │
│ scan.categories               │ {}                            │ default      │
│ scan.extensions               │ []                            │ default      │
│ scan.excluded_names           │ []                            │ default      │
│ (always skipped)              │ ['media-hygiene',             │ built-in     │
│                               │ '$recycle.bin', 'system       │              │
│                               │ volume information',          │              │
│                               │ '@eadir', '#recycle',         │              │
│                               │ '@recycle', '.@__thumb',      │              │
│                               │ '.trash', '.trash-*',         │              │
│                               │ '.trashes', '.thumbnails']    │              │
│ scan.full_check_days          │ 7                             │ default      │
│ scan.read_whole_mb            │ 128                           │ default      │
│ scan.companions               │ ['.xmp', '.aae', '.thm',      │ default      │
│                               │ '.json', 'thumbs.db',         │              │
│                               │ 'desktop.ini', '.ds_store',   │              │
│                               │ '.picasa.ini', 'picasa.ini',  │              │
│                               │ '.nomedia', '.lrv', '.srt']   │              │
│ keep.generated_names          │ ['_?(IMG|VID|MVI|MOV|SAM|DSC[ │ default      │
│                               │ NF]?|_DSC|PICT|CIMG)[_-]?\\d+ │              │
│                               │ ',                            │              │
│                               │ '(IMG|VID)[_-]\\d{8}[_-]\\d{6 │              │
│                               │ }([_-]\\d+)?',                │              │
│                               │ '(IMG|VID|AUD)-\\d{8}-WA\\d+' │              │
│                               │ , '_?MG_\\d+', 'P\\d{7}',     │              │
│                               │ 'PXL_\\d{8}_\\d+.*',          │              │
│                               │ '\\d{8}_\\d{6}(_\\d+)?',      │              │
│                               │ '\\d{4}-\\d{2}-\\d{2}         │              │
│                               │ \\d{2}\\.\\d{2}\\.\\d{2}(-\\d │              │
│                               │ +)?',                         │              │
│                               │ '(GOPR|G[HX]\\d{2})\\d{4}',   │              │
│                               │ 'DJI_\\d+',                   │              │
│                               │ '(FB_IMG|received|Snapchat)[_ │              │
│                               │ -]\\d+', '(Screenshot|Screen  │              │
│                               │ Shot|Capture d.écran)([       │              │
│                               │ _-].*)?', 'image\\d*',        │              │
│                               │ '[0-9a-f]{8}(-[0-9a-f]{4}){3} │              │
│                               │ -[0-9a-f]{12}',               │              │
│                               │ '[0-9a-f]{16,}', '\\d{1,6}']  │              │
│ keep.generic_folders          │ ['DCIM',                      │ default      │
│                               │ '\\d{3}[A-Z0-9_]{5}',         │              │
│                               │ 'Camera( Roll| Uploads)?',    │              │
│                               │ 'WhatsApp (Images|Video)',    │              │
│                               │ 'Sent',                       │              │
│                               │ 'Downloads?|Téléchargements', │              │
│                               │ 'Screenshots|Captures         │              │
│                               │ d.écran', '(New               │              │
│                               │ folder|Nouveau dossier)(      │              │
│                               │ \\(\\d+\\))?',                │              │
│                               │ 'Import(s|ed)?|Temp|tmp',     │              │
│                               │ 'Photos from \\d{4}',         │              │
│                               │ '(?P<year>(?:19|20)\\d{2})',  │              │
│                               │ '(?P<year>(?:19|20)\\d{2})[-_ │              │
│                               │ . ](?P<month>\\d{1,2})',      │              │
│                               │ '(?P<month_name>janvier|janua │              │
│                               │ ry|januari|jan|février|fevrie │              │
│                               │ r|february|februari|feb|fév|f │              │
│                               │ ev|mars|march|maart|mar|avril │              │
│                               │ |april|apr|avr|mai|may|mei|ju │              │
│                               │ in|june|juni|jun|juillet|july │              │
│                               │ |juli|jul|juil|août|aout|augu │              │
│                               │ st|augustus|aug|septembre|sep │              │
│                               │ tember|sep|sept|octobre|octob │              │
│                               │ er|oktober|oct|okt|novembre|n │              │
│                               │ ovember|nov|décembre|decembre │              │
│                               │ |december|dec|déc)\\.?[       │              │
│                               │ _-]*(?P<year>(?:19|20)\\d{2}) │              │
│                               │ ',                            │              │
│                               │ '(?P<year>(?:19|20)\\d{2})[   │              │
│                               │ _-]*(?P<month_name>janvier|ja │              │
│                               │ nuary|januari|jan|février|fev │              │
│                               │ rier|february|februari|feb|fé │              │
│                               │ v|fev|mars|march|maart|mar|av │              │
│                               │ ril|april|apr|avr|mai|may|mei │              │
│                               │ |juin|june|juni|jun|juillet|j │              │
│                               │ uly|juli|jul|juil|août|aout|a │              │
│                               │ ugust|augustus|aug|septembre| │              │
│                               │ september|sep|sept|octobre|oc │              │
│                               │ tober|oktober|oct|okt|novembr │              │
│                               │ e|november|nov|décembre|decem │              │
│                               │ bre|december|dec|déc)',       │              │
│                               │ '(?P<month_name>janvier|janua │              │
│                               │ ry|januari|jan|février|fevrie │              │
│                               │ r|february|februari|feb|fév|f │              │
│                               │ ev|mars|march|maart|mar|avril │              │
│                               │ |april|apr|avr|mai|may|mei|ju │              │
│                               │ in|june|juni|jun|juillet|july │              │
│                               │ |juli|jul|juil|août|aout|augu │              │
│                               │ st|augustus|aug|septembre|sep │              │
│                               │ tember|sep|sept|octobre|octob │              │
│                               │ er|oktober|oct|okt|novembre|n │              │
│                               │ ovember|nov|décembre|decembre │              │
│                               │ |december|dec|déc)',          │              │
│                               │ '(?P<year>(?:19|20)\\d{2})-\\ │              │
│                               │ d{2}-\\d{2}(?:\\.\\.[\\d-]+)? │              │
│                               │ ']                            │              │
│ clean.confirm                 │ True                          │ default      │
│ clean.returned                │ True                          │ default      │
│ clean.purge_hint_days         │ 30                            │ default      │
│ clean.workers                 │ 4                             │ default      │
│ clean.quarantine_headroom_gb  │ 1.0                           │ default      │
│ review.propose_aside_below    │ 0.35                          │ default      │
│ review.identical_below        │ 6                             │ default      │
│ review.brightness_gap         │ 60.0                          │ default      │
│ review.clipped_gap            │ 0.25                          │ default      │
│ review.port                   │ 8088                          │ default      │
│ review.lan                    │ True                          │ default      │
│ review.lan_phone_originals    │ False                         │ default      │
│ review.unwanted               │ {'tiny_megapixels': 0.16,     │ default      │
│                               │ 'screenshots': True,          │              │
│                               │ 'dark_mean': 25.0,            │              │
│                               │ 'dark_share': 0.7,            │              │
│                               │ 'white_mean': 230.0,          │              │
│                               │ 'white_share': 0.7,           │              │
│                               │ 'blur_percentile': 2.0}       │              │
│ classify.target               │                               │ default      │
│ classify.leave                │ []                            │ default      │
│ classify.timezone             │                               │ default      │
│ classify.layout               │ {year}/{year_month}/{category │ default      │
│                               │ }                             │              │
│ classify.unsure_layout        │                               │ default      │
│ classify.manual_layout        │                               │ default      │
│ classify.undated_layout       │                               │ default      │
│ classify.received_layout      │                               │ default      │
│ classify.session_gap_hours    │ 6.0                           │ default      │
│ classify.merge_gap_hours      │ 18.0                          │ default      │
│ classify.min_event_size       │ 5                             │ default      │
│ classify.event_year           │ start                         │ default      │
│ classify.sure                 │ 80                            │ default      │
│ classify.unsure               │ 50                            │ default      │
│ classify.scores               │ {'existing-folder': 90,       │ default      │
│                               │ 'person-folder': 85,          │              │
│                               │ 'event-neighbour': 70,        │              │
│                               │ 'same-moment': 70,            │              │
│                               │ 'calendar': 85, 'date-range': │              │
│                               │ 95, 'kind': 85, 'path': 90,   │              │
│                               │ 'camera': 90,                 │              │
│                               │ 'other-category': 85,         │              │
│                               │ 'subject': 85, 'person': 85,  │              │
│                               │ 'place': 90,                  │              │
│                               │ 'place-neighbour': 70,        │              │
│                               │ 'trip': 90, 'trip-neighbour': │              │
│                               │ 70, 'folder-town': 60,        │              │
│                               │ 'date-only': 90, 'no-signal': │              │
│                               │ 0}                            │              │
│ classify.name_dates           │ ['(?:IMG|VID|PXL|MVIMG)?[_-]? │ default      │
│                               │ (?P<y>\\d{4})(?P<m>\\d{2})(?P │              │
│                               │ <d>\\d{2})[_-](?P<H>\\d{2})(? │              │
│                               │ P<M>\\d{2})(?P<S>\\d{2}).*',  │              │
│                               │ '(?:IMG|VID|AUD)-(?P<y>\\d{4} │              │
│                               │ )(?P<m>\\d{2})(?P<d>\\d{2})-W │              │
│                               │ A\\d+',                       │              │
│                               │ '(?:Screenshot|Capture)[      │              │
│                               │ _-]*(?P<y>\\d{4})-?(?P<m>\\d{ │              │
│                               │ 2})-?(?P<d>\\d{2}).*',        │              │
│                               │ '(?P<y>\\d{4})-(?P<m>\\d{2})- │              │
│                               │ (?P<d>\\d{2})[                │              │
│                               │ _](?P<H>\\d{2})(?P<M>\\d{2})[ │              │
│                               │ ._](?P<S>\\d{2}).*']          │              │
│ classify.generic_folders      │ ['(My |Mes                    │ default      │
│                               │ )?(Photos|Pictures|Images|Vid │              │
│                               │ eos|Vidéos|Mes images)',      │              │
│                               │ '(Family|Famille|Photos de    │              │
│                               │ famille|Family photos)']      │              │
│ classify.rules                │ [{'name': 'Films and series', │ default      │
│                               │ 'match': 'kind', 'category':  │              │
│                               │ '', 'dates': '', 'pattern':   │              │
│                               │ '', 'kind': 'download',       │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name':       │              │
│                               │ 'Existing folders', 'match':  │              │
│                               │ 'existing_folder',            │              │
│                               │ 'category': '', 'dates': '',  │              │
│                               │ 'pattern': '', 'kind': None,  │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name':       │              │
│                               │ 'Screenshots and documents',  │              │
│                               │ 'match': 'kind', 'category':  │              │
│                               │ '', 'dates': '', 'pattern':   │              │
│                               │ '', 'kind': 'screenshot',     │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name':       │              │
│                               │ 'Event neighbours', 'match':  │              │
│                               │ 'event_neighbour',            │              │
│                               │ 'category': '', 'dates': '',  │              │
│                               │ 'pattern': '', 'kind': None,  │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name': 'Same │              │
│                               │ moment', 'match':             │              │
│                               │ 'same_moment', 'category':    │              │
│                               │ '', 'dates': '', 'pattern':   │              │
│                               │ '', 'kind': None,             │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name':       │              │
│                               │ 'Christmas', 'match':         │              │
│                               │ 'calendar', 'category':       │              │
│                               │ 'Christmas', 'dates':         │              │
│                               │ '12-24..12-26', 'pattern':    │              │
│                               │ '', 'kind': None,             │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name': 'New  │              │
│                               │ Year', 'match': 'calendar',   │              │
│                               │ 'category': 'New Year',       │              │
│                               │ 'dates': '12-31..01-01',      │              │
│                               │ 'pattern': '', 'kind': None,  │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}]                │              │
│ classify.ai                   │ {'url':                       │ default      │
│                               │ 'http://host.docker.internal: │              │
│                               │ 11434', 'model': '',          │              │
│                               │ 'map_model': '',              │              │
│                               │ 'samples_per_event': 3,       │              │
│                               │ 'min_edge': 512,              │              │
│                               │ 'image_edge': 768,            │              │
│                               │ 'concurrency': 1,             │              │
│                               │ 'timeout_seconds': 180.0,     │              │
│                               │ 'retries': 2, 'batch_size':   │              │
│                               │ 20, 'confirm_above': 200,     │              │
│                               │ 'seconds_per_photo': 4.5}     │              │
│ classify.places               │ []                            │ default      │
│ classify.place_photos         │ []                            │ default      │
│ classify.clocks               │ []                            │ default      │
│ classify.trip_min_km          │ 100.0                         │ default      │
│ classify.trip_merge_gap_hours │ 48.0                          │ default      │
│ classify.trip_merge_max_km    │ 120.0                         │ default      │
│ classify.town_names           │ {}                            │ default      │
│ classify.folder_town_min_popu │ 5000                          │ default      │
│ lation                        │                               │              │
│ classify.folder_town_ignore   │ []                            │ default      │
│ classify.person_folders       │ []                            │ default      │
│ sort.confirm                  │ True                          │ default      │
│ sort.junk_files               │ ['Thumbs.db', 'desktop.ini',  │ default      │
│                               │ '.DS_Store']                  │              │
│ inventory.blurry_below        │ 100.0                         │ default      │
│ inventory.small_below         │ 1000                          │ default      │
│ inventory.dark_below          │ 50.0                          │ default      │
│ inventory.bright_above        │ 205.0                         │ default      │
│ inventory.clipped_above       │ 0.25                          │ default      │
│ cache.previews_max_gb         │ 2.0                           │ default      │
│ places.tiles                  │ https://tile.openstreetmap.or │ default      │
│                               │ g/{z}/{x}/{y}.png             │              │
│ places.attribution            │ © OpenStreetMap contributors  │ default      │
│ places.nominatim_url          │ https://nominatim.openstreetm │ default      │
│                               │ ap.org                        │              │
│ places.folders                │ []                            │ default      │
│ places.ignored                │ []                            │ default      │
│ places.town_hint_km           │ 10.0                          │ default      │
│ places.reverse_lookup         │ ask                           │ default      │
│ album.root                    │                               │ default      │
│ tags.language                 │                               │ default      │
│ tags.stop_words               │ ['sol', 'mur', 'murs',        │ default      │
│                               │ 'intérieur', 'extérieur',     │              │
│                               │ 'plafond', 'photo', 'image',  │              │
│                               │ 'personne', 'personnes',      │              │
│                               │ 'chose', 'objet', 'fond',     │              │
│                               │ 'scène', 'vue', 'floor',      │              │
│                               │ 'wall', 'indoor', 'indoors',  │              │
│                               │ 'outdoor', 'outdoors',        │              │
│                               │ 'ceiling', 'picture',         │              │
│                               │ 'person', 'people', 'thing',  │              │
│                               │ 'object', 'background',       │              │
│                               │ 'scene', 'view', 'photo       │              │
│                               │ floue', 'flou',               │              │
│                               │ 'photographie', 'ambiance',   │              │
│                               │ 'adulte', 'blurry photo',     │              │
│                               │ 'photograph', 'blur',         │              │
│                               │ 'adult']                      │              │
│ tags.synonyms                 │ {}                            │ default      │
│ tags.town_km                  │ 20.0                          │ default      │
│ tags.xmp_sources              │ ['vision', 'place', 'hand']   │ default      │
│ tags.xmp_folder_gps           │ False                         │ default      │
│ tags.meaning                  │ False                         │ default      │
│ tags.hand                     │ []                            │ default      │
│ tags.meaning_threads          │ 4                             │ default      │
│ tags.meaning_results          │ 200                           │ default      │
│ people.similarity             │ 0.363                         │ default      │
│ people.min_face               │ 40                            │ default      │
│ people.min_sharpness          │ 30.0                          │ default      │
│ people.with_audit             │ False                         │ default      │
│ people.videos                 │ False                         │ default      │
│ people.ignored                │ 0 faces                       │ default      │
│ people.ignored_file           │                               │ default      │
│ people.person                 │                               │ default      │
│ people.unguessed              │                               │ default      │
│ push.keep_removed_days        │ 90                            │ default      │
│ push.stop_above_percent       │ 20                            │ default      │
│ push.threads                  │ 8                             │ default      │
│ slideshow.screen_px           │ 1920                          │ default      │
│ slideshow.interval_seconds    │ 8                             │ default      │
│ slideshow.avoid               │ []                            │ default      │
│ share.long_side_px            │ 2048                          │ default      │
│ share.quality                 │ 85                            │ default      │
│ share.keep_gps                │ False                         │ default      │
│ shrink.codecs                 │ ['mjpeg', 'dvvideo', 'mpeg4', │ default      │
│                               │ 'msmpeg4v1', 'msmpeg4v2',     │              │
│                               │ 'msmpeg4v3', 'wmv1', 'wmv2',  │              │
│                               │ 'wmv3', 'mpeg1video',         │              │
│                               │ 'mpeg2video', 'h263']         │              │
│ shrink.bits_per_pixel         │ 0.5                           │ default      │
│ shrink.min_gain_percent       │ 30                            │ default      │
│ shrink.same_crf               │ 23                            │ default      │
│ shrink.lighter_crf            │ 23                            │ default      │
│ shrink.lighter_lines          │ 720                           │ default      │
│ shrink.preset                 │ medium                        │ default      │
│ shrink.threads                │ 0                             │ default      │
│ shrink.try_count              │ 10                            │ default      │
│ imports.then                  │ ['audit', 'copies', 'bursts', │ default      │
│                               │ 'tags', 'places']             │              │
│ routine.steps                 │ ['audit', 'copies',           │ default      │
│                               │ 'reports', 'reread']          │              │
│ routine.reread_gb             │ 20.0                          │ default      │
│ home.favorites                │ []                            │ default      │
│ home.tiles                    │ []                            │ default      │
│ home.family_title             │                               │ default      │
└───────────────────────────────┴───────────────────────────────┴──────────────┘

Extension categories (--ext)
┏━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ Category ┃ Extensions                                             ┃ Origin   ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ photo    │ avif, bmp, gif, heic, heif, jpe, jpeg, jpg, mpo, png,  │ built-in │
│          │ tif, tiff, webp                                        │          │
│ raw      │ arw, cr2, cr3, dng, nef, orf, pef, raf, rw2, srw       │ built-in │
│ video    │ 3g2, 3gp, avi, flv, m2ts, m4v, mkv, mov, mp4, mpeg,    │ built-in │
│          │ mpg, mts, ts, webm, wmv                                │          │
│ media    │ 3g2, 3gp, arw, avi, avif, bmp, cr2, cr3, dng, flv,     │ built-in │
│          │ gif, heic, heif, jpe, jpeg, jpg, m2ts, m4v, mkv, mov,  │          │
│          │ mp4, mpeg, mpg, mpo, mts, nef, orf, pef, png, raf,     │          │
│          │ rw2, srw, tif, tiff, ts, webm, webp, wmv               │          │
└──────────┴────────────────────────────────────────────────────────┴──────────┘

Mount points
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┓
┃ Mount            ┃ Folder on your computer ┃ State     ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━┩
│ /data/c/Photos   │ C:\Photos               │ read-only │
│ /data/d/Old disk │ D:\Old disk             │ read-only │
│ /config          │ —                       │ mounted   │
│ /journal         │ —                       │ mounted   │
│ /quarantine      │ —                       │ mounted   │
│ /reports         │ —                       │ mounted   │
│ /cache           │ —                       │ mounted   │
└──────────────────┴─────────────────────────┴───────────┘

💡 Edit /config/config.toml to change these settings; command-line options win.
```

</details>

## The three settings most people change

Find these lines in the file, change their values, save:

```toml
[general]
locale = "fr"                 # the language of the tool: en | fr
timezone = "Europe/Brussels"  # your time zone; empty: UTC, one or two hours off

[folders]
preferred = ['C:\Photos\Family']  # the folders whose copies are kept first
```

- **`locale`**: `"fr"` for French, `"en"` for English.
- **`timezone`**: your zone, such as `Europe/Paris` or `America/Montreal`, so that the reports
  are named and dated in your local time.
- **`preferred`**: the folders that keep their copies ([step 5](05-choose-the-kept-copy.md));
  Windows paths between **single quotes**.

The next runs read the file as long as `-v …:/config` is in the command (`mh` adds it for you).
Everything else can wait: the rest of this page explains the other settings.

## Every setting is explained in the file

For instance, the start of the file:

<!-- capture: config.toml|[general]|color =  -->
```toml
[general]
# Interface language: "en" or "fr".
# CLI: --locale
locale = "en"

# Your time zone, for the dates and the names of reports and runs, e.g.
# "Europe/Brussels" or "America/Montreal" (list:
# https://en.wikipedia.org/wiki/List_of_tz_database_time_zones). Empty: UTC, as Docker
# does not know yours.
timezone = ""

# How much to log: "error", "warning", "info", "verbose" (info and every tip, not only
# the best two) or "debug".
# CLI: --verbosity
verbosity = "info"

# ANSI colours: "auto", "always" or "never".
# CLI: --color
color = "auto"
```

The file is never overwritten; delete it to get a fresh one.

> 💡 Its comments are written in the language of that first run, and that language is saved in
> it: created with `cavo789/media-hygiene --locale fr config`, the file is commented in French and
> holds `locale = "fr"`, so the next runs speak French without `--locale`.

## Fill it in

The settings of steps 5 and 6, in the file. Write Windows paths between **single quotes**:

```toml
[general]
locale = "en"          # en | fr
timezone = "Europe/Brussels"  # your time zone; empty: UTC

[folders]
preferred = ['C:\Photos\Old phone', 'C:\Photos\Family']
protected = []
excluded = []
backups = ['D:\backup']

[scan]
excluded_names = []    # folder names skipped on every disk, e.g. ["Thumbnails", ".Trash-*"]
extensions = []        # e.g. ["photo", "mp4"]; empty: every photo, RAW and video

[scan.categories]      # your own categories for --ext
phone = ["heic", "jpg", "mov", "mp4"]

[clean]
confirm = true         # clean asks before doing anything

[sort]
confirm = true         # sort asks before moving anything
junk_files = ["Thumbs.db", "desktop.ini", ".DS_Store"]  # do not keep a folder alive
```

- **`timezone`**: your time zone, for the times shown and the names of the reports and runs.
  Docker does not know it: empty, everything is in UTC (the audit reminds you). Its name comes from
  [this list](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones), e.g.
  `Europe/Paris`, `America/Montreal`. `-e TZ=Europe/Brussels` in `docker run` works too. With
  `mh`, nothing to set: it asks Windows for your zone at each run; this setting wins over it.
- **`preferred`**: their copies are kept first, in this order (`--prefer`).
- **`protected`**: never modified, and their files are always the copies kept (`--protect`).
- **`excluded`**: never analysed, not even read (`--exclude`).
- **`backups`**: a backup or an old disk, read and compared, never changed: the audit says what
  it lacks and what only it holds (`--backup`,
  [step 5](05-choose-the-kept-copy.md#compare-a-backup-or-an-old-disk)).
- **`excluded_names`**: folder names never analysed, wherever they are; globs such as `.Trash-*`,
  case ignored, added to the system folders always skipped (`--exclude-name`,
  [step 5](05-choose-the-kept-copy.md#skip-a-folder-name-on-every-disk)). Globs, not the regular
  expressions of `[keep]` below: `$RECYCLE.BIN` as a regular expression never matches.
- **`extensions`**: only these categories or file types (`--ext`).
- **`[scan.categories]`**: your names for lists of extensions, next to the built-in categories
  `photo`, `raw`, `video` and `media` ([step 6](06-file-types.md#your-own-categories)).
- **`read_whole_mb`** (128, not written in the example): a photo or RAW file up to this size is
  read only once, for its check and its fingerprint. Each worker holds one such file at a time:
  with 16 workers, up to 2 GB at worst. Raise it for big scans when memory allows, lower it if
  Docker Desktop has little (*Settings > Resources*); `0` reads each file twice.
- **`companions`** (not written in the example): the names and extensions that follow photos
  (`.xmp`, `.json`, `Thumbs.db`…), never counted as intruder files
  ([step 6](06-file-types.md#files-that-are-not-photos-or-videos)).
- **`workers`** (4, in `[clean]`, not written in the example): how many files `clean`, `undo`
  and `sort` handle at once. Four readers read a Windows folder about 4 times faster than one; lower it to
  `1` for a slow USB hard disk, whose head seeks back and forth between the readers.
- **`quarantine_headroom_gb`** (1, in `[clean]`): what a `clean` copying files to the quarantine of
  another drive leaves free there, in GB; it refuses before moving anything when that space would
  be missing. `0` keeps no margin; raise it if your `C:` must keep more room.
- **`returned`** (true, in `[clean]`): the photos and videos you set aside by a choice that come
  back (a phone backup) are recognised by the audit and set aside again by `clean`
  ([step 9](09-undo-history-purge.md#what-you-set-aside-stays-set-aside)). `false` never looks.

Why single quotes? In double quotes, TOML turns the `\b` of `"D:\backup"` into a control
character; the tool refuses such a path rather than ignoring it.

Two advanced lists, `generated_names` and `generic_folders` (in `[keep]`), hold the regular
expressions of rules 5 and 6 of [the keep rules](05-choose-the-kept-copy.md#how-the-tool-chooses):
file names cameras and apps generate, folder names devices create. Leave them commented to use
the built-in lists; an empty list `[]` disables the rule.

## Use it

`mh` mounts the folder for every command, so the tool reads the file each time. Without `mh`,
add the same `-v …:/config` to every command:

```powershell
mh audit
```

<details>
<summary>Without <code>mh</code>: the full command</summary>

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v "D:\Old disk:/data/d/Old disk:ro" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\reports:/reports" `
  -v "$HOME\media-hygiene\config:/config" `
  cavo789/media-hygiene audit
```

</details>

## Check what the tool uses: `config`

`config` shows every setting, where it comes from, and the state of each mount point: `mh config`
(without `mh`, the same `-v` options as your audit, with `config` instead of `audit`):

<details>
<summary>What <code>config</code> prints: every setting, then every mount point</summary>

<!-- capture: config.txt -->
```text
Effective settings
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┓
┃ Setting                       ┃ Value                         ┃ Origin       ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━┩
│ general.locale                │ en                            │ command line │
│ general.timezone              │                               │ config.toml  │
│ general.verbosity             │ info                          │ config.toml  │
│ general.color                 │ never                         │ command line │
│ general.check_updates         │ True                          │ config.toml  │
│ folders.preferred             │ []                            │ config.toml  │
│ folders.protected             │ []                            │ config.toml  │
│ folders.excluded              │ []                            │ config.toml  │
│ folders.backups               │ []                            │ config.toml  │
│ scan.categories               │ {}                            │ config.toml  │
│ scan.extensions               │ []                            │ config.toml  │
│ scan.excluded_names           │ []                            │ config.toml  │
│ (always skipped)              │ ['media-hygiene',             │ built-in     │
│                               │ '$recycle.bin', 'system       │              │
│                               │ volume information',          │              │
│                               │ '@eadir', '#recycle',         │              │
│                               │ '@recycle', '.@__thumb',      │              │
│                               │ '.trash', '.trash-*',         │              │
│                               │ '.trashes', '.thumbnails']    │              │
│ scan.full_check_days          │ 7                             │ config.toml  │
│ scan.read_whole_mb            │ 128                           │ config.toml  │
│ scan.companions               │ ['.xmp', '.aae', '.thm',      │ config.toml  │
│                               │ '.json', 'thumbs.db',         │              │
│                               │ 'desktop.ini', '.ds_store',   │              │
│                               │ '.picasa.ini', 'picasa.ini',  │              │
│                               │ '.nomedia', '.lrv', '.srt']   │              │
│ keep.generated_names          │ ['_?(IMG|VID|MVI|MOV|SAM|DSC[ │ default      │
│                               │ NF]?|_DSC|PICT|CIMG)[_-]?\\d+ │              │
│                               │ ',                            │              │
│                               │ '(IMG|VID)[_-]\\d{8}[_-]\\d{6 │              │
│                               │ }([_-]\\d+)?',                │              │
│                               │ '(IMG|VID|AUD)-\\d{8}-WA\\d+' │              │
│                               │ , '_?MG_\\d+', 'P\\d{7}',     │              │
│                               │ 'PXL_\\d{8}_\\d+.*',          │              │
│                               │ '\\d{8}_\\d{6}(_\\d+)?',      │              │
│                               │ '\\d{4}-\\d{2}-\\d{2}         │              │
│                               │ \\d{2}\\.\\d{2}\\.\\d{2}(-\\d │              │
│                               │ +)?',                         │              │
│                               │ '(GOPR|G[HX]\\d{2})\\d{4}',   │              │
│                               │ 'DJI_\\d+',                   │              │
│                               │ '(FB_IMG|received|Snapchat)[_ │              │
│                               │ -]\\d+', '(Screenshot|Screen  │              │
│                               │ Shot|Capture d.écran)([       │              │
│                               │ _-].*)?', 'image\\d*',        │              │
│                               │ '[0-9a-f]{8}(-[0-9a-f]{4}){3} │              │
│                               │ -[0-9a-f]{12}',               │              │
│                               │ '[0-9a-f]{16,}', '\\d{1,6}']  │              │
│ keep.generic_folders          │ ['DCIM',                      │ default      │
│                               │ '\\d{3}[A-Z0-9_]{5}',         │              │
│                               │ 'Camera( Roll| Uploads)?',    │              │
│                               │ 'WhatsApp (Images|Video)',    │              │
│                               │ 'Sent',                       │              │
│                               │ 'Downloads?|Téléchargements', │              │
│                               │ 'Screenshots|Captures         │              │
│                               │ d.écran', '(New               │              │
│                               │ folder|Nouveau dossier)(      │              │
│                               │ \\(\\d+\\))?',                │              │
│                               │ 'Import(s|ed)?|Temp|tmp',     │              │
│                               │ 'Photos from \\d{4}',         │              │
│                               │ '(?P<year>(?:19|20)\\d{2})',  │              │
│                               │ '(?P<year>(?:19|20)\\d{2})[-_ │              │
│                               │ . ](?P<month>\\d{1,2})',      │              │
│                               │ '(?P<month_name>janvier|janua │              │
│                               │ ry|januari|jan|février|fevrie │              │
│                               │ r|february|februari|feb|fév|f │              │
│                               │ ev|mars|march|maart|mar|avril │              │
│                               │ |april|apr|avr|mai|may|mei|ju │              │
│                               │ in|june|juni|jun|juillet|july │              │
│                               │ |juli|jul|juil|août|aout|augu │              │
│                               │ st|augustus|aug|septembre|sep │              │
│                               │ tember|sep|sept|octobre|octob │              │
│                               │ er|oktober|oct|okt|novembre|n │              │
│                               │ ovember|nov|décembre|decembre │              │
│                               │ |december|dec|déc)\\.?[       │              │
│                               │ _-]*(?P<year>(?:19|20)\\d{2}) │              │
│                               │ ',                            │              │
│                               │ '(?P<year>(?:19|20)\\d{2})[   │              │
│                               │ _-]*(?P<month_name>janvier|ja │              │
│                               │ nuary|januari|jan|février|fev │              │
│                               │ rier|february|februari|feb|fé │              │
│                               │ v|fev|mars|march|maart|mar|av │              │
│                               │ ril|april|apr|avr|mai|may|mei │              │
│                               │ |juin|june|juni|jun|juillet|j │              │
│                               │ uly|juli|jul|juil|août|aout|a │              │
│                               │ ugust|augustus|aug|septembre| │              │
│                               │ september|sep|sept|octobre|oc │              │
│                               │ tober|oktober|oct|okt|novembr │              │
│                               │ e|november|nov|décembre|decem │              │
│                               │ bre|december|dec|déc)',       │              │
│                               │ '(?P<month_name>janvier|janua │              │
│                               │ ry|januari|jan|février|fevrie │              │
│                               │ r|february|februari|feb|fév|f │              │
│                               │ ev|mars|march|maart|mar|avril │              │
│                               │ |april|apr|avr|mai|may|mei|ju │              │
│                               │ in|june|juni|jun|juillet|july │              │
│                               │ |juli|jul|juil|août|aout|augu │              │
│                               │ st|augustus|aug|septembre|sep │              │
│                               │ tember|sep|sept|octobre|octob │              │
│                               │ er|oktober|oct|okt|novembre|n │              │
│                               │ ovember|nov|décembre|decembre │              │
│                               │ |december|dec|déc)',          │              │
│                               │ '(?P<year>(?:19|20)\\d{2})-\\ │              │
│                               │ d{2}-\\d{2}(?:\\.\\.[\\d-]+)? │              │
│                               │ ']                            │              │
│ clean.confirm                 │ True                          │ config.toml  │
│ clean.returned                │ True                          │ config.toml  │
│ clean.purge_hint_days         │ 30                            │ config.toml  │
│ clean.workers                 │ 4                             │ config.toml  │
│ clean.quarantine_headroom_gb  │ 1.0                           │ config.toml  │
│ review.propose_aside_below    │ 0.35                          │ config.toml  │
│ review.identical_below        │ 6                             │ config.toml  │
│ review.brightness_gap         │ 60.0                          │ config.toml  │
│ review.clipped_gap            │ 0.25                          │ config.toml  │
│ review.port                   │ 8088                          │ config.toml  │
│ review.lan                    │ True                          │ config.toml  │
│ review.lan_phone_originals    │ False                         │ config.toml  │
│ review.unwanted               │ {'tiny_megapixels': 0.16,     │ config.toml  │
│                               │ 'screenshots': True,          │              │
│                               │ 'dark_mean': 25.0,            │              │
│                               │ 'dark_share': 0.7,            │              │
│                               │ 'white_mean': 230.0,          │              │
│                               │ 'white_share': 0.7,           │              │
│                               │ 'blur_percentile': 2.0}       │              │
│ classify.target               │                               │ config.toml  │
│ classify.leave                │ []                            │ config.toml  │
│ classify.timezone             │                               │ config.toml  │
│ classify.layout               │ {year}/{year_month}/{category │ config.toml  │
│                               │ }                             │              │
│ classify.unsure_layout        │                               │ config.toml  │
│ classify.manual_layout        │                               │ config.toml  │
│ classify.undated_layout       │                               │ config.toml  │
│ classify.received_layout      │                               │ config.toml  │
│ classify.session_gap_hours    │ 6.0                           │ default      │
│ classify.merge_gap_hours      │ 18.0                          │ config.toml  │
│ classify.min_event_size       │ 5                             │ config.toml  │
│ classify.event_year           │ start                         │ default      │
│ classify.sure                 │ 80                            │ config.toml  │
│ classify.unsure               │ 50                            │ config.toml  │
│ classify.scores               │ {'existing-folder': 90,       │ default      │
│                               │ 'person-folder': 85,          │              │
│                               │ 'event-neighbour': 70,        │              │
│                               │ 'same-moment': 70,            │              │
│                               │ 'calendar': 85, 'date-range': │              │
│                               │ 95, 'kind': 85, 'path': 90,   │              │
│                               │ 'camera': 90,                 │              │
│                               │ 'other-category': 85,         │              │
│                               │ 'subject': 85, 'person': 85,  │              │
│                               │ 'place': 90,                  │              │
│                               │ 'place-neighbour': 70,        │              │
│                               │ 'trip': 90, 'trip-neighbour': │              │
│                               │ 70, 'folder-town': 60,        │              │
│                               │ 'date-only': 90, 'no-signal': │              │
│                               │ 0}                            │              │
│ classify.name_dates           │ ['(?:IMG|VID|PXL|MVIMG)?[_-]? │ default      │
│                               │ (?P<y>\\d{4})(?P<m>\\d{2})(?P │              │
│                               │ <d>\\d{2})[_-](?P<H>\\d{2})(? │              │
│                               │ P<M>\\d{2})(?P<S>\\d{2}).*',  │              │
│                               │ '(?:IMG|VID|AUD)-(?P<y>\\d{4} │              │
│                               │ )(?P<m>\\d{2})(?P<d>\\d{2})-W │              │
│                               │ A\\d+',                       │              │
│                               │ '(?:Screenshot|Capture)[      │              │
│                               │ _-]*(?P<y>\\d{4})-?(?P<m>\\d{ │              │
│                               │ 2})-?(?P<d>\\d{2}).*',        │              │
│                               │ '(?P<y>\\d{4})-(?P<m>\\d{2})- │              │
│                               │ (?P<d>\\d{2})[                │              │
│                               │ _](?P<H>\\d{2})(?P<M>\\d{2})[ │              │
│                               │ ._](?P<S>\\d{2}).*']          │              │
│ classify.generic_folders      │ ['(My |Mes                    │ default      │
│                               │ )?(Photos|Pictures|Images|Vid │              │
│                               │ eos|Vidéos|Mes images)',      │              │
│                               │ '(Family|Famille|Photos de    │              │
│                               │ famille|Family photos)']      │              │
│ classify.rules                │ [{'name': 'Films and series', │ config.toml  │
│                               │ 'match': 'kind', 'category':  │              │
│                               │ '', 'dates': '', 'pattern':   │              │
│                               │ '', 'kind': 'download',       │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name':       │              │
│                               │ 'Existing folders', 'match':  │              │
│                               │ 'existing_folder',            │              │
│                               │ 'category': '', 'dates': '',  │              │
│                               │ 'pattern': '', 'kind': None,  │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name':       │              │
│                               │ 'Screenshots and documents',  │              │
│                               │ 'match': 'kind', 'category':  │              │
│                               │ '', 'dates': '', 'pattern':   │              │
│                               │ '', 'kind': 'screenshot',     │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name':       │              │
│                               │ 'Event neighbours', 'match':  │              │
│                               │ 'event_neighbour',            │              │
│                               │ 'category': '', 'dates': '',  │              │
│                               │ 'pattern': '', 'kind': None,  │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name': 'Same │              │
│                               │ moment', 'match':             │              │
│                               │ 'same_moment', 'category':    │              │
│                               │ '', 'dates': '', 'pattern':   │              │
│                               │ '', 'kind': None,             │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name':       │              │
│                               │ 'Christmas', 'match':         │              │
│                               │ 'calendar', 'category':       │              │
│                               │ 'Christmas', 'dates':         │              │
│                               │ '12-24..12-26', 'pattern':    │              │
│                               │ '', 'kind': None,             │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}, {'name': 'New  │              │
│                               │ Year', 'match': 'calendar',   │              │
│                               │ 'category': 'New Year',       │              │
│                               │ 'dates': '12-31..01-01',      │              │
│                               │ 'pattern': '', 'kind': None,  │              │
│                               │ 'categories': [],             │              │
│                               │ 'per_photo': False, 'names':  │              │
│                               │ [], 'all': False,             │              │
│                               │ 'min_share': None, 'devices': │              │
│                               │ [], 'file': '', 'score':      │              │
│                               │ None, 'keep_folders': False,  │              │
│                               │ 'layout': ''}]                │              │
│ classify.ai                   │ {'url':                       │ config.toml  │
│                               │ 'http://host.docker.internal: │              │
│                               │ 11434', 'model': '',          │              │
│                               │ 'map_model': '',              │              │
│                               │ 'samples_per_event': 3,       │              │
│                               │ 'min_edge': 512,              │              │
│                               │ 'image_edge': 768,            │              │
│                               │ 'concurrency': 1,             │              │
│                               │ 'timeout_seconds': 180.0,     │              │
│                               │ 'retries': 2, 'batch_size':   │              │
│                               │ 20, 'confirm_above': 200,     │              │
│                               │ 'seconds_per_photo': 4.5}     │              │
│ classify.places               │ []                            │ default      │
│ classify.place_photos         │ []                            │ default      │
│ classify.clocks               │ []                            │ default      │
│ classify.trip_min_km          │ 100.0                         │ config.toml  │
│ classify.trip_merge_gap_hours │ 48.0                          │ config.toml  │
│ classify.trip_merge_max_km    │ 120.0                         │ config.toml  │
│ classify.town_names           │ {}                            │ default      │
│ classify.folder_town_min_popu │ 5000                          │ config.toml  │
│ lation                        │                               │              │
│ classify.folder_town_ignore   │ []                            │ config.toml  │
│ classify.person_folders       │ []                            │ config.toml  │
│ sort.confirm                  │ True                          │ config.toml  │
│ sort.junk_files               │ ['Thumbs.db', 'desktop.ini',  │ config.toml  │
│                               │ '.DS_Store']                  │              │
│ inventory.blurry_below        │ 100.0                         │ config.toml  │
│ inventory.small_below         │ 1000                          │ config.toml  │
│ inventory.dark_below          │ 50.0                          │ config.toml  │
│ inventory.bright_above        │ 205.0                         │ config.toml  │
│ inventory.clipped_above       │ 0.25                          │ config.toml  │
│ cache.previews_max_gb         │ 2.0                           │ config.toml  │
│ places.tiles                  │ https://tile.openstreetmap.or │ config.toml  │
│                               │ g/{z}/{x}/{y}.png             │              │
│ places.attribution            │ © OpenStreetMap contributors  │ config.toml  │
│ places.nominatim_url          │ https://nominatim.openstreetm │ config.toml  │
│                               │ ap.org                        │              │
│ places.folders                │ []                            │ default      │
│ places.ignored                │ []                            │ default      │
│ places.town_hint_km           │ 10.0                          │ config.toml  │
│ places.reverse_lookup         │ ask                           │ config.toml  │
│ album.root                    │                               │ config.toml  │
│ tags.language                 │                               │ config.toml  │
│ tags.stop_words               │ ['sol', 'mur', 'murs',        │ default      │
│                               │ 'intérieur', 'extérieur',     │              │
│                               │ 'plafond', 'photo', 'image',  │              │
│                               │ 'personne', 'personnes',      │              │
│                               │ 'chose', 'objet', 'fond',     │              │
│                               │ 'scène', 'vue', 'floor',      │              │
│                               │ 'wall', 'indoor', 'indoors',  │              │
│                               │ 'outdoor', 'outdoors',        │              │
│                               │ 'ceiling', 'picture',         │              │
│                               │ 'person', 'people', 'thing',  │              │
│                               │ 'object', 'background',       │              │
│                               │ 'scene', 'view', 'photo       │              │
│                               │ floue', 'flou',               │              │
│                               │ 'photographie', 'ambiance',   │              │
│                               │ 'adulte', 'blurry photo',     │              │
│                               │ 'photograph', 'blur',         │              │
│                               │ 'adult']                      │              │
│ tags.synonyms                 │ {}                            │ default      │
│ tags.town_km                  │ 20.0                          │ config.toml  │
│ tags.xmp_sources              │ ['vision', 'place', 'hand']   │ config.toml  │
│ tags.xmp_folder_gps           │ False                         │ config.toml  │
│ tags.meaning                  │ False                         │ config.toml  │
│ tags.hand                     │ []                            │ default      │
│ tags.meaning_threads          │ 4                             │ config.toml  │
│ tags.meaning_results          │ 200                           │ config.toml  │
│ people.similarity             │ 0.363                         │ config.toml  │
│ people.min_face               │ 40                            │ config.toml  │
│ people.min_sharpness          │ 30.0                          │ config.toml  │
│ people.with_audit             │ False                         │ config.toml  │
│ people.videos                 │ False                         │ config.toml  │
│ people.ignored                │ 0 faces                       │ default      │
│ people.ignored_file           │                               │ default      │
│ people.person                 │                               │ default      │
│ people.unguessed              │                               │ default      │
│ push.keep_removed_days        │ 90                            │ config.toml  │
│ push.stop_above_percent       │ 20                            │ config.toml  │
│ push.threads                  │ 8                             │ config.toml  │
│ slideshow.screen_px           │ 1920                          │ config.toml  │
│ slideshow.interval_seconds    │ 8                             │ config.toml  │
│ slideshow.avoid               │ []                            │ default      │
│ share.long_side_px            │ 2048                          │ config.toml  │
│ share.quality                 │ 85                            │ config.toml  │
│ share.keep_gps                │ False                         │ config.toml  │
│ shrink.codecs                 │ ['mjpeg', 'dvvideo', 'mpeg4', │ config.toml  │
│                               │ 'msmpeg4v1', 'msmpeg4v2',     │              │
│                               │ 'msmpeg4v3', 'wmv1', 'wmv2',  │              │
│                               │ 'wmv3', 'mpeg1video',         │              │
│                               │ 'mpeg2video', 'h263']         │              │
│ shrink.bits_per_pixel         │ 0.5                           │ config.toml  │
│ shrink.min_gain_percent       │ 30                            │ config.toml  │
│ shrink.same_crf               │ 23                            │ config.toml  │
│ shrink.lighter_crf            │ 23                            │ config.toml  │
│ shrink.lighter_lines          │ 720                           │ config.toml  │
│ shrink.preset                 │ medium                        │ config.toml  │
│ shrink.threads                │ 0                             │ config.toml  │
│ shrink.try_count              │ 10                            │ config.toml  │
│ imports.then                  │ ['audit', 'copies', 'bursts', │ config.toml  │
│                               │ 'tags', 'places']             │              │
│ routine.steps                 │ ['audit', 'copies',           │ config.toml  │
│                               │ 'reports', 'reread']          │              │
│ routine.reread_gb             │ 20.0                          │ config.toml  │
│ home.favorites                │ []                            │ config.toml  │
│ home.tiles                    │ []                            │ config.toml  │
│ home.family_title             │                               │ config.toml  │
└───────────────────────────────┴───────────────────────────────┴──────────────┘

Extension categories (--ext)
┏━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ Category ┃ Extensions                                             ┃ Origin   ┃
┡━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ photo    │ avif, bmp, gif, heic, heif, jpe, jpeg, jpg, mpo, png,  │ built-in │
│          │ tif, tiff, webp                                        │          │
│ raw      │ arw, cr2, cr3, dng, nef, orf, pef, raf, rw2, srw       │ built-in │
│ video    │ 3g2, 3gp, avi, flv, m2ts, m4v, mkv, mov, mp4, mpeg,    │ built-in │
│          │ mpg, mts, ts, webm, wmv                                │          │
│ media    │ 3g2, 3gp, arw, avi, avif, bmp, cr2, cr3, dng, flv,     │ built-in │
│          │ gif, heic, heif, jpe, jpeg, jpg, m2ts, m4v, mkv, mov,  │          │
│          │ mp4, mpeg, mpg, mpo, mts, nef, orf, pef, png, raf,     │          │
│          │ rw2, srw, tif, tiff, ts, webm, webp, wmv               │          │
└──────────┴────────────────────────────────────────────────────────┴──────────┘

Mount points
┏━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━┓
┃ Mount            ┃ Folder on your computer ┃ State     ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━┩
│ /data/c/Photos   │ C:\Photos               │ read-only │
│ /data/d/Old disk │ D:\Old disk             │ read-only │
│ /config          │ —                       │ mounted   │
│ /journal         │ —                       │ mounted   │
│ /quarantine      │ —                       │ mounted   │
│ /reports         │ —                       │ mounted   │
│ /cache           │ —                       │ mounted   │
└──────────────────┴─────────────────────────┴───────────┘

💡 Edit /config/config.toml to change these settings; command-line options win.
```

</details>

- **Origin** says where each value comes from: `default`, `config.toml`, `environment` or
  `command line`.
- **Folder on your computer** shows the Windows folder behind each mount; `—` for a Docker
  volume such as the cache.

## A new version: `check_updates`

```toml
[general]
check_updates = true
```

Once a day at most, the home page and `mh menu` ask Docker Hub whether a newer version of
`cavo789/media-hygiene` is published, and say so with the command,
[`mh update`](../commands/launcher.md#a-new-version-mh-update). What is sent: one request for the
image's tags, with no data about your photos; Docker Hub sees your address, as with a
`docker pull`. The answer is kept a day in `C:\Users\<you>\media-hygiene\cache`. Without a
network, nothing is shown and nothing waits. `check_updates = false`: never ask. An image you
built yourself never asks.

## After an update

A newer version can bring new settings. Your file keeps working without them, each one at its
default value. `mh config` says how many are new since the version that wrote your file, and
`mh config --upgrade` adds them to `C:\Users\<you>\media-hygiene\config\config.toml`, each with
its explanation, in your file's language: your values, comments and rules stay as they are.
`mh config --dry-run` lists them first, writing nothing. Details:
[`config --upgrade`](../commands/config.md#after-an-update---upgrade).

## Who wins?

From the strongest to the weakest: the command-line options, then the environment variables,
then `config.toml`, then the defaults. `--prefer` on the command line therefore replaces
`preferred` of the file for that run.

The environment variables are named `MEDIA_HYGIENE_<SECTION>__<KEY>` (two underscores), for
instance `-e MEDIA_HYGIENE_GENERAL__LOCALE=fr` in `docker run`; lists are written as JSON
arrays, tables as JSON objects that replace the file's whole table
(`MEDIA_HYGIENE_SCAN__CATEGORIES='{"phone": ["heic", "jpg"]}'`). Lists of tables, such as
the rules of `classify` (`[[classify.rules]]`), are read from `config.toml` only. Up to version
0.2 their prefix was `MEDIA_DEDUP_`, no longer read since version 0.4.0.

---

← [6. Only some file types](06-file-types.md) · [Documentation](../README.md) · Next: **[8. Clean](08-clean.md)** →
