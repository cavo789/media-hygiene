# `import` : rapatrier ce que seul un dossier contient (NAS, disque USB, carte SD)

[Documentation](../README.md) › [Commandes](../reference-commands.md) › `import` · 🇬🇧 [English](../../en/commands/import.md)

## En bref

**Copier dans vos photos les photos et vidéos qu'un dossier est seul à avoir : votre NAS, un
disque USB, une carte SD, un ancien disque. Jamais celles que vous avez mises de côté ou
supprimées exprès.**

Votre NAS (ou un ancien disque) est un [dossier de sauvegarde](../clean/05-choose-the-kept-copy.md#comparer-une-sauvegarde-ou-un-ancien-disque) :
l'audit le compare à vos photos et dit ce qu'il est seul à contenir. `import` copie ces fichiers
dans vos photos, chacun vérifié, pour ne plus dépendre du NAS pour les garder. Reconnus par leur
contenu (SHA-256), quels que soient leur nom et leur place.

**Quand** : une fois un dossier de sauvegarde ajouté (`mh folders add --backup \\NAS\Photos`),
après un [`audit`](audit.md) qui dit *fichiers sont seulement là, jamais dans vos photos*. Ou
tout de suite, pour un dossier branché maintenant (une carte SD, le disque USB d'un ami) :
nommez-le sur la commande, rien à ajouter avant. Un téléphone en USB n'a pas de lettre de
lecteur : [`mh import --phone`](#depuis-un-téléphone--mh-import---phone) copie ses nouvelles
photos, Windows le lisant lui-même.

**Essayez** :

```powershell
mh import            # vos dossiers de sauvegarde (le NAS)
mh import E:\DCIM    # ce dossier seulement : lu, jamais ajouté à mh
mh import --phone    # un téléphone en USB, Windows seulement : plus bas
```

## D'un coup d'œil

| | |
|---|---|
| Vos photos | ✋ Agit : copie des fichiers **dans** vos photos (sous `From NAS`, `From E`…), n'en modifie jamais un. |
| Le dossier | Seulement lu (monté `:ro`) : rien n'est écrit, déplacé ni supprimé sur le NAS, le disque ou la carte. |
| Besoin | Un dossier de sauvegarde, ou un dossier nommé sur la commande ; vos dossiers de photos **sans** `:ro` ; `/journal` ; `/cache`. |
| Annuler | [`undo <run>`](undo.md) retire les copies (une copie modifiée depuis est gardée). |
| Avec `mh` | `mh import`, `mh import E:\DCIM`, `mh import --yes`. |

## Les voir d'abord : `mh import --pick`

La page par laquelle commencer : les fichiers que seul le dossier contient, **en photos**, avant
toute copie. Choisissez les photos comme sur toutes les pages de vignettes : un clic en choisit
une, Ctrl+clic en ajoute ou en retire une, Maj+clic tous les fichiers depuis le dernier cliqué,
un glisser trace un rectangle, Ctrl+A choisit tous les fichiers affichés, I inverse le choix,
Entrée ou un double clic montre une photo en grand. **⊘ Écarter** les
retire de la copie (enregistré, relu sur le disque, dans `import-left-out.json` du dossier des
rapports : toujours écartés la fois suivante, jusqu'à **↩ Reprendre**). **📥 Copier ces N
fichiers** annonce son nombre et copie ceux-là : chacun vérifié, journalisé, `mh undo <exécution>`
les retire. Le dossier est seulement lu. Ensuite les étapes de `[imports] then` tournent, comme après
un téléphone : dans la fenêtre de `mh`, chacune avec sa propre question, suivies sur la page d'accueil
([plus bas](#depuis-un-téléphone--mh-import---phone)), quand la page a été ouverte depuis la page d'accueil ou dès qu'une
page tapée en console se termine (Windows ; avec le `mh` de WSL, la page dit de refaire un audit).

```powershell
mh import --pick            # vos dossiers de sauvegarde ; sur la page d'accueil : Voir ce que seul le NAS contient
mh import --pick E:\DCIM    # ce dossier seulement
```

`mh import` tout court reste le chemin rapide, pour une grande collection : il les copie tous sans
les montrer, et le dit.

## Ce qui est copié, ce qui ne l'est pas

`import` fait d'abord un audit, avec la sauvegarde, puis trie ce qu'elle est seule à contenir :

- **Copiés** : les fichiers dont le contenu n'a jamais été dans vos photos.
- **Pas proposés, comptés à part** : ceux que vous avez **mis de côté** avant (une photo de
  rafale, une quasi-copie, une photo choisie ou indésirable, en quarantaine ou purgée depuis), et
  ceux que vous avez **supprimés** dans l'Explorateur, confirmés ou en attente de
  [`review --gone`](review.md). L'audit dit combien : *2 autres fichiers sont des fichiers que
  vous avez mis de côté ou supprimés avant : pas proposés.* Une suppression par erreur ? Le
  fichier est toujours sur le NAS : copiez-le à la main.
- **Listés à part** : une photo dont une **quasi-copie** est dans vos photos (une autre taille ou
  un autre format, un HEIC sur le NAS et son JPG sur le PC) : *probablement déjà dans vos
  photos*, pas copiée.
- **Une seule fois** : deux fichiers identiques de la sauvegarde (même taille, même début et même
  fin) sont copiés une fois.

Les copies vont dans **`From <source>`** dans votre premier dossier de photos : `From NAS` pour
un partage réseau, `From E` pour un dossier du lecteur `E:`, ses dossiers gardés en dessous
(`C:\Photos\From NAS\2019\Été\IMG_0007.jpg`, `C:\Photos\From E\100CANON\IMG_0008.jpg`), ou dans
le dossier de `--to`. Un fichier déjà copié par un import précédent, où qu'il soit maintenant,
est dans vos photos : jamais copié deux fois.
Triez-les ensuite avec [`classify`](classify.md) et [`sort`](sort.md), comme n'importe quel
dossier.

## Comment une copie est faite

Chaque fichier est d'abord noté dans le journal, copié sous un nom temporaire (le NAS est lu une
seule fois, l'empreinte calculée pendant la lecture), relu et comparé à la source (SHA-256), puis
reçoit son nom et sa date de modification. Un nom pris entre-temps n'est jamais remplacé. L'audit
suivant voit les copies comme vos photos : il ne reste rien à importer.

## Vitesse

Par le réseau, seule la liste des fichiers du NAS est lue pour la plupart d'entre eux (taille,
date : 253 fichiers en 0,1 s, mesuré). D'un fichier de même taille qu'une de vos photos, seuls
ses 64 premiers et 64 derniers Ko sont lus : même taille, même début et même fin, il est dans
vos photos. Le NAS n'est jamais lu en entier, seuls les fichiers vraiment copiés le sont. À
travers Docker Desktop, un NAS se lit à environ **15 Mo/s** (mesuré sur un Synology en
Ethernet) : 300 Go de photos de 5 Mo, environ 8 minutes pour une première comparaison au lieu
de 5 h 30 en lisant tout (estimé à partir de ce débit) ; les suivantes ne lisent que ce qui a
changé.

Le compromis : un fichier du NAS dont le début et la fin sont ceux d'une de vos photos mais dont
le milieu diffère compte comme présent dans vos photos. Il reste sur le NAS : rien n'est perdu.

## Depuis un téléphone : `mh import --phone`

```powershell
mh import --phone                              # dans <votre premier dossier de photos>\Phone\<nom du téléphone>
mh import --phone --to "D:\Depuis les téléphones" # ailleurs, puis un dossier par téléphone
mh import --phone --only Camera                # seulement le dossier DCIM\Camera du téléphone
mh import --phone --free                       # puis libérer le téléphone : plus bas
mh import --phone --since today                # seulement les photos du jour (week, month, all, 2026-10-29)
```

**Une période** (`--since`) : sans elle, `mh import --phone` prend ce qui est arrivé **depuis le
dernier import** (le premier prend tout) ; `--since today`, `week` (les 7 derniers jours), `month`
(ce mois-ci), `all` ou un jour (`2026-10-29`). Le jour d'un fichier est la date de son nom
(`IMG_20261029_…`, `Screenshot_2026-10-29…`), sinon sa date de modification sur le téléphone. Les
nouveaux fichiers plus anciens restent sur le téléphone et sont comptés : *Laissées sur le
téléphone : 1 240 photos et vidéos plus anciennes*. `--since` vaut aussi pour un dossier
(`mh import E:\DCIM --since month`), dont le défaut reste tous les fichiers. Sur la page
d'accueil, *Copier les nouvelles photos du téléphone* la demande d'abord, un bouton par choix :
**Depuis le dernier import** (le défaut), **Aujourd'hui**, **Cette semaine**, **Ce mois-ci**,
**Tout** ; `mh menu` la lance depuis le dernier import.

**Un dossier par téléphone** : les copies vont dans un dossier au nom du téléphone, celui que
Windows montre dans *Ce PC* (le nom d'appareil du téléphone). Deux téléphones du même modèle
laissés à leur nom d'usine (*Galaxy A71*) partageraient un dossier : donnez d'abord à chacun
son propre nom (Samsung : *Paramètres › À propos du téléphone › Modifier* ; Pixel :
*Paramètres › À propos du téléphone › Nom de l'appareil*), puis rebranchez-le. `mh` le dit
(💡) quand le nom ressemble à un nom d'usine. Les dossiers déjà créés ne sont pas renommés.

Branchez le téléphone en USB, déverrouillez-le et choisissez *Transfert de fichiers* (iPhone :
*Faire confiance à cet ordinateur*), et **gardez-le déverrouillé, écran allumé** jusqu'à la fin
de `mh` : en veille ou verrouillé, un téléphone ne montre aucun stockage à Windows. `mh import --phone`
dit alors *répond mais ne montre aucun stockage : réveillez-le et déverrouillez-le…* et
l'attend, jusqu'à une minute. Il trouve le téléphone (plusieurs téléphones : il demande
lequel), liste son dossier `DCIM` (environ 30 secondes par tranche de 1 000 fichiers), puis copie
**uniquement** ce que votre photothèque n'a pas encore :

- **déjà dans votre photothèque** : un fichier de même nom (sans tenir compte de la casse) et de
  même taille qu'un audit a vu, sur n'importe lequel de vos disques, branché ou non ;
- **écarté volontairement auparavant** : une photo de rafale, une quasi-copie, une photo que vous
  avez choisi de retirer (*De retour après avoir été écartés* dans [`clean`](clean.md)), que sa
  quarantaine soit encore là ou purgée ;
- **déjà copié** dans ce dossier par un `mh import --phone` précédent.

Il termine par ce qu'il a relu dans le dossier : *Nouvelles photos et vidéos copiées : 212
(1,40 Go, 18,5 Mo/s)*, puis chaque nombre laissé de côté (*Aussi sur le téléphone, ignorés : 164
que vous aviez écartés auparavant* : des fichiers du téléphone, pas de la copie). Puis il lance
les étapes de `[imports] then` dans `config.toml` (une case par étape sous *Copier les nouvelles photos du
téléphone* dans la page d'accueil : une case changée écrit le fichier, et la page montre ce
qu'elle a relu), annoncées d'abord (*Après l'import : audit >
copies > bursts > tags > places*) : **audit**, pour que les nouveaux fichiers rejoignent votre photothèque et
[`library`](library.md) (dans la page d'accueil quand elle est ouverte et que l'audit est seul,
sinon dans la console) ; **copies** (les nouveaux fichiers identiques à un autre, la même photo
deux fois ou une que votre photothèque a déjà, vont en quarantaine comme avec
[`clean`](clean.md), avant les tags : *🧹 3 copies parmi les nouveaux fichiers mises de côté*,
`mh undo` les remet) ; **bursts** (la [revue des rafales](review.md) s'ouvre dans le navigateur
sur les **rafales des nouvelles photos seulement** pendant que les étapes suivantes tournent ;
pas de rafale, pas de page) ; **tags** 🤖 (le modèle d'IA local décrit les nouvelles photos ;
s'il ne tourne pas, `tags` le dit et la suite continue) ; **places** 🌐 (les nouveaux lieux
nommés en ligne, après leur propre question). Avec `tags` désactivé, rien ne tourne à côté de la
page des rafales : elle reste au premier plan, et la suite continue à sa fermeture, sans question
d'abord. Avec `tags` activé, quand la page des rafales était ouverte : *Fini
sur la page des rafales ? Appuyez sur Entrée*, puis les prises écartées vont en quarantaine
(`clean --decisions import-bursts.json`, avec sa propre question). Enfin, *✨ Tout est fait : 42
nouvelles photos et vidéos dans votre photothèque, 4 copies mises de côté, 2 séries de rafales revues (3 prises mises
de côté)* (les copies mises de côté par l'étape `copies`, gardées dans un petit fichier de `/reports` pour cette ligne ; les séries que la page des rafales a vues), le nom proposé pour les nouvelles photos et
le diaporama de **cet import seulement** : *📺 Votre diaporama « Promenade à Liège » est prêt : mh slideshow --folder "…" --since today*, puis *Le montrer sur la télé
maintenant ? (o/N)*. Retirez une étape de `then` pour la couper (`then = []` : rien ne tourne). 🔒 Sans `--free`, le téléphone est seulement lu :
rien n'y est supprimé, déplacé ni renommé.

**Les étapes restent suivies.** Chaque étape écrit où elle en est dans `import-chain.json` (votre
dossier de cache) : sous *Copier les nouvelles photos du téléphone*, la page d'accueil montre ✅ ce qui a
tourné, ⏳ l'étape en cours, ⚠ une étape en échec, sans rien demander. Une chaîne arrêtée (Ctrl+C,
fenêtre fermée : dite arrêtée après 24 heures sans nouvelles) est proposée à nouveau : **▶ Relancer depuis : …**
sur la page d'accueil, ou en console `mh import --chain` (là où elle s'est arrêtée) ou
`mh import --chain --from-step tags` (`audit`, `copies`, `bursts`, `tags`, `places`). Les questions
restent dans la fenêtre de `mh`.
Quand une page de `mh` occupe déjà le PC, l'étape **bursts** laisse ses rafales à cette page : une
fois atteinte, la ligne montre **📸 Ses rafales**, la [revue des rafales](review.md) des seules
nouvelles photos (*Seulement les rafales qui contiennent une nouvelle photo du dernier import*,
**Voir toutes les rafales** à un clic, offert aussi quand l'import n'a fait aucune série) ; ce que vous y mettez de côté passe par
`clean --decisions`, *Appliquer maintenant* dans la barre.

- **Lancez d'abord une fois `mh audit`** : la photothèque est ce que le cache connaît. Sans audit,
  chaque photo du téléphone est nouvelle (il le dit).
- **Le téléphone ne donne qu'un nom et une taille**, pas son contenu. Une autre photo qui aurait
  par hasard le nom et la taille d'une des vôtres reste sur le téléphone, non copiée ; une photo
  copiée deux fois sous un autre nom est trouvée par l'audit suivant comme copie identique, que
  `clean` traite.
- **Débranché en cours de route ?** Le fichier en cours de copie est supprimé, l'import s'arrête et
  dit combien ont été copiés. Tapez de nouveau `mh import --phone` : ce qui est déjà copié est passé.
- **Jamais une question de Windows** : chaque fichier est copié dans un dossier vide
  (`.mh-phone-<date>`), puis déplacé à sa place ; un nom déjà pris reçoit `_1`, dit à l'écran. Ce
  dossier est supprimé à la fin.
- Les dossiers du téléphone sous `DCIM` sont gardés (`Camera`, `Screenshots`). Les autres dossiers
  du téléphone (WhatsApp) ne sont pas lus. Avec `--to` hors de vos dossiers de photos,
  ajoutez-le par `mh folders add` pour que les audits le voient.
- Windows uniquement : depuis WSL, Linux ou macOS, ni Docker ni bash n'atteignent un téléphone en
  USB.

### Libérer le téléphone : `mh import --phone --free`

Après l'import, une page s'ouvre dans votre navigateur avec ce que le PC peut détenir, **groupé
par dossier du téléphone** (`Camera`, `WhatsApp`, un dossier que vous avez créé…, dans l'ordre de
leurs noms ; seul le `DCIM` du téléphone est listé). Un badge sur chaque vignette dit pourquoi le
PC le détient, expliqué en haut de la colonne de gauche :

- **📚 Déjà dans votre photothèque** et **📥 Copiés par `mh import --phone`** (maintenant ou avant) : cochés
  pour vous ;
- **⚠️ Mis de côté avant, exprès** : jamais cochés pour vous. Tant que sa quarantaine est là, la
  vignette montre la photo elle-même (sa copie en quarantaine, seulement lue) et dit *Mis de côté
  le <date>, encore récupérable avec `mh undo <run>` jusqu'à `mh purge`* ; une fois purgé, *Purgé
  le <date> : il n'est nulle part ailleurs. Supprimé du téléphone, il est perdu pour de bon* (une
  purge plus ancienne que cette version ne donne pas de date : *purgé depuis*).

Une vignette restée sur 📷 n'a pas de photo à montrer : laissez la souris dessus pour lire pourquoi.
Quand la copie du PC n'a pas pu être lue, la page l'a déjà demandée deux fois, et la fenêtre de `mh`
nomme le fichier et la raison (*No preview of …*).

Un fichier coché porte une étiquette rouge *🗑️ quitte le téléphone*. Pour changer ce qui est coché,
la page fonctionne comme [les dossiers de `library`](library.md#parcourir-vos-dossiers) :

- **Choisir** : un clic choisit un fichier ; la case ☑ de chaque vignette (ou Ctrl+clic) en
  ajoute ou en retire un ; Maj+clic choisit tous les fichiers depuis le dernier cliqué ; un
  rectangle tiré à la souris sur la grille choisit ce qu'il touche, sur plusieurs lignes (avec
  Ctrl, il s'ajoute au choix) ; Ctrl+A tous les fichiers de la page. **Inverser la sélection** (ou
  I) choisit les autres. Puis, dans la barre, **🗑️ Cocher : quitte le téléphone** ou **Décocher :
  reste sur le téléphone**. Un fichier mis de côté avant n'est jamais coché avec d'autres : la
  barre dit *1 fichier mis de côté auparavant est resté décoché* ; cochez-le seul, après avoir lu
  son avertissement.
- **Un dossier entier** : la case à côté de son nom coche tous ses fichiers (pas ceux mis de côté
  avant), ou les décoche tous ; ▣ quand seuls certains sont cochés. ▾ replie un long dossier
  (retenu pour la prochaine visite dans ce navigateur) ; la liste des dossiers, à gauche, mène à
  chacun.
- **Vue en grand** : un double clic ou Entrée, ← → le précédent ou le suivant, **Espace coche ou
  décoche le fichier affiché**, F plein écran, Échap ferme. Elle montre la copie du PC ; *Ouvrir
  l'original* l'ouvre tel quel.
- **📚 Album ▾** dans la barre ajoute à un album les copies sur le PC des fichiers choisis (un
  fichier que l'index ne connaît pas encore est laissé de côté : lancez d'abord un audit). Lancée
  depuis l'accueil, la page est servie par l'accueil lui-même : **▶ Diaporama ▾** montre les
  fichiers choisis *Sur ce PC* ou *Sur la télé*, et **✅ Appliquer** apparaît quand d'autres pages
  ont mis des fichiers de côté. Tapée dans une console, la page a son propre serveur : pas de
  diaporama.
- Pas de touche Suppr ici : la seule suppression est le bouton rouge. Les touches sont listées en
  bas à gauche (⌨ **Clavier**, puis *Plus de touches*).

Chaque coche est enregistrée aussitôt dans `phone-decisions.json` (dans votre dossier des
rapports), relue depuis le disque et affichée. **Rien ne quitte le téléphone avant que vous
appuyiez sur *Supprimer N fichiers du téléphone*** ; *Tout laisser sur le téléphone* la termine
sans rien supprimer. Ouverte depuis l'accueil (*Faire de la place sur le téléphone*), la page a
**⌂ Retour à l'accueil** en haut à droite, comme toutes les pages : il la termine de la même
façon, sans rien supprimer, et l'accueil revient dans le même onglet. Après *Supprimer*,
l'onglet dit de passer à la fenêtre PowerShell et compte les minutes écoulées face à
l'estimation (*2 min écoulées, sur environ 4*), puis **la page revient toute seule, dans le même
onglet, avec ce qui reste sur le téléphone** : libérez un dossier, puis le suivant ([un tour après
l'autre](#un-tour-après-lautre)). Lancée depuis l'accueil qui reste ouvert (pas de second serveur),
l'onglet ouvre la page tout seul, puis revient à l'accueil après *Tout laisser* ou *Terminé* ; la
pastille ⏳ de chaque page suit la suppression dans la fenêtre de `mh`, et un clic dessus rouvre la
page quand elle vous attend. Si la page s'est arrêtée entre-temps (terminée dans un autre onglet, la
fenêtre de `mh` fermée), une coche le dit clairement — *La page ne tourne plus* — et le bouton
rouge est refusé : plus rien n'y est enregistré. Ensuite, pour chaque fichier coché :

1. il est **copié à nouveau** depuis le téléphone dans un dossier vide (`.mh-phone-<date>`) ;
2. son **contenu est prouvé** (SHA-256) égal à un fichier de votre photothèque encore là, à la
   copie de l'import, ou à ce que vous aviez mis de côté ; **sinon il reste sur le téléphone**, avec
   sa raison (*Pas le même contenu que `2025\07\IMG_0001.jpg`*). Un nom et une taille ne suffisent
   jamais ;
3. seulement alors il est **déplacé hors du téléphone** vers un dossier du PC (`.mh-moved-<date>`),
   le dossier du téléphone relu pour le voir parti, et cette copie déplacée supprimée une fois
   égale à celle prouvée (une qui diffère y est gardée, dit à l'écran).

Il annonce d'abord la durée (chaque fichier est lu deux fois depuis le téléphone, environ 24 Mo/s :
*environ 6 min pour 4,2 Go*), et termine par ce qu'il a vu parti : *Téléphone libéré : 4 980
fichiers supprimés (21,3 Go)*, puis les fichiers gardés sur le téléphone et pourquoi. Chaque
suppression est écrite au journal avant et après (un passage de type `phone` dans `mh history`).

- ⚠️ **Supprimé par USB, un fichier disparaît pour de bon du téléphone** : la galerie du téléphone
  n'a pas de corbeille pour lui, et `undo` ne peut pas remettre un fichier sur un téléphone (il le
  dit). Son contenu est sur le PC : c'est ce qui a été prouvé.
- **Débranché en cours de route ?** Il s'arrête et dit ce qui a été supprimé ; le reste est encore
  sur le téléphone. Tapez de nouveau `mh import --phone --free` : il repart d'une liste fraîche.

#### Un tour après l'autre

Une fois les fichiers cochés partis du téléphone, `mh` **relit la liste du téléphone** (rien n'est
déduit de ce qui a été supprimé) et la page revient avec ce qui reste :

- **Ce que le dernier tour a fait**, en haut : *19 fichiers supprimés du téléphone (51 Mo), lu dans
  le journal*, puis combien de fichiers cochés y sont encore. La fenêtre PowerShell a nommé chacun,
  avec sa raison.
- **Vos coches sont gardées**, d'après la place du fichier sur le téléphone. Un dossier renommé
  entre-temps sur le téléphone repart des coches habituelles (un fichier mis de côté avant : jamais
  coché pour vous).
- **Supprimer** lance un autre tour ; **✔ Terminé : le reste demeure sur le téléphone** l'arrête, et
  la fenêtre PowerShell donne les comptes de toute la session.
- Il s'arrête aussi de lui-même quand il n'y a plus rien à proposer, et quand le téléphone ne répond
  plus (débranché, ou verrouillé : gardez son écran allumé). Un téléphone verrouillé montre à Windows
  une liste vide : `mh` ne la prend jamais pour des photos supprimées.

Seuls les fichiers affichés sur la page peuvent quitter le téléphone : une photo prise entre-temps
attend le prochain `mh import --phone`. Lister le téléphone prend environ 30 s par 1 000 fichiers, à
chaque tour.

## Options

| Option | Ce qu'elle fait |
|---|---|
| `DOSSIER` | Le dossier d'où importer (chemin de l'hôte), au lieu de vos dossiers de sauvegarde : une carte SD, un disque USB. Seulement lu pour ce passage, jamais ajouté à `mh`. |
| `--to CHEMIN` | Dossier qui reçoit les copies (chemin de l'hôte) ; par défaut : `From <source>` dans votre premier dossier de photos. |
| `--pick` | [Les fichiers en photos d'abord](#les-voir-dabord--mh-import---pick), copiés depuis la page. |
| `--yes`, `-y` | Copier sans demander. |
| `--backup CHEMIN` | Le dossier de sauvegarde d'où importer, s'il n'est pas dans `config.toml` (`mh` passe les vôtres). |
| `--phone` | Un téléphone en USB au lieu d'un dossier, Windows seulement : le `mh` de PowerShell copie lui-même ses nouvelles photos ([plus haut](#depuis-un-téléphone--mh-import---phone)) ; avec lui, `--only <dossier de DCIM>` et `--free`. |
| `--since PÉRIODE` | Seulement les fichiers d'une période : `today`, `week`, `month`, `all` ou un jour (`2026-10-29`), selon la date de leur nom, sinon leur date de modification. Par défaut : tous les fichiers d'un dossier ; avec `--phone`, depuis le dernier import. |

## Bon à savoir

- **Un NAS avec un ancien SMB** : Docker Desktop ne lit un NAS qu'en SMB 3. Si `mh` dit que le NAS
  propose une version plus ancienne, dans DSM (Synology) : *Panneau de configuration → Services
  de fichiers → SMB → Paramètres avancés → Protocole SMB maximum : SMB3*.
- **Le NAS éteint** : `import` le dit ; l'audit continue sans lui.
- **Les noms des nouveaux lieux, en ligne, seulement si vous dites Oui** : après les copies,
  quand les nouvelles photos ont été prises là où aucun de vos lieux ne couvre, `import` demande
  *2 nouveaux lieux trouvés. Chercher leurs noms en ligne (OpenStreetMap) ?* La réponse est
  **Non** sauf si vous tapez `y` ; alors une position par groupe de photos, arrondie à environ
  100 m, est envoyée à `[places] nominatim_url` (une requête par seconde), et les noms trouvés
  (*Kasteel Den Halder*) sont gardés dans `/cache` : le [diaporama](slideshow.md) les affiche
  sur la télé, et un lieu déjà demandé ne l'est plus jamais. `[places] reverse_lookup =
  "never"` (ou un `nominatim_url` vide) ne demande jamais ; `"always"` ne demande plus ; la page
  [places](places.md) le change (*Après un import, nommer en ligne les lieux des nouvelles
  photos* : demander, toujours, jamais), enregistré dans `config.toml` et relu. Avec
  `--yes`, personne n'est là pour dire Oui : rien n'est envoyé. C'est la seule fois où une
  position de vos photos quitte votre PC, et jamais sans votre accord.
- **Sûr** : refusé sans journal, ou avec vos dossiers de photos en lecture seule, comme toute
  commande qui modifie des fichiers.

## Pour aller plus loin

- [Comparer une sauvegarde ou un ancien disque](../clean/05-choose-the-kept-copy.md#comparer-une-sauvegarde-ou-un-ancien-disque)
- [Plusieurs dossiers](../start/03-several-folders.md)

## L'aide intégrée

<details>
<summary><code>import --help</code></summary>

<!-- capture: help-import.txt -->
```text
 Utilisation : media-hygiene import [OPTIONS] [folder]

 Copie dans vos photos ce qu'un dossier est seul à contenir (votre NAS, un
 disque USB, une carte SD), jamais ce que vous avez mis de côté ou supprimé
 avant ; chaque copie prouvée (journalisée, annulable).

╭─ Arguments ──────────────────────────────────────────────────────────────────╮
│   folder      DOSSIER  Dossier d'où importer (chemin de l'hôte) : votre NAS, │
│                        un disque USB, une carte SD, un ancien disque ;       │
│                        seulement lu. Par défaut : vos dossiers de            │
│                        sauvegarde.                                           │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --to             DOSSIER      Dossier qui reçoit les copies (chemin de       │
│                               l'hôte) ; par défaut : « From <source> » dans  │
│                               votre premier dossier de photos (From NAS,     │
│                               From E), ses dossiers gardés en dessous.       │
│ --yes    -y                   Copier sans demander d'abord.                  │
│ --phone                       Un téléphone en USB au lieu d'un dossier :     │
│                               Windows seulement, le mh de PowerShell copie   │
│                               lui-même ses nouvelles photos ; --free fait    │
│                               ensuite de la place dessus.                    │
│ --since          PÉRIODE      Seulement les fichiers d'une période : today,  │
│                               week, month, all ou un jour (2026-10-29),      │
│                               selon la date de leur nom, sinon leur date de  │
│                               modification. Par défaut : tous les fichiers   │
│                               d'un dossier ; avec --phone, depuis le dernier │
│                               import.                                        │
│ --pick                        Voir d'abord les fichiers en photos dans le    │
│                               navigateur : écartez ceux que vous ne voulez   │
│                               pas, puis copiez depuis la page.               │
│ --port           PORT [x>=1]  Port de la page. docker run le publie sous le  │
│                               même numéro sur votre ordinateur, par exemple  │
│                               -p 127.0.0.1:9000:9000 pour --port 9000. Par   │
│                               défaut :  port dans config.toml, 8088.         │
│ --help   -h                   Affiche ce message et quitte.                  │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Avancé : dossiers (remplacent folders.* de config.toml) ────────────────────╮
│ --backup        DOSSIER  Une sauvegarde ou un ancien disque : comparé,       │
│                          jamais modifié. Dit ce qui lui manque et ce que lui │
│                          seul contient. Répétable.                           │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [Toutes les commandes](../reference-commands.md) · [Documentation](../README.md)
