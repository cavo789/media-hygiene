# 7. Le fichier de configuration

[Documentation](../README.md) › Nettoyer, étape 7 sur 15 · 🇬🇧 [English](../../en/clean/07-configuration-file.md)

Vos dossiers préférés, votre sauvegarde, votre langue : plutôt que de les taper dans
chaque commande, écrivez-les une fois dans un fichier, `config.toml`. L'outil le lit à chaque
lancement.

## Créer le fichier

L'outil ne voit que les dossiers que vous montez : il lit le fichier dans un de vos dossiers
monté sur `/config` (`mh` monte `$HOME\media-hygiene\config`). Lancez une fois la commande
`config` :

```powershell
mh config
```

<details>
<summary>Sans <code>mh</code> : la commande complète</summary>

```powershell
mkdir -Force "$HOME\media-hygiene\config"
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges -v "$HOME\media-hygiene\config:/config" cavo789/media-hygiene --locale fr config
```

</details>

Un `config.toml` commenté est apparu dans `C:\Users\<vous>\media-hygiene\config`. Ouvrez-le avec
n'importe quel éditeur de texte, le Bloc-notes convient :

```powershell
notepad "$HOME\media-hygiene\config\config.toml"
```

<details>
<summary>Ce que <code>config</code> a affiché (sa première ligne dit que le fichier a été créé, puis chaque réglage)</summary>

