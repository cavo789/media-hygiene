# Comment vos photos restent en sécurité

[Documentation](README.md) › Référence · 🇬🇧 [English](../en/reference-safety.md)

Avant de toucher à des photos de famille, tout le monde se pose la même question : *puis-je en
perdre une ?* Cette page y répond simplement : quelles commandes ne touchent jamais à vos photos,
lesquelles agissent et comment elles restent réversibles, et la seule commande qui efface.

## Notre promesse : ces commandes ne modifient jamais vos photos

Nous le garantissons : quand vous lancez l'une de ces commandes, vos photos et vidéos ne sont
**jamais modifiées, déplacées ni supprimées**.

| Commande | Ce qu'elle écrit, et où |
|---|---|
| `audit`, `crosscheck` | Le rapport HTML (`/reports`) et le cache (`/cache`). |
| `classify` | La proposition et son classeur (`/reports`), le cache. |
| `review`, `library` (🗂 Événements) | Vos choix, dans un petit fichier `.json` à côté du rapport (`/reports`). |
| `places` | Les lieux que vous nommez, dans `config.toml` (`/config`). |
| `inventory` | Le classeur (`/reports`), lu dans le cache seul. |
| `tags`, `people` | Les mots et les visages, dans le cache (`/cache`) : jamais dans vos photos. |
| `library` | Les petits aperçus de sa page, dans le cache (`/cache`). |
| `history`, `reports`, `config`, `status`, `launcher` | Rien dans vos dossiers (`reports --prune` ne supprime que d'anciens rapports). |

Toutes fonctionnent avec vos dossiers de photos montés **en lecture seule** : ajoutez `:ro` à
leur `-v` (`-v "C:\Photos:/data/c/Photos:ro"`). Ce n'est alors plus seulement notre promesse : le
système lui-même refuse toute modification. Leur `--help` commence par *Lecture seule*, et celles qui
lisent vos photos le disent avec 🔒 en démarrant.

## Rien n'est effacé tant que vous ne lancez pas `purge`

Les commandes qui agissent sur vos fichiers n'effacent jamais rien, et chacune peut être annulée :

- **`sort`** déplace les fichiers là où le classeur le dit. Sur un même disque, un déplacement
  est un simple renommage : rien n'est copié, aucune place n'est prise.
- **`album`** ne fait qu'ajouter des seconds noms (liens physiques) ; aucune photo n'est copiée,
  déplacée ni supprimée.
- **`xmp`** n'écrit que de petits fichiers compagnons `.xmp` à côté des photos, jamais une photo ;
  celui d'une autre application est copié en quarantaine avant d'être complété.
- **`clean`** déplace les copies en trop en quarantaine, chacune comparée octet par octet avec la
  copie gardée juste avant. Leur place est libérée par `purge`, une fois que vous avez vérifié.
- **`clean --decisions`** peut aussi remplacer une copie par un second nom du fichier gardé (un
  lien physique), pour une [paire qui garde les deux noms](clean/12-decide-pair-by-pair.md#garder-les-deux-noms--un-lien) :
  même comparaison octet par octet d'abord, et le nom ne manque jamais.
- **`undo`** remet les fichiers d'une exécution là où ils étaient.

**`purge` est la seule commande qui efface** : elle vide la quarantaine, pour de bon, après vous
avoir dit combien de fichiers et quelle place, et vous l'avoir demandé. D'ici là, `undo` remet
tout en place.

**Sur un téléphone, `mh import --phone --free` supprime**, et seulement ce que vous avez coché sur sa page :
chaque fichier est d'abord copié à nouveau depuis le téléphone et prouvé (SHA-256) égal à ce que
le PC détient ; un fichier qui diffère reste sur le téléphone. Une suppression par USB est
définitive sur le téléphone (pas de corbeille), et `undo` ne peut pas remettre un fichier sur un
téléphone : [libérer le téléphone](commands/import.md#libérer-le-téléphone--mh-import---phone---free).

Besoin de la place tout de suite ? `clean --delete` supprime les copies en trop au lieu de les
déplacer, après la même comparaison octet par octet. La copie gardée reste, donc rien n'est
perdu : `undo` reconstruit chaque copie supprimée à partir d'elle. Les fichiers vides (0 octet)
sont supprimés aussi : ils ne contiennent rien.

## Les filets de sécurité, toujours actifs, sans coût en place

- **Les commandes en lecture seule**, et `:ro`, imposé par le système.
- **Jamais par-dessus un autre fichier.** Un déplacement, une copie ou une annulation ne remplace
  jamais un fichier : si un fichier est apparu à la destination entre-temps, l'action est refusée,
  et les deux fichiers restent tels quels.
- **Vérifié deux fois.** Une copie est comparée à la copie gardée juste avant d'être mise de
  côté ; un déplacement d'un disque à l'autre est copié, prouvé identique (SHA-256), et seulement
  alors retiré de son ancien emplacement.
- **Le journal.** Chaque action est notée *avant* et *après* : une interruption ne fait jamais
  perdre le fil, et `undo` annule n'importe quelle exécution.
- **La quarantaine.** Ce que `clean` met de côté y attend, intact, jusqu'à votre `purge`.
  [`push`](commands/push.md) ne la copie pas : un fichier mis de côté qui n'est pas une copie
  exacte (un quasi-doublon, une photo de rafale, un fichier inutile) n'existe nulle part ailleurs,
  et `purge`, `push`, la page *Place sur le disque* et la carte de la page d'accueil disent combien.
  Un fichier envoyé avant d'être mis de côté est compté à part, *seulement sur le NAS*, jusqu'à
  ce que le push suivant déplace cette copie dans `.removed` (vidé après
  `[push] keep_removed_days` : jamais compté comme une copie).
- **Vos réglages gardent leurs versions précédentes.** Chaque enregistrement de `config.toml`,
  du fichier d'une personne ou d'un événement, ou d'`albums.json` copie d'abord le fichier qu'il
  remplace dans `.history/` (`C:\Users\<vous>\media-hygiene\config\.history\`, et à côté
  d'`albums.json`) : les 20 dernières de chacun, 30 jours au plus. Pour en reprendre une :
  ⚙ Réglages, *Versions* : chaque fichier, ses versions avec les clés que chacune a changées,
  *Restaurer celle-ci* ; le fichier est relu depuis le disque et affiché, et le *Annuler* du
  bandeau (ou Ctrl+Z) remet ce qu'il contenait (une restauration est elle-même gardée comme
  version).
- **Les dossiers de l'outil restent hors de vos photos.** Un dossier de quarantaine, de journal,
  de cache ou de rapports placé dans un dossier de photos (ou autour) est refusé, avec la façon
  de le monter autrement.

## Un fichier abîmé par le disque

Un disque peut abîmer un fichier sans changer sa taille ni sa date (un secteur défaillant, un
mauvais câble USB) : l'audit, qui fait confiance à ce qui n'a pas changé, continue de dire
*correct*. L'étape `reread` d'[`upkeep`](commands/upkeep.md) (`mh audit --reread`) relit en entier
les fichiers lus il y a le plus longtemps, `reread_gb` par passage (20 Go par défaut, dans
`[routine]` de `config.toml`) : réglez-le à peu près sur la taille de votre photothèque divisée
par le nombre de passages dans l'année, pour que chaque fichier soit relu environ une fois par
an. Un fichier dont le contenu a changé sans que sa taille ni sa date changent n'est jamais pris
pour une modification : il est listé comme *changé*, avec le jour où il a été trouvé, le dernier
jour où il a été lu correct, et où se trouve une bonne copie — un doublon, un dossier de
sauvegarde, la quarantaine (chacune relue en entier d'abord). Un programme qui réécrit une photo
et remet sa date ressemble à cela : regardez avant de restaurer. La carte *Mes photos sont-elles en
sécurité ?* de la page d'accueil ouvre leur page : chaque fichier abîmé à côté de sa bonne copie,
choisissez ceux à restaurer (les mêmes gestes que [`library`](commands/library.md)), *Restaurer ces
fichiers* ; chacun est relu depuis le disque, et le *Annuler* du bandeau (ou Z) remet les fichiers
abîmés. Une copie disparue ou changée entre-temps refuse son fichier, c'est dit, rien n'est
déplacé. Le chemin rapide, tous les fichiers d'un coup : `mh clean --repair` les liste à
nouveau, demande, copie la bonne copie à côté du fichier, la relit, déplace le fichier abîmé en
quarantaine et donne à la copie son nom et sa date ; `mh undo` remet le fichier abîmé.
[`push`](commands/push.md) ne remplace jamais une copie de la sauvegarde par un fichier trouvé
abîmé. Un fichier lu pour la première fois est comparé à ce que l'audit en a gardé (tout le
contenu pour un fichier qui a une copie, sinon ses 64 premiers et derniers Ko) : un changement
ailleurs est trouvé à partir de sa deuxième lecture.

## Mes photos sont-elles en sécurité ?

La page d'accueil et [`status`](commands/status.md) y répondent en une carte, lue sur le disque à
chaque fois, une ligne par filet de sécurité : 🟢 en ordre, 🟠 à regarder, 🔴 manquant, ⚪ inconnu
d'ici. Une ligne qui a un remède a son bouton sur la page (le téléphone montre la carte sans
boutons).

| Ligne | Verte quand |
|---|---|
| Une deuxième copie des photos | le dernier [`push`](commands/push.md) s'est terminé il y a moins de 30 jours. Les fichiers de vos dossiers de photos absents de la liste qu'il a gardée de cette copie sont comptés : ajoutés, modifiés ou déplacés depuis |
| La copie est hors de ce PC | sa cible est un NAS ou un autre disque que `C:` (inconnu tant qu'un push n'a copié aucun fichier) |
| La mémoire de l'outil | la dernière [`backup`](commands/backup.md) a moins de 30 jours, et sa copie sur le NAS (ou dans le dossier de `--to`) a été [relue](commands/backup.md#une-copie-hors-du-pc) après son écriture ; orange tant que la dernière archive n'est que sur ce PC |
| Le retour arrière | chaque exécution de la quarantaine a encore son journal, et chaque quarantaine est montée |
| En attente dans la quarantaine | elle est vide, ou plus récente que `[clean] purge_hint_days` ; les fichiers qui n'existent nulle part ailleurs sont comptés |
| Fichiers abîmés / Fichiers relus en entier | la relecture d'[`upkeep`](commands/upkeep.md) n'a rien trouvé ([plus haut](#un-fichier-abîmé-par-le-disque)) |
| Une restauration essayée | le dernier [`mh pull --try`](commands/pull.md#essayer-une-restauration) a fait revenir toutes les photos du dossier du dernier push, il y a moins de 180 jours ; rouge quand l'une n'est pas revenue |

## Une photo malveillante, et après

Un audit ouvre chaque photo et chaque vidéo, et certaines viennent d'un mail, d'une messagerie ou
d'un téléchargement. Un fichier peut être fabriqué pour exploiter un défaut du programme qui le
décode. `mh` limite ce qu'un tel fichier pourrait faire :

- **Rien ne sort** : `audit`, `clean`, `sort`, `purge`, `inventory` et les autres commandes
  qui n'ont besoin d'aucun service tournent **sans réseau** (`--network none`).
- **Vos photos ne peuvent pas être modifiées** par une commande qui ne fait que lire : elles sont
  montées en lecture seule.
- **Aucun privilège à exploiter** : le conteneur tourne avec un utilisateur ordinaire, sans aucune
  capacité Linux ni moyen d'en gagner, et avec un plafond de processus.

Ce qui garde le réseau : une commande qui sert une page (le navigateur ne pourrait pas l'atteindre
sinon), la page d'accueil et l'audit lancé depuis elle compris, et celles qui appellent un service :
`tags`, `classify` (pas avec `--no-describe`), `spots`, `people`, `audit --people`, `import`. Pour
les fichiers dont vous vous méfiez le plus, tapez `mh audit` dans la console plutôt que de le lancer
depuis la page.

Avec un `docker run` tapé à la main, les commandes de ces pages portent les deux mêmes options ;
ajoutez vous-même `--network none` pour un audit. En root dans WSL ou Linux (`id -u` répond 0),
ajoutez aussi `--cap-add DAC_OVERRIDE --cap-add FOWNER`, sinon l'outil ne peut pas écrire dans son
cache : `mh.sh` le fait tout seul.

## Qui peut ouvrir la page ?

- **Le PC, et chez vous les appareils que vous avez appairés** avec le code affiché sur le PC. Ils
  ne font que lire.
- **Un autre réseau** (chez les beaux-parents, à l'hôtel) : personne, tant que vous n'avez pas
  répondu *oui* sur le PC, pour cette session. `mh` reconnaît votre maison à sa box ; cela reste
  dans un fichier de votre PC.
- **Internet : jamais.** `mh` ne prend aucune adresse publique et n'ouvre aucun port sur votre box.
  N'en redirigez pas un vers lui : les pages sont faites pour le réseau d'une maison. Hors de chez
  vous, passez par votre propre VPN, demandé à chaque lancement :
  [`mh --lan --vpn`](commands/home.md#voir-vos-photos-hors-de-chez-vous).

## Les bonnes habitudes

- **Commencez petit.** Analysez un sous-dossier, regardez le rapport, puis élargissez.
- **Lisez le rapport avant `clean`** : les paires de dossiers d'abord, puis quelques groupes.
- **Mettez en pause la synchronisation cloud** (OneDrive, Google Drive, Dropbox, iCloud) pendant
  un nettoyage ou un tri : sinon chaque changement est recopié dans le cloud et sur vos autres
  appareils.
- **Le journal est sauvé par `mh backup`** : `undo` en a besoin, et l'archive en garde une copie
  hors du volume (sur le NAS aussi quand `mh push` a une cible). Le journal de chaque exécution
  est aussi copié à côté de son dossier de quarantaine (`quarantine\<exécution>.jsonl`, dans la
  quarantaine de chaque disque aussi) : `/journal` vidé, `undo` reprend d'abord cette copie
  (jamais par-dessus un journal), et `purge` l'efface avec l'exécution. Perdu malgré tout, `mh undo
  <exécution> --from-quarantine` remet les fichiers de la quarantaine d'après sa disposition (les
  copies effacées par un `clean --delete` ne peuvent pas revenir sans lui). Ne lancez `purge`
  qu'après avoir vérifié : il liste d'abord les fichiers mis de côté qui n'existent nulle part
  ailleurs, puis demande une seule fois.

Si vous le pouvez, une **sauvegarde sur un disque externe** est le filet de plus contre ce
qu'aucun logiciel ne peut empêcher : un disque qui lâche, une erreur faite en dehors de l'outil.
Elle est bienvenue, pas obligatoire.

## Qu'est-ce qu'un doublon ?

Uniquement des fichiers **identiques octet par octet**. L'outil compare d'abord les tailles, puis
une empreinte SHA-256 des premiers et derniers 64 Ko, puis une empreinte SHA-256 de tout le
contenu. En pratique, deux fichiers différents n'ont jamais le même SHA-256 : c'est bien moins
probable qu'une erreur de disque.

- **Le nom et la date ne comptent pas.** `IMG_1234.jpg` et `Marie et Paul.jpg` avec les mêmes
  octets sont des doublons. Deux `IMG_0001.jpg` au contenu différent n'en sont pas.
- **Se ressembler ne suffit pas.** Une copie redimensionnée, recompressée, pivotée ou dont les
  métadonnées ont changé est un autre fichier. L'audit la liste comme
  [quasi-doublon](clean/11-near-duplicates.md), mais `clean` n'y touche pas, sauf si vous le demandez
  avec `--tier near` (les groupes sûrs et ceux que vous avez décidés) ou `--tier near-all`, et
  alors il la déplace seulement en quarantaine.
- **Seuls les photos, fichiers RAW et vidéos** sont analysés, reconnus par leur extension. Les
  autres fichiers de vos dossiers de photos sont seulement [comptés et listés](clean/06-file-types.md#fichiers-qui-ne-sont-ni-des-photos-ni-des-vidéos)
  par l'audit : jamais déplacés.

## Chaque garantie, étape par étape

| Étape | Garantie |
|---|---|
| `audit` et les autres [commandes en lecture seule](#notre-promesse--ces-commandes-ne-modifient-jamais-vos-photos) | Montez vos dossiers avec `:ro` et le système lui-même interdit toute écriture. |
| Copie gardée | Choix déterministe : les [règles de choix](clean/05-choose-the-kept-copy.md#comment-loutil-choisit) donnent toujours le même résultat, et le rapport indique la règle qui a décidé. Vos [décisions dans le rapport](clean/12-decide-pair-by-pair.md) passent par-dessus. |
| Un fichier, deux chemins | Un dossier monté deux fois est refusé ; un fichier accessible par deux chemins (lien physique) n'est analysé qu'une fois, jamais comme doublon de lui-même. |
| Avant de mettre chaque copie de côté | La copie gardée doit encore exister, être un autre fichier (pas le même fichier vu par deux chemins) et être identique octet par octet ; sinon, la copie est ignorée. |
| Chaque action | Écrite dans le journal *avant* (`pending`) et *après* (`done`) : une interruption ne fait jamais perdre le fil. |
| Doublons | Déplacés en quarantaine ; `undo` les remet en place, `purge` libère leur place. Avec `clean --delete`, supprimés tout de suite ; `undo` les reconstruit depuis la copie gardée, date comprise, même d'un disque à l'autre. |
| Fichiers illisibles | Déplacés en quarantaine, jamais supprimés directement ; `purge` les supprime définitivement quand vous êtes sûr·e. |
| Fichiers que le disque ou le cloud n'a pas pu lire | Une lecture qui échoue (un disque débranché pendant l'audit, un lecteur réseau, un fichier OneDrive uniquement en ligne hors connexion) ne rend jamais un fichier « illisible » : il est listé comme *pas pu être lu cette fois*, jamais déplacé, et le prochain audit le relit. |
| Déplacements | Jamais par-dessus un autre fichier : un renommage atomique qui refuse un nom déjà pris, ou, d'un disque à l'autre, une copie dans un nouveau fichier, prouvée identique, avant que l'original ne parte. |
| Quasi-doublons | Photos et [vidéos réencodées](clean/11-near-duplicates.md#les-vidéos-aussi--les-copies-réencodées). Jamais touchés par défaut. Avec `--tier near`, déplacés en quarantaine (jamais supprimés) après vérification : la photo ou la vidéo gardée existe toujours, la copie est bien le fichier vu par l'audit. `undo` les remet en place. |
| Rafales | Jamais touchées par défaut. Les photos que vous [écartez avec `review`](clean/10-review-bursts.md) sont déplacées en quarantaine (jamais supprimées) par `clean --decisions`, après vérification : une photo gardée est toujours là, la photo écartée est bien le fichier montré par le tri. `undo` les remet en place. |
| Autres types de fichiers | Seulement s'ils sont demandés avec `--ext` : leurs copies sont déplacées en quarantaine (jamais supprimées), et les dossiers de logiciels (`.git`, `node_modules`, `AppData`, …) sont ignorés. |
| Fichiers compagnons | Jamais touchés à côté de leur photo. Un orphelin est déplacé en quarantaine (jamais supprimé) après vérification : inchangé depuis l'audit, et aucun fichier du même nom à côté de lui. `undo` le remet en place. |
| Paires qui gardent les deux noms | Seulement sur [votre décision](clean/12-decide-pair-by-pair.md#garder-les-deux-noms--un-lien), entre deux dossiers d'un même lecteur, jamais vers un dossier protégé. Chaque copie est comparée octet par octet avec le fichier gardé, puis un lien physique vers lui, fait sous un nom temporaire à côté de la copie, la remplace d'un seul renommage : le nom porte toujours la copie ou le lien. Journalisé ; entre deux disques, refusé. Un lien, c'est une photo sous deux noms : une retouche enregistrée sur place se voit sous les deux. `undo` refait du nom un fichier indépendant (une copie prouvée identique, sa date rendue), et laisse tel quel un nom qui n'est plus un lien. |
| Albums | [`album`](sort/12-albums.md) ne fait qu'ajouter des liens physiques (des seconds noms) dans son propre dossier, journalisés, jamais par-dessus un fichier ; toutes les analyses ignorent ce dossier. `undo` ne retire un nom de l'album que si l'original qu'il désigne est toujours là et est bien le même fichier ; sinon le nom reste, et `undo` dit pourquoi. |
| Fichiers compagnons XMP | [`xmp`](reference-tags.md#emporter-les-mots-avec-les-photos--xmp) n'écrit jamais dans une photo ni dans un dossier protégé. Chaque fichier compagnon est journalisé, écrit dans un fichier temporaire puis renommé (jamais par-dessus un fichier apparu), relu et analysé ; celui d'une autre application est complété (ses retouches gardées), ses octets précédents gardés en quarantaine. `undo` ne supprime ou ne remet un fichier compagnon que tant qu'il contient ce que l'exécution a écrit. |
| Fichiers inutiles de `sort` | Seuls les noms de `[sort] junk_files` (`Thumbs.db`, …) vont en quarantaine avec un dossier vidé ; un nom de photo, de vidéo ou de fichier compagnon y est refusé. |
| Libérer un téléphone | [`mh import --phone --free`](commands/import.md#libérer-le-téléphone--mh-import---phone---free) : seulement les fichiers cochés sur sa page, un fichier mis de côté jamais coché pour vous. Chacun copié à nouveau depuis le téléphone, son SHA-256 prouvé égal à un fichier de la photothèque encore là, à la copie de l'import ou à un contenu mis de côté avant (sinon gardé sur le téléphone) ; écrit au journal avant d'être déplacé hors du téléphone (sans fenêtre), le téléphone relu, la copie déplacée supprimée une fois égale. `undo` ne peut pas remettre un fichier sur un téléphone. |
| Les pages | Un nom de fichier, de dossier, d'album, de personne, de mot-clé ou de lieu, ou un champ EXIF, est toujours affiché comme du texte : un nom comme `<img onerror=…>` reçu avec une photo n'exécute rien. Chaque page n'exécute que les scripts envoyés avec elle (un code tiré pour chaque page, vérifié par le navigateur) : même un nom mal affiché ne pourrait pas agir à votre place. |
| Dossiers protégés | Jamais modifiés, quoi qu'il arrive. |
| Chaque groupe | Garde toujours au moins une copie. |

## Vérifiez vous-même

Le [rapport HTML](clean/04-html-report.md) est fait pour ça :

- Les **paires de dossiers** viennent en premier. Un badge signale un dossier qui est
  *entièrement une copie* d'un autre, et chaque paire a sa page qui liste toutes ses copies.
- Un **échantillon aléatoire** de groupes de photos est affiché avec des aperçus.
- **Vérifiez vous-même**, sur chaque groupe, donne une commande PowerShell `Get-FileHash`.
  Collez-la : chaque copie affiche le même SHA-256, calculé par Windows et non par media-hygiene.
- **`plan.csv`** liste chaque fichier du plan avec son SHA-256, prêt pour Excel.
- **[Un second avis](clean/13-second-opinion.md)** : Czkawka, un outil indépendant, compare ses
  résultats à ceux de media-hygiene, groupe par groupe.

## Recommandations

- **Vérifiez quelle copie reste.** Le fichier gardé conserve son nom et son dossier ; le nom d'une
  copie mise de côté est perdu une fois la quarantaine vidée. Ce n'est pas celle que vous voulez ?
  [Choisissez-la](clean/05-choose-the-kept-copy.md), puis relancez l'audit.
- Lisez aussi la [page de dépannage](reference-troubleshooting.md) : une vraie sauvegarde doit
  être exclue, et chaque dossier ne doit être monté qu'une fois.