<!-- capture: config-first.txt|Un fichier de configuration commenté| -->
```text
💡 Un fichier de configuration commenté a été créé : /config/config.toml.
Réglages effectifs
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┓
┃ Réglage                     ┃ Valeur                     ┃ Origine           ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━┩
│ general.locale              │ fr                         │ ligne de commande │
│ general.timezone            │                            │ défaut            │
│ general.verbosity           │ info                       │ défaut            │
│ general.color               │ never                      │ ligne de commande │
│ general.check_updates       │ True                       │ défaut            │
│ folders.preferred           │ []                         │ défaut            │
│ folders.protected           │ []                         │ défaut            │
│ folders.excluded            │ []                         │ défaut            │
│ folders.backups             │ []                         │ défaut            │
│ scan.categories             │ {}                         │ défaut            │
│ scan.extensions             │ []                         │ défaut            │
│ scan.excluded_names         │ []                         │ défaut            │
│ (toujours ignorés)          │ ['media-hygiene',          │ intégrée          │
│                             │ '$recycle.bin', 'system    │                   │
│                             │ volume information',       │                   │
│                             │ '@eadir', '#recycle',      │                   │
│                             │ '@recycle', '.@__thumb',   │                   │
│                             │ '.trash', '.trash-*',      │                   │
│                             │ '.trashes', '.thumbnails'] │                   │
│ scan.full_check_days        │ 7                          │ défaut            │
│ scan.read_whole_mb          │ 128                        │ défaut            │
│ scan.companions             │ ['.xmp', '.aae', '.thm',   │ défaut            │
│                             │ '.json', 'thumbs.db',      │                   │
│                             │ 'desktop.ini',             │                   │
│                             │ '.ds_store',               │                   │
│                             │ '.picasa.ini',             │                   │
│                             │ 'picasa.ini', '.nomedia',  │                   │
│                             │ '.lrv', '.srt']            │                   │
│ keep.generated_names        │ ['_?(IMG|VID|MVI|MOV|SAM|D │ défaut            │
│                             │ SC[NF]?|_DSC|PICT|CIMG)[_- │                   │
│                             │ ]?\\d+',                   │                   │
│                             │ '(IMG|VID)[_-]\\d{8}[_-]\\ │                   │
│                             │ d{6}([_-]\\d+)?',          │                   │
│                             │ '(IMG|VID|AUD)-\\d{8}-WA\\ │                   │
│                             │ d+', '_?MG_\\d+',          │                   │
│                             │ 'P\\d{7}',                 │                   │
│                             │ 'PXL_\\d{8}_\\d+.*',       │                   │
│                             │ '\\d{8}_\\d{6}(_\\d+)?',   │                   │
│                             │ '\\d{4}-\\d{2}-\\d{2}      │                   │
│                             │ \\d{2}\\.\\d{2}\\.\\d{2}(- │                   │
│                             │ \\d+)?',                   │                   │
│                             │ '(GOPR|G[HX]\\d{2})\\d{4}' │                   │
│                             │ , 'DJI_\\d+',              │                   │
│                             │ '(FB_IMG|received|Snapchat │                   │
│                             │ )[_-]\\d+',                │                   │
│                             │ '(Screenshot|Screen        │                   │
│                             │ Shot|Capture d.écran)([    │                   │
│                             │ _-].*)?', 'image\\d*',     │                   │
│                             │ '[0-9a-f]{8}(-[0-9a-f]{4}) │                   │
│                             │ {3}-[0-9a-f]{12}',         │                   │
│                             │ '[0-9a-f]{16,}',           │                   │
│                             │ '\\d{1,6}']                │                   │
│ keep.generic_folders        │ ['DCIM',                   │ défaut            │
│                             │ '\\d{3}[A-Z0-9_]{5}',      │                   │
│                             │ 'Camera( Roll| Uploads)?', │                   │
│                             │ 'WhatsApp (Images|Video)', │                   │
│                             │ 'Sent',                    │                   │
│                             │ 'Downloads?|Téléchargement │                   │
│                             │ s', 'Screenshots|Captures  │                   │
│                             │ d.écran', '(New            │                   │
│                             │ folder|Nouveau dossier)(   │                   │
│                             │ \\(\\d+\\))?',             │                   │
│                             │ 'Import(s|ed)?|Temp|tmp',  │                   │
│                             │ 'Photos from \\d{4}',      │                   │
│                             │ '(?P<year>(?:19|20)\\d{2}) │                   │
│                             │ ',                         │                   │
│                             │ '(?P<year>(?:19|20)\\d{2}) │                   │
│                             │ [-_.                       │                   │
│                             │ ](?P<month>\\d{1,2})',     │                   │
│                             │ '(?P<month_name>janvier|ja │                   │
│                             │ nuary|januari|jan|février| │                   │
│                             │ fevrier|february|februari| │                   │
│                             │ feb|fév|fev|mars|march|maa │                   │
│                             │ rt|mar|avril|april|apr|avr │                   │
│                             │ |mai|may|mei|juin|june|jun │                   │
│                             │ i|jun|juillet|july|juli|ju │                   │
│                             │ l|juil|août|aout|august|au │                   │
│                             │ gustus|aug|septembre|septe │                   │
│                             │ mber|sep|sept|octobre|octo │                   │
│                             │ ber|oktober|oct|okt|novemb │                   │
│                             │ re|november|nov|décembre|d │                   │
│                             │ ecembre|december|dec|déc)\ │                   │
│                             │ \.?[                       │                   │
│                             │ _-]*(?P<year>(?:19|20)\\d{ │                   │
│                             │ 2})',                      │                   │
│                             │ '(?P<year>(?:19|20)\\d{2}) │                   │
│                             │ [                          │                   │
│                             │ _-]*(?P<month_name>janvier │                   │
│                             │ |january|januari|jan|févri │                   │
│                             │ er|fevrier|february|februa │                   │
│                             │ ri|feb|fév|fev|mars|march| │                   │
│                             │ maart|mar|avril|april|apr| │                   │
│                             │ avr|mai|may|mei|juin|june| │                   │
│                             │ juni|jun|juillet|july|juli │                   │
│                             │ |jul|juil|août|aout|august │                   │
│                             │ |augustus|aug|septembre|se │                   │
│                             │ ptember|sep|sept|octobre|o │                   │
│                             │ ctober|oktober|oct|okt|nov │                   │
│                             │ embre|november|nov|décembr │                   │
│                             │ e|decembre|december|dec|dé │                   │
│                             │ c)',                       │                   │
│                             │ '(?P<month_name>janvier|ja │                   │
│                             │ nuary|januari|jan|février| │                   │
│                             │ fevrier|february|februari| │                   │
│                             │ feb|fév|fev|mars|march|maa │                   │
│                             │ rt|mar|avril|april|apr|avr │                   │
│                             │ |mai|may|mei|juin|june|jun │                   │
│                             │ i|jun|juillet|july|juli|ju │                   │
│                             │ l|juil|août|aout|august|au │                   │
│                             │ gustus|aug|septembre|septe │                   │
│                             │ mber|sep|sept|octobre|octo │                   │
│                             │ ber|oktober|oct|okt|novemb │                   │
│                             │ re|november|nov|décembre|d │                   │
│                             │ ecembre|december|dec|déc)' │                   │
│                             │ ,                          │                   │
│                             │ '(?P<year>(?:19|20)\\d{2}) │                   │
│                             │ -\\d{2}-\\d{2}(?:\\.\\.[\\ │                   │
│                             │ d-]+)?']                   │                   │
│ clean.confirm               │ True                       │ défaut            │
│ clean.returned              │ True                       │ défaut            │
│ clean.purge_hint_days       │ 30                         │ défaut            │
│ clean.workers               │ 4                          │ défaut            │
│ clean.quarantine_headroom_g │ 1.0                        │ défaut            │
│ b                           │                            │                   │
│ review.propose_aside_below  │ 0.35                       │ défaut            │
│ review.identical_below      │ 6                          │ défaut            │
│ review.brightness_gap       │ 60.0                       │ défaut            │
│ review.clipped_gap          │ 0.25                       │ défaut            │
│ review.port                 │ 8088                       │ défaut            │
│ review.lan                  │ True                       │ défaut            │
│ review.lan_phone_originals  │ False                      │ défaut            │
│ review.unwanted             │ {'tiny_megapixels': 0.16,  │ défaut            │
│                             │ 'screenshots': True,       │                   │
│                             │ 'dark_mean': 25.0,         │                   │
│                             │ 'dark_share': 0.7,         │                   │
│                             │ 'white_mean': 230.0,       │                   │
│                             │ 'white_share': 0.7,        │                   │
│                             │ 'blur_percentile': 2.0}    │                   │
│ classify.target             │                            │ défaut            │
│ classify.leave              │ []                         │ défaut            │
│ classify.timezone           │                            │ défaut            │
│ classify.layout             │ {year}/{year_month}/{categ │ défaut            │
│                             │ ory}                       │                   │
│ classify.unsure_layout      │                            │ défaut            │
│ classify.manual_layout      │                            │ défaut            │
│ classify.undated_layout     │                            │ défaut            │
│ classify.received_layout    │                            │ défaut            │
│ classify.session_gap_hours  │ 6.0                        │ défaut            │
│ classify.merge_gap_hours    │ 18.0                       │ défaut            │
│ classify.min_event_size     │ 5                          │ défaut            │
│ classify.event_year         │ start                      │ défaut            │
│ classify.sure               │ 80                         │ défaut            │
│ classify.unsure             │ 50                         │ défaut            │
│ classify.scores             │ {'existing-folder': 90,    │ défaut            │
│                             │ 'person-folder': 85,       │                   │
│                             │ 'event-neighbour': 70,     │                   │
│                             │ 'same-moment': 70,         │                   │
│                             │ 'calendar': 85,            │                   │
│                             │ 'date-range': 95, 'kind':  │                   │
│                             │ 85, 'path': 90, 'camera':  │                   │
│                             │ 90, 'other-category': 85,  │                   │
│                             │ 'subject': 85, 'person':   │                   │
│                             │ 85, 'place': 90,           │                   │
│                             │ 'place-neighbour': 70,     │                   │
│                             │ 'trip': 90,                │                   │
│                             │ 'trip-neighbour': 70,      │                   │
│                             │ 'folder-town': 60,         │                   │
│                             │ 'date-only': 90,           │                   │
│                             │ 'no-signal': 0}            │                   │
│ classify.name_dates         │ ['(?:IMG|VID|PXL|MVIMG)?[_ │ défaut            │
│                             │ -]?(?P<y>\\d{4})(?P<m>\\d{ │                   │
│                             │ 2})(?P<d>\\d{2})[_-](?P<H> │                   │
│                             │ \\d{2})(?P<M>\\d{2})(?P<S> │                   │
│                             │ \\d{2}).*',                │                   │
│                             │ '(?:IMG|VID|AUD)-(?P<y>\\d │                   │
│                             │ {4})(?P<m>\\d{2})(?P<d>\\d │                   │
│                             │ {2})-WA\\d+',              │                   │
│                             │ '(?:Screenshot|Capture)[   │                   │
│                             │ _-]*(?P<y>\\d{4})-?(?P<m>\ │                   │
│                             │ \d{2})-?(?P<d>\\d{2}).*',  │                   │
│                             │ '(?P<y>\\d{4})-(?P<m>\\d{2 │                   │
│                             │ })-(?P<d>\\d{2})[          │                   │
│                             │ _](?P<H>\\d{2})(?P<M>\\d{2 │                   │
│                             │ })[._](?P<S>\\d{2}).*']    │                   │
│ classify.generic_folders    │ ['(My |Mes                 │ défaut            │
│                             │ )?(Photos|Pictures|Images| │                   │
│                             │ Videos|Vidéos|Mes          │                   │
│                             │ images)',                  │                   │
│                             │ '(Family|Famille|Photos de │                   │
│                             │ famille|Family photos)']   │                   │
│ classify.rules              │ [{'name': 'Films and       │ défaut            │
│                             │ series', 'match': 'kind',  │                   │
│                             │ 'category': '', 'dates':   │                   │
│                             │ '', 'pattern': '', 'kind': │                   │
│                             │ 'download', 'categories':  │                   │
│                             │ [], 'per_photo': False,    │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Existing folders',        │                   │
│                             │ 'match':                   │                   │
│                             │ 'existing_folder',         │                   │
│                             │ 'category': '', 'dates':   │                   │
│                             │ '', 'pattern': '', 'kind': │                   │
│                             │ None, 'categories': [],    │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Screenshots and           │                   │
│                             │ documents', 'match':       │                   │
│                             │ 'kind', 'category': '',    │                   │
│                             │ 'dates': '', 'pattern':    │                   │
│                             │ '', 'kind': 'screenshot',  │                   │
│                             │ 'categories': [],          │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Event neighbours',        │                   │
│                             │ 'match':                   │                   │
│                             │ 'event_neighbour',         │                   │
│                             │ 'category': '', 'dates':   │                   │
│                             │ '', 'pattern': '', 'kind': │                   │
│                             │ None, 'categories': [],    │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Same moment', 'match':    │                   │
│                             │ 'same_moment', 'category': │                   │
│                             │ '', 'dates': '',           │                   │
│                             │ 'pattern': '', 'kind':     │                   │
│                             │ None, 'categories': [],    │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Christmas', 'match':      │                   │
│                             │ 'calendar', 'category':    │                   │
│                             │ 'Christmas', 'dates':      │                   │
│                             │ '12-24..12-26', 'pattern': │                   │
│                             │ '', 'kind': None,          │                   │
│                             │ 'categories': [],          │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'New Year', 'match':       │                   │
│                             │ 'calendar', 'category':    │                   │
│                             │ 'New Year', 'dates':       │                   │
│                             │ '12-31..01-01', 'pattern': │                   │
│                             │ '', 'kind': None,          │                   │
│                             │ 'categories': [],          │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}]             │                   │
│ classify.ai                 │ {'url':                    │ défaut            │
│                             │ 'http://host.docker.intern │                   │
│                             │ al:11434', 'model': '',    │                   │
│                             │ 'map_model': '',           │                   │
│                             │ 'samples_per_event': 3,    │                   │
│                             │ 'min_edge': 512,           │                   │
│                             │ 'image_edge': 768,         │                   │
│                             │ 'concurrency': 1,          │                   │
│                             │ 'timeout_seconds': 180.0,  │                   │
│                             │ 'retries': 2,              │                   │
│                             │ 'batch_size': 20,          │                   │
│                             │ 'confirm_above': 200,      │                   │
│                             │ 'seconds_per_photo': 4.5}  │                   │
│ classify.places             │ []                         │ défaut            │
│ classify.place_photos       │ []                         │ défaut            │
│ classify.clocks             │ []                         │ défaut            │
│ classify.trip_min_km        │ 100.0                      │ défaut            │
│ classify.trip_merge_gap_hou │ 48.0                       │ défaut            │
│ rs                          │                            │                   │
│ classify.trip_merge_max_km  │ 120.0                      │ défaut            │
│ classify.town_names         │ {}                         │ défaut            │
│ classify.folder_town_min_po │ 5000                       │ défaut            │
│ pulation                    │                            │                   │
│ classify.folder_town_ignore │ []                         │ défaut            │
│ classify.person_folders     │ []                         │ défaut            │
│ sort.confirm                │ True                       │ défaut            │
│ sort.junk_files             │ ['Thumbs.db',              │ défaut            │
│                             │ 'desktop.ini',             │                   │
│                             │ '.DS_Store']               │                   │
│ inventory.blurry_below      │ 100.0                      │ défaut            │
│ inventory.small_below       │ 1000                       │ défaut            │
│ inventory.dark_below        │ 50.0                       │ défaut            │
│ inventory.bright_above      │ 205.0                      │ défaut            │
│ inventory.clipped_above     │ 0.25                       │ défaut            │
│ cache.previews_max_gb       │ 2.0                        │ défaut            │
│ places.tiles                │ https://tile.openstreetmap │ défaut            │
│                             │ .org/{z}/{x}/{y}.png       │                   │
│ places.attribution          │ © OpenStreetMap            │ défaut            │
│                             │ contributors               │                   │
│ places.nominatim_url        │ https://nominatim.openstre │ défaut            │
│                             │ etmap.org                  │                   │
│ places.folders              │ []                         │ défaut            │
│ places.ignored              │ []                         │ défaut            │
│ places.town_hint_km         │ 10.0                       │ défaut            │
│ places.reverse_lookup       │ ask                        │ défaut            │
│ album.root                  │                            │ défaut            │
│ tags.language               │                            │ défaut            │
│ tags.stop_words             │ ['sol', 'mur', 'murs',     │ défaut            │
│                             │ 'intérieur', 'extérieur',  │                   │
│                             │ 'plafond', 'photo',        │                   │
│                             │ 'image', 'personne',       │                   │
│                             │ 'personnes', 'chose',      │                   │
│                             │ 'objet', 'fond', 'scène',  │                   │
│                             │ 'vue', 'floor', 'wall',    │                   │
│                             │ 'indoor', 'indoors',       │                   │
│                             │ 'outdoor', 'outdoors',     │                   │
│                             │ 'ceiling', 'picture',      │                   │
│                             │ 'person', 'people',        │                   │
│                             │ 'thing', 'object',         │                   │
│                             │ 'background', 'scene',     │                   │
│                             │ 'view', 'photo floue',     │                   │
│                             │ 'flou', 'photographie',    │                   │
│                             │ 'ambiance', 'adulte',      │                   │
│                             │ 'blurry photo',            │                   │
│                             │ 'photograph', 'blur',      │                   │
│                             │ 'adult']                   │                   │
│ tags.synonyms               │ {}                         │ défaut            │
│ tags.town_km                │ 20.0                       │ défaut            │
│ tags.xmp_sources            │ ['vision', 'place',        │ défaut            │
│                             │ 'hand']                    │                   │
│ tags.xmp_folder_gps         │ False                      │ défaut            │
│ tags.meaning                │ False                      │ défaut            │
│ tags.hand                   │ []                         │ défaut            │
│ tags.meaning_threads        │ 4                          │ défaut            │
│ tags.meaning_results        │ 200                        │ défaut            │
│ people.similarity           │ 0.363                      │ défaut            │
│ people.min_face             │ 40                         │ défaut            │
│ people.min_sharpness        │ 30.0                       │ défaut            │
│ people.with_audit           │ False                      │ défaut            │
│ people.videos               │ False                      │ défaut            │
│ people.ignored              │ 0 visages                  │ défaut            │
│ people.ignored_file         │                            │ défaut            │
│ people.person               │                            │ défaut            │
│ people.unguessed            │                            │ défaut            │
│ push.keep_removed_days      │ 90                         │ défaut            │
│ push.stop_above_percent     │ 20                         │ défaut            │
│ push.threads                │ 8                          │ défaut            │
│ slideshow.screen_px         │ 1920                       │ défaut            │
│ slideshow.interval_seconds  │ 8                          │ défaut            │
│ slideshow.avoid             │ []                         │ défaut            │
│ share.long_side_px          │ 2048                       │ défaut            │
│ share.quality               │ 85                         │ défaut            │
│ share.keep_gps              │ False                      │ défaut            │
│ shrink.codecs               │ ['mjpeg', 'dvvideo',       │ défaut            │
│                             │ 'mpeg4', 'msmpeg4v1',      │                   │
│                             │ 'msmpeg4v2', 'msmpeg4v3',  │                   │
│                             │ 'wmv1', 'wmv2', 'wmv3',    │                   │
│                             │ 'mpeg1video',              │                   │
│                             │ 'mpeg2video', 'h263']      │                   │
│ shrink.bits_per_pixel       │ 0.5                        │ défaut            │
│ shrink.min_gain_percent     │ 30                         │ défaut            │
│ shrink.same_crf             │ 23                         │ défaut            │
│ shrink.lighter_crf          │ 23                         │ défaut            │
│ shrink.lighter_lines        │ 720                        │ défaut            │
│ shrink.preset               │ medium                     │ défaut            │
│ shrink.threads              │ 0                          │ défaut            │
│ shrink.try_count            │ 10                         │ défaut            │
│ imports.then                │ ['audit', 'copies',        │ défaut            │
│                             │ 'bursts', 'tags',          │                   │
│                             │ 'places']                  │                   │
│ routine.steps               │ ['audit', 'copies',        │ défaut            │
│                             │ 'reports', 'reread']       │                   │
│ routine.reread_gb           │ 20.0                       │ défaut            │
│ home.favorites              │ []                         │ défaut            │
│ home.tiles                  │ []                         │ défaut            │
│ home.family_title           │                            │ défaut            │
└─────────────────────────────┴────────────────────────────┴───────────────────┘

Catégories d'extensions (--ext)
┏━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ Catégorie ┃ Extensions                                            ┃ Origine  ┃
┡━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ photo     │ avif, bmp, gif, heic, heif, jpe, jpeg, jpg, mpo, png, │ intégrée │
│           │ tif, tiff, webp                                       │          │
│ raw       │ arw, cr2, cr3, dng, nef, orf, pef, raf, rw2, srw      │ intégrée │
│ video     │ 3g2, 3gp, avi, flv, m2ts, m4v, mkv, mov, mp4, mpeg,   │ intégrée │
│           │ mpg, mts, ts, webm, wmv                               │          │
│ media     │ 3g2, 3gp, arw, avi, avif, bmp, cr2, cr3, dng, flv,    │ intégrée │
│           │ gif, heic, heif, jpe, jpeg, jpg, m2ts, m4v, mkv, mov, │          │
│           │ mp4, mpeg, mpg, mpo, mts, nef, orf, pef, png, raf,    │          │
│           │ rw2, srw, tif, tiff, ts, webm, webp, wmv              │          │
└───────────┴───────────────────────────────────────────────────────┴──────────┘

Points de montage
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┓
┃ Montage               ┃ Dossier sur votre ordinateur ┃ État          ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━┩
│ /data/c/Photos        │ C:\Photos                    │ lecture seule │
│ /data/d/Ancien disque │ D:\Ancien disque             │ lecture seule │
│ /config               │ —                            │ monté         │
│ /journal              │ —                            │ monté         │
│ /quarantine           │ —                            │ monté         │
│ /reports              │ —                            │ monté         │
│ /cache                │ —                            │ monté         │
└───────────────────────┴──────────────────────────────┴───────────────┘

💡 Modifiez /config/config.toml pour changer ces réglages ; les options de ligne
de commande l'emportent.
```

</details>

## Les trois réglages que la plupart des gens changent

Trouvez ces lignes dans le fichier, changez leurs valeurs, enregistrez :

```toml
[general]
locale = "fr"                 # la langue de l'outil : en | fr
timezone = "Europe/Brussels"  # votre fuseau horaire ; vide : UTC, une ou deux heures de décalage

[folders]
preferred = ['C:\Photos\Famille']  # les dossiers dont les copies sont gardées en priorité
```

- **`locale`** : `"fr"` pour le français, `"en"` pour l'anglais.
- **`timezone`** : votre fuseau, comme `Europe/Paris` ou `America/Montreal`, pour que les
  rapports soient nommés et datés à votre heure.
- **`preferred`** : les dossiers qui gardent leurs copies ([étape 5](05-choose-the-kept-copy.md)) ;
  chemins Windows entre **apostrophes**.

Les lancements suivants lisent le fichier tant que `-v …:/config` est dans la commande (`mh`
l'ajoute pour vous). Tout le reste peut attendre : la suite de cette page explique les autres
réglages.

## Chaque réglage est expliqué dans le fichier

Par exemple, le début du fichier :

<!-- capture: config.toml|[general]|color =  -->
```toml
[general]
# Langue de l'interface : "en" ou "fr".
# CLI: --locale
locale = "fr"

# Votre fuseau horaire, pour les dates et les noms des rapports et des exécutions, par
# exemple "Europe/Brussels" ou "America/Montreal" (liste :
# https://fr.wikipedia.org/wiki/Liste_des_fuseaux_horaires_IANA). Vide : UTC, car Docker
# ne connaît pas le vôtre.
timezone = ""

# Quantité de messages : "error", "warning", "info", "verbose" (info et tous les
# conseils, pas seulement les deux meilleurs) ou "debug".
# CLI: --verbosity
verbosity = "info"

# Couleurs ANSI : "auto", "always" ou "never".
# CLI: --color
color = "auto"
```

Le fichier n'est jamais écrasé ; supprimez-le pour en obtenir un neuf.

> 💡 Ses commentaires sont écrits dans la langue de ce premier lancement, et cette langue y est
> enregistrée : créé avec `--locale fr`, comme ici, le fichier est commenté en français et
> contient `locale = "fr"`. Les lancements suivants parlent donc français **sans** `--locale fr`,
> dès que ce `-v …:/config` est dans la commande.

## Le remplir

Les réglages des étapes 5 et 6, dans le fichier. Écrivez les chemins Windows entre
**apostrophes** :

```toml
[general]
locale = "fr"          # en | fr
timezone = "Europe/Brussels"  # votre fuseau horaire ; vide : UTC

[folders]
preferred = ['C:\Photos\Ancien téléphone', 'C:\Photos\Famille']
protected = []
excluded = []
backups = ['D:\sauvegarde']

[scan]
excluded_names = []    # noms de dossiers ignorés partout, p. ex. ["Thumbnails", ".Trash-*"]
extensions = []        # p. ex. ["photo", "mp4"] ; vide : photos, RAW et vidéos

[scan.categories]      # vos propres catégories pour --ext
phone = ["heic", "jpg", "mov", "mp4"]

[clean]
confirm = true         # clean demande avant de faire quoi que ce soit

[sort]
confirm = true         # sort demande avant de déplacer quoi que ce soit
junk_files = ["Thumbs.db", "desktop.ini", ".DS_Store"]  # ne gardent pas un dossier en vie
```

- **`timezone`** : votre fuseau horaire, pour les heures affichées et les noms des rapports et des
  exécutions. Docker ne le connaît pas : vide, tout est en UTC (l'audit vous le rappelle). Son nom
  vient de [cette liste](https://fr.wikipedia.org/wiki/Liste_des_fuseaux_horaires_IANA), par
  exemple `Europe/Paris`, `America/Montreal`. `-e TZ=Europe/Brussels` dans `docker run` marche
  aussi. Avec `mh`, rien à régler : il demande votre fuseau à Windows à chaque lancement ; ce
  réglage l'emporte sur lui.
- **`preferred`** : leurs copies sont gardées en priorité, dans cet ordre (`--prefer`).
- **`protected`** : jamais modifiés, et leurs fichiers sont toujours les copies gardées
  (`--protect`).
- **`excluded`** : jamais analysés, même pas lus (`--exclude`).
- **`backups`** : une sauvegarde ou un ancien disque, lu et comparé, jamais modifié : l'audit dit
  ce qui lui manque et ce que lui seul contient (`--backup`,
  [étape 5](05-choose-the-kept-copy.md#comparer-une-sauvegarde-ou-un-ancien-disque)).
- **`excluded_names`** : noms de dossiers jamais analysés, où qu'ils soient ; des motifs comme
  `.Trash-*`, sans tenir compte de la casse, ajoutés aux dossiers système toujours ignorés
  (`--exclude-name`, [étape 5](05-choose-the-kept-copy.md#ignorer-un-nom-de-dossier-sur-tous-les-disques)).
  Des motifs, pas les expressions régulières de `[keep]` plus bas : `$RECYCLE.BIN` en expression
  régulière ne correspond jamais.
- **`extensions`** : seulement ces catégories ou types de fichiers (`--ext`).
- **`[scan.categories]`** : vos noms pour des listes d'extensions, à côté des catégories
  intégrées `photo`, `raw`, `video` et `media` ([étape 6](06-file-types.md#vos-propres-catégories)).
- **`read_whole_mb`** (128, absent de l'exemple) : une photo ou un fichier RAW jusqu'à cette
  taille n'est lu qu'une fois, pour sa vérification et son empreinte. Chaque worker garde un seul
  fichier de ce genre à la fois : avec 16 workers, jusqu'à 2 Go au pire. Augmentez-le pour de
  grands scans si la mémoire le permet, diminuez-le si Docker Desktop en a peu (*Settings >
  Resources*) ; `0` lit chaque fichier deux fois.
- **`companions`** (absent de l'exemple) : les noms et extensions qui accompagnent les photos
  (`.xmp`, `.json`, `Thumbs.db`…), jamais comptés comme fichiers intrus
  ([étape 6](06-file-types.md#fichiers-qui-ne-sont-ni-des-photos-ni-des-vidéos)).
- **`workers`** (4, dans `[clean]`, absent de l'exemple) : combien de fichiers `clean`, `undo`
  et `sort` traitent à la fois. Quatre lecteurs lisent un dossier Windows environ 4 fois plus vite qu'un
  seul ; mettez `1` pour un disque dur USB lent, dont la tête fait des allers-retours entre les
  lecteurs.
- **`quarantine_headroom_gb`** (1, dans `[clean]`) : ce qu'un `clean` qui copie des fichiers dans la
  quarantaine d'un autre disque y laisse libre, en Go ; il refuse avant tout déplacement si cette
  place manquerait. `0` ne garde aucune marge ; augmentez-le si votre `C:` doit garder plus de place.
- **`returned`** (true, dans `[clean]`) : les photos et vidéos mises de côté par un choix qui
  reviennent (une sauvegarde de téléphone) sont reconnues par l'audit et remises de côté par
  `clean` ([étape 9](09-undo-history-purge.md#ce-que-vous-avez-mis-de-côté-reste-de-côté)).
  `false` ne les cherche jamais.

Pourquoi des apostrophes ? Entre guillemets, TOML lit la barre oblique inverse comme un
caractère spécial : le `\b` de `"D:\backup"` devient un caractère de contrôle (l'outil refuse
alors ce chemin au lieu de l'ignorer), et `"D:\sauvegarde"` rend même le fichier illisible.

Deux listes avancées, `generated_names` et `generic_folders` (dans `[keep]`), contiennent les
expressions régulières des règles 5 et 6 des [règles de choix](05-choose-the-kept-copy.md#comment-loutil-choisit) :
les noms de fichiers générés par les appareils et applications, les noms de dossiers créés par
les appareils. Laissez-les en commentaire pour utiliser les listes intégrées ; une liste vide `[]`
désactive la règle.

## L'utiliser

`mh` monte le dossier pour chaque commande : l'outil lit donc le fichier à chaque fois. Sans `mh`,
ajoutez le même `-v …:/config` à chaque commande ; avec `locale = "fr"` dans le fichier,
`--locale fr` n'est plus nécessaire :

```powershell
mh audit
```

<details>
<summary>Sans <code>mh</code> : la commande complète</summary>

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v "D:\Ancien disque:/data/d/Ancien disque:ro" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\reports:/reports" `
  -v "$HOME\media-hygiene\config:/config" `
  cavo789/media-hygiene audit
```

</details>

Ce guide garde `--locale fr` dans ses commandes, pour celles et ceux qui n'ont pas de fichier de
configuration : il ne gêne pas.

## Vérifier ce que l'outil utilise : `config`

`config` montre chaque réglage, son origine, et l'état de chaque point de montage : `mh config`
(sans `mh`, les mêmes options `-v` que votre audit, avec `config` au lieu de `audit`) :

<details>
<summary>Ce qu'affiche <code>config</code> : chaque réglage, puis chaque point de montage</summary>

<!-- capture: config.txt -->
```text
Réglages effectifs
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┓
┃ Réglage                     ┃ Valeur                     ┃ Origine           ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━┩
│ general.locale              │ fr                         │ ligne de commande │
│ general.timezone            │                            │ config.toml       │
│ general.verbosity           │ info                       │ config.toml       │
│ general.color               │ never                      │ ligne de commande │
│ general.check_updates       │ True                       │ config.toml       │
│ folders.preferred           │ []                         │ config.toml       │
│ folders.protected           │ []                         │ config.toml       │
│ folders.excluded            │ []                         │ config.toml       │
│ folders.backups             │ []                         │ config.toml       │
│ scan.categories             │ {}                         │ config.toml       │
│ scan.extensions             │ []                         │ config.toml       │
│ scan.excluded_names         │ []                         │ config.toml       │
│ (toujours ignorés)          │ ['media-hygiene',          │ intégrée          │
│                             │ '$recycle.bin', 'system    │                   │
│                             │ volume information',       │                   │
│                             │ '@eadir', '#recycle',      │                   │
│                             │ '@recycle', '.@__thumb',   │                   │
│                             │ '.trash', '.trash-*',      │                   │
│                             │ '.trashes', '.thumbnails'] │                   │
│ scan.full_check_days        │ 7                          │ config.toml       │
│ scan.read_whole_mb          │ 128                        │ config.toml       │
│ scan.companions             │ ['.xmp', '.aae', '.thm',   │ config.toml       │
│                             │ '.json', 'thumbs.db',      │                   │
│                             │ 'desktop.ini',             │                   │
│                             │ '.ds_store',               │                   │
│                             │ '.picasa.ini',             │                   │
│                             │ 'picasa.ini', '.nomedia',  │                   │
│                             │ '.lrv', '.srt']            │                   │
│ keep.generated_names        │ ['_?(IMG|VID|MVI|MOV|SAM|D │ défaut            │
│                             │ SC[NF]?|_DSC|PICT|CIMG)[_- │                   │
│                             │ ]?\\d+',                   │                   │
│                             │ '(IMG|VID)[_-]\\d{8}[_-]\\ │                   │
│                             │ d{6}([_-]\\d+)?',          │                   │
│                             │ '(IMG|VID|AUD)-\\d{8}-WA\\ │                   │
│                             │ d+', '_?MG_\\d+',          │                   │
│                             │ 'P\\d{7}',                 │                   │
│                             │ 'PXL_\\d{8}_\\d+.*',       │                   │
│                             │ '\\d{8}_\\d{6}(_\\d+)?',   │                   │
│                             │ '\\d{4}-\\d{2}-\\d{2}      │                   │
│                             │ \\d{2}\\.\\d{2}\\.\\d{2}(- │                   │
│                             │ \\d+)?',                   │                   │
│                             │ '(GOPR|G[HX]\\d{2})\\d{4}' │                   │
│                             │ , 'DJI_\\d+',              │                   │
│                             │ '(FB_IMG|received|Snapchat │                   │
│                             │ )[_-]\\d+',                │                   │
│                             │ '(Screenshot|Screen        │                   │
│                             │ Shot|Capture d.écran)([    │                   │
│                             │ _-].*)?', 'image\\d*',     │                   │
│                             │ '[0-9a-f]{8}(-[0-9a-f]{4}) │                   │
│                             │ {3}-[0-9a-f]{12}',         │                   │
│                             │ '[0-9a-f]{16,}',           │                   │
│                             │ '\\d{1,6}']                │                   │
│ keep.generic_folders        │ ['DCIM',                   │ défaut            │
│                             │ '\\d{3}[A-Z0-9_]{5}',      │                   │
│                             │ 'Camera( Roll| Uploads)?', │                   │
│                             │ 'WhatsApp (Images|Video)', │                   │
│                             │ 'Sent',                    │                   │
│                             │ 'Downloads?|Téléchargement │                   │
│                             │ s', 'Screenshots|Captures  │                   │
│                             │ d.écran', '(New            │                   │
│                             │ folder|Nouveau dossier)(   │                   │
│                             │ \\(\\d+\\))?',             │                   │
│                             │ 'Import(s|ed)?|Temp|tmp',  │                   │
│                             │ 'Photos from \\d{4}',      │                   │
│                             │ '(?P<year>(?:19|20)\\d{2}) │                   │
│                             │ ',                         │                   │
│                             │ '(?P<year>(?:19|20)\\d{2}) │                   │
│                             │ [-_.                       │                   │
│                             │ ](?P<month>\\d{1,2})',     │                   │
│                             │ '(?P<month_name>janvier|ja │                   │
│                             │ nuary|januari|jan|février| │                   │
│                             │ fevrier|february|februari| │                   │
│                             │ feb|fév|fev|mars|march|maa │                   │
│                             │ rt|mar|avril|april|apr|avr │                   │
│                             │ |mai|may|mei|juin|june|jun │                   │
│                             │ i|jun|juillet|july|juli|ju │                   │
│                             │ l|juil|août|aout|august|au │                   │
│                             │ gustus|aug|septembre|septe │                   │
│                             │ mber|sep|sept|octobre|octo │                   │
│                             │ ber|oktober|oct|okt|novemb │                   │
│                             │ re|november|nov|décembre|d │                   │
│                             │ ecembre|december|dec|déc)\ │                   │
│                             │ \.?[                       │                   │
│                             │ _-]*(?P<year>(?:19|20)\\d{ │                   │
│                             │ 2})',                      │                   │
│                             │ '(?P<year>(?:19|20)\\d{2}) │                   │
│                             │ [                          │                   │
│                             │ _-]*(?P<month_name>janvier │                   │
│                             │ |january|januari|jan|févri │                   │
│                             │ er|fevrier|february|februa │                   │
│                             │ ri|feb|fév|fev|mars|march| │                   │
│                             │ maart|mar|avril|april|apr| │                   │
│                             │ avr|mai|may|mei|juin|june| │                   │
│                             │ juni|jun|juillet|july|juli │                   │
│                             │ |jul|juil|août|aout|august │                   │
│                             │ |augustus|aug|septembre|se │                   │
│                             │ ptember|sep|sept|octobre|o │                   │
│                             │ ctober|oktober|oct|okt|nov │                   │
│                             │ embre|november|nov|décembr │                   │
│                             │ e|decembre|december|dec|dé │                   │
│                             │ c)',                       │                   │
│                             │ '(?P<month_name>janvier|ja │                   │
│                             │ nuary|januari|jan|février| │                   │
│                             │ fevrier|february|februari| │                   │
│                             │ feb|fév|fev|mars|march|maa │                   │
│                             │ rt|mar|avril|april|apr|avr │                   │
│                             │ |mai|may|mei|juin|june|jun │                   │
│                             │ i|jun|juillet|july|juli|ju │                   │
│                             │ l|juil|août|aout|august|au │                   │
│                             │ gustus|aug|septembre|septe │                   │
│                             │ mber|sep|sept|octobre|octo │                   │
│                             │ ber|oktober|oct|okt|novemb │                   │
│                             │ re|november|nov|décembre|d │                   │
│                             │ ecembre|december|dec|déc)' │                   │
│                             │ ,                          │                   │
│                             │ '(?P<year>(?:19|20)\\d{2}) │                   │
│                             │ -\\d{2}-\\d{2}(?:\\.\\.[\\ │                   │
│                             │ d-]+)?']                   │                   │
│ clean.confirm               │ True                       │ config.toml       │
│ clean.returned              │ True                       │ config.toml       │
│ clean.purge_hint_days       │ 30                         │ config.toml       │
│ clean.workers               │ 4                          │ config.toml       │
│ clean.quarantine_headroom_g │ 1.0                        │ config.toml       │
│ b                           │                            │                   │
│ review.propose_aside_below  │ 0.35                       │ config.toml       │
│ review.identical_below      │ 6                          │ config.toml       │
│ review.brightness_gap       │ 60.0                       │ config.toml       │
│ review.clipped_gap          │ 0.25                       │ config.toml       │
│ review.port                 │ 8088                       │ config.toml       │
│ review.lan                  │ True                       │ config.toml       │
│ review.lan_phone_originals  │ False                      │ config.toml       │
│ review.unwanted             │ {'tiny_megapixels': 0.16,  │ config.toml       │
│                             │ 'screenshots': True,       │                   │
│                             │ 'dark_mean': 25.0,         │                   │
│                             │ 'dark_share': 0.7,         │                   │
│                             │ 'white_mean': 230.0,       │                   │
│                             │ 'white_share': 0.7,        │                   │
│                             │ 'blur_percentile': 2.0}    │                   │
│ classify.target             │                            │ config.toml       │
│ classify.leave              │ []                         │ config.toml       │
│ classify.timezone           │                            │ config.toml       │
│ classify.layout             │ {year}/{year_month}/{categ │ config.toml       │
│                             │ ory}                       │                   │
│ classify.unsure_layout      │                            │ config.toml       │
│ classify.manual_layout      │                            │ config.toml       │
│ classify.undated_layout     │                            │ config.toml       │
│ classify.received_layout    │                            │ config.toml       │
│ classify.session_gap_hours  │ 6.0                        │ défaut            │
│ classify.merge_gap_hours    │ 18.0                       │ config.toml       │
│ classify.min_event_size     │ 5                          │ config.toml       │
│ classify.event_year         │ start                      │ défaut            │
│ classify.sure               │ 80                         │ config.toml       │
│ classify.unsure             │ 50                         │ config.toml       │
│ classify.scores             │ {'existing-folder': 90,    │ défaut            │
│                             │ 'person-folder': 85,       │                   │
│                             │ 'event-neighbour': 70,     │                   │
│                             │ 'same-moment': 70,         │                   │
│                             │ 'calendar': 85,            │                   │
│                             │ 'date-range': 95, 'kind':  │                   │
│                             │ 85, 'path': 90, 'camera':  │                   │
│                             │ 90, 'other-category': 85,  │                   │
│                             │ 'subject': 85, 'person':   │                   │
│                             │ 85, 'place': 90,           │                   │
│                             │ 'place-neighbour': 70,     │                   │
│                             │ 'trip': 90,                │                   │
│                             │ 'trip-neighbour': 70,      │                   │
│                             │ 'folder-town': 60,         │                   │
│                             │ 'date-only': 90,           │                   │
│                             │ 'no-signal': 0}            │                   │
│ classify.name_dates         │ ['(?:IMG|VID|PXL|MVIMG)?[_ │ défaut            │
│                             │ -]?(?P<y>\\d{4})(?P<m>\\d{ │                   │
│                             │ 2})(?P<d>\\d{2})[_-](?P<H> │                   │
│                             │ \\d{2})(?P<M>\\d{2})(?P<S> │                   │
│                             │ \\d{2}).*',                │                   │
│                             │ '(?:IMG|VID|AUD)-(?P<y>\\d │                   │
│                             │ {4})(?P<m>\\d{2})(?P<d>\\d │                   │
│                             │ {2})-WA\\d+',              │                   │
│                             │ '(?:Screenshot|Capture)[   │                   │
│                             │ _-]*(?P<y>\\d{4})-?(?P<m>\ │                   │
│                             │ \d{2})-?(?P<d>\\d{2}).*',  │                   │
│                             │ '(?P<y>\\d{4})-(?P<m>\\d{2 │                   │
│                             │ })-(?P<d>\\d{2})[          │                   │
│                             │ _](?P<H>\\d{2})(?P<M>\\d{2 │                   │
│                             │ })[._](?P<S>\\d{2}).*']    │                   │
│ classify.generic_folders    │ ['(My |Mes                 │ défaut            │
│                             │ )?(Photos|Pictures|Images| │                   │
│                             │ Videos|Vidéos|Mes          │                   │
│                             │ images)',                  │                   │
│                             │ '(Family|Famille|Photos de │                   │
│                             │ famille|Family photos)']   │                   │
│ classify.rules              │ [{'name': 'Films et        │ config.toml       │
│                             │ séries', 'match': 'kind',  │                   │
│                             │ 'category': '', 'dates':   │                   │
│                             │ '', 'pattern': '', 'kind': │                   │
│                             │ 'download', 'categories':  │                   │
│                             │ [], 'per_photo': False,    │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Dossiers existants',      │                   │
│                             │ 'match':                   │                   │
│                             │ 'existing_folder',         │                   │
│                             │ 'category': '', 'dates':   │                   │
│                             │ '', 'pattern': '', 'kind': │                   │
│                             │ None, 'categories': [],    │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ "Captures d'écran et       │                   │
│                             │ documents", 'match':       │                   │
│                             │ 'kind', 'category': '',    │                   │
│                             │ 'dates': '', 'pattern':    │                   │
│                             │ '', 'kind': 'screenshot',  │                   │
│                             │ 'categories': [],          │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ "Voisins d'événement",     │                   │
│                             │ 'match':                   │                   │
│                             │ 'event_neighbour',         │                   │
│                             │ 'category': '', 'dates':   │                   │
│                             │ '', 'pattern': '', 'kind': │                   │
│                             │ None, 'categories': [],    │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Même moment', 'match':    │                   │
│                             │ 'same_moment', 'category': │                   │
│                             │ '', 'dates': '',           │                   │
│                             │ 'pattern': '', 'kind':     │                   │
│                             │ None, 'categories': [],    │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Noël', 'match':           │                   │
│                             │ 'calendar', 'category':    │                   │
│                             │ 'Noël', 'dates':           │                   │
│                             │ '12-24..12-26', 'pattern': │                   │
│                             │ '', 'kind': None,          │                   │
│                             │ 'categories': [],          │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Nouvel An', 'match':      │                   │
│                             │ 'calendar', 'category':    │                   │
│                             │ 'Nouvel An', 'dates':      │                   │
│                             │ '12-31..01-01', 'pattern': │                   │
│                             │ '', 'kind': None,          │                   │
│                             │ 'categories': [],          │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}, {'name':    │                   │
│                             │ 'Saint-Nicolas', 'match':  │                   │
│                             │ 'calendar', 'category':    │                   │
│                             │ 'Saint-Nicolas', 'dates':  │                   │
│                             │ '12-05..12-06', 'pattern': │                   │
│                             │ '', 'kind': None,          │                   │
│                             │ 'categories': [],          │                   │
│                             │ 'per_photo': False,        │                   │
│                             │ 'names': [], 'all': False, │                   │
│                             │ 'min_share': None,         │                   │
│                             │ 'devices': [], 'file': '', │                   │
│                             │ 'score': None,             │                   │
│                             │ 'keep_folders': False,     │                   │
│                             │ 'layout': ''}]             │                   │
│ classify.ai                 │ {'url':                    │ config.toml       │
│                             │ 'http://host.docker.intern │                   │
│                             │ al:11434', 'model': '',    │                   │
│                             │ 'map_model': '',           │                   │
│                             │ 'samples_per_event': 3,    │                   │
│                             │ 'min_edge': 512,           │                   │
│                             │ 'image_edge': 768,         │                   │
│                             │ 'concurrency': 1,          │                   │
│                             │ 'timeout_seconds': 180.0,  │                   │
│                             │ 'retries': 2,              │                   │
│                             │ 'batch_size': 20,          │                   │
│                             │ 'confirm_above': 200,      │                   │
│                             │ 'seconds_per_photo': 4.5}  │                   │
│ classify.places             │ []                         │ défaut            │
│ classify.place_photos       │ []                         │ défaut            │
│ classify.clocks             │ []                         │ défaut            │
│ classify.trip_min_km        │ 100.0                      │ config.toml       │
│ classify.trip_merge_gap_hou │ 48.0                       │ config.toml       │
│ rs                          │                            │                   │
│ classify.trip_merge_max_km  │ 120.0                      │ config.toml       │
│ classify.town_names         │ {}                         │ défaut            │
│ classify.folder_town_min_po │ 5000                       │ config.toml       │
│ pulation                    │                            │                   │
│ classify.folder_town_ignore │ []                         │ config.toml       │
│ classify.person_folders     │ []                         │ config.toml       │
│ sort.confirm                │ True                       │ config.toml       │
│ sort.junk_files             │ ['Thumbs.db',              │ config.toml       │
│                             │ 'desktop.ini',             │                   │
│                             │ '.DS_Store']               │                   │
│ inventory.blurry_below      │ 100.0                      │ config.toml       │
│ inventory.small_below       │ 1000                       │ config.toml       │
│ inventory.dark_below        │ 50.0                       │ config.toml       │
│ inventory.bright_above      │ 205.0                      │ config.toml       │
│ inventory.clipped_above     │ 0.25                       │ config.toml       │
│ cache.previews_max_gb       │ 2.0                        │ config.toml       │
│ places.tiles                │ https://tile.openstreetmap │ config.toml       │
│                             │ .org/{z}/{x}/{y}.png       │                   │
│ places.attribution          │ © OpenStreetMap            │ config.toml       │
│                             │ contributors               │                   │
│ places.nominatim_url        │ https://nominatim.openstre │ config.toml       │
│                             │ etmap.org                  │                   │
│ places.folders              │ []                         │ défaut            │
│ places.ignored              │ []                         │ défaut            │
│ places.town_hint_km         │ 10.0                       │ config.toml       │
│ places.reverse_lookup       │ ask                        │ config.toml       │
│ album.root                  │                            │ config.toml       │
│ tags.language               │                            │ config.toml       │
│ tags.stop_words             │ ['sol', 'mur', 'murs',     │ défaut            │
│                             │ 'intérieur', 'extérieur',  │                   │
│                             │ 'plafond', 'photo',        │                   │
│                             │ 'image', 'personne',       │                   │
│                             │ 'personnes', 'chose',      │                   │
│                             │ 'objet', 'fond', 'scène',  │                   │
│                             │ 'vue', 'floor', 'wall',    │                   │
│                             │ 'indoor', 'indoors',       │                   │
│                             │ 'outdoor', 'outdoors',     │                   │
│                             │ 'ceiling', 'picture',      │                   │
│                             │ 'person', 'people',        │                   │
│                             │ 'thing', 'object',         │                   │
│                             │ 'background', 'scene',     │                   │
│                             │ 'view', 'photo floue',     │                   │
│                             │ 'flou', 'photographie',    │                   │
│                             │ 'ambiance', 'adulte',      │                   │
│                             │ 'blurry photo',            │                   │
│                             │ 'photograph', 'blur',      │                   │
│                             │ 'adult']                   │                   │
│ tags.synonyms               │ {}                         │ défaut            │
│ tags.town_km                │ 20.0                       │ config.toml       │
│ tags.xmp_sources            │ ['vision', 'place',        │ config.toml       │
│                             │ 'hand']                    │                   │
│ tags.xmp_folder_gps         │ False                      │ config.toml       │
│ tags.meaning                │ False                      │ config.toml       │
│ tags.hand                   │ []                         │ défaut            │
│ tags.meaning_threads        │ 4                          │ config.toml       │
│ tags.meaning_results        │ 200                        │ config.toml       │
│ people.similarity           │ 0.363                      │ config.toml       │
│ people.min_face             │ 40                         │ config.toml       │
│ people.min_sharpness        │ 30.0                       │ config.toml       │
│ people.with_audit           │ False                      │ config.toml       │
│ people.videos               │ False                      │ config.toml       │
│ people.ignored              │ 0 visages                  │ défaut            │
│ people.ignored_file         │                            │ défaut            │
│ people.person               │                            │ défaut            │
│ people.unguessed            │                            │ défaut            │
│ push.keep_removed_days      │ 90                         │ config.toml       │
│ push.stop_above_percent     │ 20                         │ config.toml       │
│ push.threads                │ 8                          │ config.toml       │
│ slideshow.screen_px         │ 1920                       │ config.toml       │
│ slideshow.interval_seconds  │ 8                          │ config.toml       │
│ slideshow.avoid             │ []                         │ défaut            │
│ share.long_side_px          │ 2048                       │ config.toml       │
│ share.quality               │ 85                         │ config.toml       │
│ share.keep_gps              │ False                      │ config.toml       │
│ shrink.codecs               │ ['mjpeg', 'dvvideo',       │ config.toml       │
│                             │ 'mpeg4', 'msmpeg4v1',      │                   │
│                             │ 'msmpeg4v2', 'msmpeg4v3',  │                   │
│                             │ 'wmv1', 'wmv2', 'wmv3',    │                   │
│                             │ 'mpeg1video',              │                   │
│                             │ 'mpeg2video', 'h263']      │                   │
│ shrink.bits_per_pixel       │ 0.5                        │ config.toml       │
│ shrink.min_gain_percent     │ 30                         │ config.toml       │
│ shrink.same_crf             │ 23                         │ config.toml       │
│ shrink.lighter_crf          │ 23                         │ config.toml       │
│ shrink.lighter_lines        │ 720                        │ config.toml       │
│ shrink.preset               │ medium                     │ config.toml       │
│ shrink.threads              │ 0                          │ config.toml       │
│ shrink.try_count            │ 10                         │ config.toml       │
│ imports.then                │ ['audit', 'copies',        │ config.toml       │
│                             │ 'bursts', 'tags',          │                   │
│                             │ 'places']                  │                   │
│ routine.steps               │ ['audit', 'copies',        │ config.toml       │
│                             │ 'reports', 'reread']       │                   │
│ routine.reread_gb           │ 20.0                       │ config.toml       │
│ home.favorites              │ []                         │ config.toml       │
│ home.tiles                  │ []                         │ config.toml       │
│ home.family_title           │                            │ config.toml       │
└─────────────────────────────┴────────────────────────────┴───────────────────┘

Catégories d'extensions (--ext)
┏━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ Catégorie ┃ Extensions                                            ┃ Origine  ┃
┡━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ photo     │ avif, bmp, gif, heic, heif, jpe, jpeg, jpg, mpo, png, │ intégrée │
│           │ tif, tiff, webp                                       │          │
│ raw       │ arw, cr2, cr3, dng, nef, orf, pef, raf, rw2, srw      │ intégrée │
│ video     │ 3g2, 3gp, avi, flv, m2ts, m4v, mkv, mov, mp4, mpeg,   │ intégrée │
│           │ mpg, mts, ts, webm, wmv                               │          │
│ media     │ 3g2, 3gp, arw, avi, avif, bmp, cr2, cr3, dng, flv,    │ intégrée │
│           │ gif, heic, heif, jpe, jpeg, jpg, m2ts, m4v, mkv, mov, │          │
│           │ mp4, mpeg, mpg, mpo, mts, nef, orf, pef, png, raf,    │          │
│           │ rw2, srw, tif, tiff, ts, webm, webp, wmv              │          │
└───────────┴───────────────────────────────────────────────────────┴──────────┘

Points de montage
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┓
┃ Montage               ┃ Dossier sur votre ordinateur ┃ État          ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━┩
│ /data/c/Photos        │ C:\Photos                    │ lecture seule │
│ /data/d/Ancien disque │ D:\Ancien disque             │ lecture seule │
│ /config               │ —                            │ monté         │
│ /journal              │ —                            │ monté         │
│ /quarantine           │ —                            │ monté         │
│ /reports              │ —                            │ monté         │
│ /cache                │ —                            │ monté         │
└───────────────────────┴──────────────────────────────┴───────────────┘

💡 Modifiez /config/config.toml pour changer ces réglages ; les options de ligne
de commande l'emportent.
```

</details>

- **Origine** dit d'où vient chaque valeur : `défaut`, `config.toml`, `environnement` ou
  `ligne de commande`.
- **Dossier sur votre ordinateur** montre le dossier Windows derrière chaque montage ; `—` pour
  un volume Docker comme le cache.

## Une nouvelle version : `check_updates`

```toml
[general]
check_updates = true
```

Une fois par jour au plus, la page d'accueil et `mh menu` demandent à Docker Hub si une version
plus récente de `cavo789/media-hygiene` est publiée, et le disent avec la commande,
[`mh update`](../commands/launcher.md#une-nouvelle-version--mh-update). Ce qui part : une
demande des étiquettes de l'image, sans aucune donnée sur vos photos ; Docker Hub voit votre
adresse, comme pour un `docker pull`. La réponse est gardée un jour dans
`C:\Users\<vous>\media-hygiene\cache`. Sans réseau, rien ne s'affiche et rien n'attend.
`check_updates = false` : ne jamais demander. Une image que vous avez construite vous-même ne
demande jamais.

## Après une mise à jour

Une version plus récente peut apporter de nouveaux réglages. Votre fichier fonctionne toujours
sans eux, chacun à sa valeur par défaut. `mh config` dit combien sont nouveaux depuis la version
qui a écrit votre fichier, et `mh config --upgrade` les ajoute à
`C:\Users\<vous>\media-hygiene\config\config.toml`, chacun avec son explication, dans la langue de
votre fichier : vos valeurs, commentaires et règles restent tels quels. `mh config --dry-run` les
liste d'abord, sans rien écrire. Détails :
[`config --upgrade`](../commands/config.md#après-une-mise-à-jour----upgrade).

## Qui l'emporte ?

De la plus forte à la plus faible : les options de la ligne de commande, puis les variables
d'environnement, puis `config.toml`, puis les valeurs par défaut. `--prefer` sur la ligne de
commande remplace donc `preferred` du fichier pour ce lancement.

Les variables d'environnement s'appellent `MEDIA_HYGIENE_<SECTION>__<CLÉ>` (deux soulignés), par
exemple `-e MEDIA_HYGIENE_GENERAL__LOCALE=fr` dans `docker run` ; les listes s'écrivent en
tableau JSON, les tables en objet JSON qui remplace toute la table du fichier
(`MEDIA_HYGIENE_SCAN__CATEGORIES='{"phone": ["heic", "jpg"]}'`). Les listes de tables, comme
les règles de `classify` (`[[classify.rules]]`), se lisent dans `config.toml` seulement. Jusqu'à
la version 0.2, leur préfixe était `MEDIA_DEDUP_`, qui n'est plus lu depuis la version 0.4.0.

---

← [6. Seulement certains types de fichiers](06-file-types.md) · [Documentation](../README.md) · Suivant : **[8. Nettoyer](08-clean.md)** →
