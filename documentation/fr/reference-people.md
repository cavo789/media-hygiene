# Les personnes

[Documentation](README.md) › Référence · 🇬🇧 [English](../en/reference-people.md)

`people` trouve les **visages** de vos photos, regroupe ceux qui se ressemblent, et montre les
groupes dans votre navigateur : sans doute une personne par groupe. Il lit les photos que les
audits ont listées, depuis le cache : lancez d'abord un [audit](start/01-first-audit.md), avec
`/cache` monté ([étape 2](start/02-keep-the-cache.md)). Les visages restent **dans le cache**,
sur votre ordinateur.

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\config:/config" `
  -p 127.0.0.1:8088:8088 `
  cavo789/media-hygiene --locale fr people
```

```text
🔒 Lecture seule : vos photos et vidéos ne sont pas touchées.
🔒 Les visages sont des données personnelles : ils restent dans le cache (/cache), rien n'est
envoyé nulle part. 'people --forget' les supprime tous.
Téléchargement des deux modèles de visages dans le cache, une seule fois (39 Mo) : ils tournent
sur cet ordinateur, rien de vos photos n'est envoyé.
2 000 photos sur 2 000 à analyser ; les prochaines exécutions n'analysent que les nouvelles.
✅ 2 000 photos analysées : 1 436 visages, 0,21 s par photo.
✅ 1 436 visages dans 2 000 photos : 37 groupes de visages semblables, les plus grands 212, 140,
96, 51, 33 ; 288 vus une seule fois.
Laissés de côté : 301 visages de moins de 40 pixels, 64 plus flous que 30.
✅ Nommés : Chloé : 412 photos, Manon : 236 photos.
✅ Visages prêts, ouvrez http://127.0.0.1:8088/ dans votre navigateur pour les nommer ; chaque
nom est enregistré aussitôt dans config.toml. Ctrl+C l'arrête ; les photos ne sont pas modifiées.
```

La page montre d'abord les personnes déjà nommées, puis les groupes, du plus grand au plus petit,
quelques dizaines de visages chacun ; un clic sur un visage ouvre sa photo. **Tapez un nom** sur
un groupe pour le nommer (ci-dessous). Les photos ne sont jamais modifiées : les noms vont dans
votre `config.toml` (`/config`). Sans `/config` monté, la page montre les groupes et les noms
déjà donnés, et n'en enregistre aucun.

## Nommer les groupes

![La page des personnes : le plus grand groupe nommé Chloé, le nom relu dans config.toml en haut de la page, ses sept visages en dessous ; puis le groupe 2 et le groupe 3, pas encore nommés, chacun avec son champ pour taper un nom et ses boutons pour nommer, nommer avec d'autres ou ignorer le groupe](images/people.webp)

| Sur un groupe | Ce que ça fait |
|---|---|
| Taper un nom, puis Entrée | Les visages montrés (quelques dizaines, répartis dans le groupe) sont confirmés comme ceux de cette personne : ils s'affichent sous **✓ vérifié**. Les autres visages du groupe, et ceux qui leur ressemblent, s'affichent sous **attribué**. Pour vérifier chaque visage d'un groupe avant de le nommer, cliquez sur **et N visages de plus**. Les noms déjà donnés sont proposés pendant la frappe. Un deuxième groupe nommé comme une personne existante **s'ajoute** à ses visages : un enfant à tous les âges. |
| Choisir (`x`), puis nommer | Nommer plusieurs groupes d'un coup : la même personne coupée en deux groupes. |
| × sur un visage | Ce visage est celui de quelqu'un d'autre : il est **marqué**, grisé et encadré de rouge, et reste à sa place (rien ne bouge ; ↺ le remet). Le prochain bouton du groupe enregistre les marques avec ce qu'il fait : le nom, *Oui, ces N visages sont …*, ou *Pas … : retirer ces N visages*. Un visage marqué ne reçoit plus jamais ce nom. |
| ✎ sur un visage, Ctrl+clic, Maj+clic | **Nommer un visage, ou quelques-uns**, pas tout le groupe : ✎ choisit ce visage seul, Ctrl+clic ajoute ou retire un visage, Maj+clic une série de la section (un simple clic ouvre toujours la photo en grand). Une ligne demande alors *Pas Chloé, ces N visages sont… [nom]* : tapez ou choisissez une personne, existante ou nouvelle. Un seul enregistrement confirme les visages comme les siens et les retire du groupe où ils étaient, relu dans `config.toml`. La grande vue offre la même ligne pour le visage affiché, puis passe au suivant ; son **👤 Identifier quelqu'un** ouvre [`person`](commands/person.md) sur cette photo, et la ligne en dessous liste chaque visage de la photo, chacun nommé d'un clic, comme dans chaque grande vue. Les autres visages qui ressemblent à ceux nommés sont ensuite proposés à cette personne : nommer quelques visages de Manon tire les autres hors du groupe de Chloé. |
| 📁 sur un visage, 📁 Afficher les N visages dont le dossier ou le fichier nomme … | Le dossier ou le nom de la photo contient le nom d'une personne nommée (*Avril 2004 - Manon 5 mois*, *Petite Manon.png* ; mots entiers, sans tenir compte des majuscules ni des accents) et le visage est **seul sur sa photo** (sur une photo de groupe, le dossier dit qui est là, pas quel visage est cette personne) : le visage affiche **📁 Manon**, en rouge quand ce n'est pas le nom de la section. Parmi les visages affichés, une section offre d'abord **📁 Afficher les N visages dont le dossier ou le fichier nomme Manon** pour son propre nom : la section n'affiche plus que ces visages, choisis, et **✓ Oui, ces N visages sont Manon** les confirme. Puis, pour les autres noms, **📁 Afficher les N visages dont le dossier ou le fichier nomme Chloé : pas Manon ?** : ces visages seulement, choisis, *Chloé* tapé dans *Pas Manon, ces N visages sont…* ; vérifiez-les, puis Entrée. Le bouton parcourt **tous les visages du groupe**, pas seulement ceux affichés (ils se chargent au premier clic) : fait une fois, il ne revient pas pour les mêmes visages. Dans cette vue, les boutons du groupe (*Oui, ces 60 visages sont…*) attendent, pour que rien n'agisse sur des visages que vous ne voyez pas ; **×** sur un visage le retire du compte, et la confirmation l'enregistre comme *pas Manon*. **✕ Afficher tous les visages** revient en arrière. Un indice seulement : rien n'est nommé d'après un chemin sans ce clic. |
| S M L XL, ◀ | Dans la barre (S M L XL) et au bord du panneau de gauche (la poignée ◀), comme sur chaque page de photos ([`library`](commands/library.md), [`person`](commands/person.md), les revues) : la taille des visages (XL pour reconnaître les jeunes enfants) et la colonne de gauche masquée, retenus dans ce navigateur. |
| Ignorer (`i`) | Des inconnus, des affiches, des statues : le groupe n'est plus montré, ni les visages qui lui ressemblent. |
| Oui, ces N visages sont … (`y`) | Sur une section **attribué** : les visages affichés sont ceux de cette personne. Ils passent dans **✓ vérifié**, et les suivants s'affichent : retirez les mauvais avec ×, confirmez, recommencez. Une section attribué vide n'est pas affichée. |

Le clavier suffit : ↑ ↓ (ou `j` `k`) passent d'un groupe à l'autre, Entrée tape un nom. Chaque
changement est écrit dans `config.toml`, puis **relu dans le fichier** et affiché en haut de la
page (« Enregistré dans config.toml, relu : Chloé, 58 visages confirmés. »). `config.toml` liste
les personnes ; les visages de chacune sont dans un fichier à elle, dans le dossier `people` à
côté, pour que `config.toml` reste court quel que soit le nombre de visages confirmés :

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
    {path = 'C:\Photos\2008\IMG_0042.jpg', id = "d41c88e07a9b3f10:1904210", face = 1},  # retirés avec ×
]
```

Chaque visage désigne sa photo de trois façons : `path`, où elle est sur votre PC ; `id`, le
début de son SHA-256 et sa taille, ce à quoi media-hygiene se fie ; `face`, son numéro dans la
photo. `sort`, `undo` et la quarantaine réécrivent `path` aussitôt ; un dossier renommé dans
l'Explorateur est retrouvé par son `id` à la fin de l'audit suivant (`audit`, `import`, ou celui
de la page d'accueil), entre copies identiques celle du même nom de fichier. Une photo modifiée
depuis est une autre photo : ses visages perdent leur nom. Les visages encore écrits
`"/data/c/…#0"` (avant cette version) se chargent tels quels et reçoivent leur `id` à l'audit
suivant ; au-delà de 50 photos que le cache n'a pas lues, cet audit le dit d'abord
(*N photos nommées lues une fois…*).

Les visages des inconnus vont dans `people/ignored.toml` ; ceux laissés sans nom par une **×**
sur un nom deviné à tort, dans `people/unguessed.toml` (aucun nom ne leur est deviné ; en
nommer un l'en retire). Gardez le dossier `people` avec
`config.toml` quand vous le copiez ou le sauvegardez : un fichier manquant arrête l'exécution
suivante, avec la ligne à corriger. Un `config.toml` écrit avant cette version, les visages en
ligne, se charge toujours ; la page les déplace dans les fichiers au premier enregistrement.

Chaque visage est écrit par sa photo et son numéro dans la photo, jamais par son groupe : un
nouveau regroupement (de nouvelles photos, un autre `similarity`) garde tous les noms. Les autres
visages reçoivent le nom du **visage confirmé le plus proche**, s'ils lui ressemblent assez
(`similarity`) ; en dessous, ils restent sans nom. Ces visages **attribués** comptent pour
`library` et `classify` comme les vérifiés : la page les montre à part pour que vous les
vérifiiez.

## Les retrouver : `library`

Une fois nommées, les personnes sont des mots de [`library`](commands/library.md), sans rien
lancer d'autre :

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges -v "C:\Photos:/data/c/Photos:ro" -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\config:/config" `
  cavo789/media-hygiene --locale fr search Chloé montagne
```

`Chloé montagne` trouve les photos avec Chloé où « montagne » vient de n'importe quelle source
(dossier, ville, ce que le modèle de vision a vu) ; `person:chloe` cherche parmi les personnes
seulement (la casse et les accents ne comptent pas) ; `person:"Mamie Jeanne"` est un nom de deux
mots. Un nom que personne ne porte encore est signalé en une ligne : nommez d'abord le groupe
dans la page.

Dans la page de recherche, un clic sur un nom sous une photo dit **pourquoi** la photo le porte :
*confirmé par vous* (un visage que vous avez nommé dans la page des personnes, un visage de
référence), ou *proche d'un visage que vous avez confirmé* : le visage de la photo et cette
référence sont alors montrés côte à côte, avec le score, par exemple *ressemblance 0,41, un nom
est donné à partir de 0,36 (`[people] similarity`)*. Le score est la ressemblance des deux
visages (cosinus, de 0 à 1) : plus il est haut, plus c'est sûr. Un visage juste au-dessus du
seuil est celui à vérifier ; quand une autre personne est proche aussi, le panneau le dit.
**Oui, c'est …** confirme le visage (il devient une référence lui aussi), **Pas …** lui retire
le nom, comme la ×. Quand beaucoup de noms juste au-dessus du seuil sont faux, montez un peu
`similarity` (`0.40`, puis `0.45`) : moins de visages reçoivent un nom, et moins de faux.

## Les ranger : une règle `person`

Une fois nommées, les personnes peuvent aussi ranger les photos : une règle `person` de
`classify` ([tri, étape 6](sort/06-write-down-what-you-know.md#les-personnes)) donne une catégorie
aux événements où quelqu'un apparaît.

```toml
[[classify.rules]]
name = "Avec Chloé"
match = "person"
names = ["Chloé"]
category = "Personnes/Chloé"
```

Un événement va à la règle quand au moins **10 %** de ses photos montrent Chloé
(`min_share = 10` : c'est peut-être elle qui prend les photos) ; une photo hors de tout
événement y va quand elle la montre. `names = ["Chloé", "Manon"]` prend les événements avec
l'une ou l'autre ; ajoutez `all = true` pour ceux avec les deux. Les noms sont ceux de la page :
les visages confirmés, et les visages assez proches d'eux (attribués), comme `library` les
trouve. Un nom que personne ne porte encore arrête `classify` avant toute
lecture, et nomme la règle.

Tout le chemin, du premier `people` aux dossiers triés, pas à pas : [tri, étape
10](sort/10-sort-by-person.md).

## Pendant l'audit : `audit --people`

`audit --people` lance l'audit, puis compte les photos dont les visages n'ont pas encore été
cherchés, en mesure quelques-unes sur votre ordinateur, dit combien de temps prendra le reste,
et **demande** avant de continuer. `--yes` ne demande pas ; sans terminal (pas de `-it`), rien
n'attend : l'audit se termine sans les visages. Aucune page ne s'ouvre : lancez ensuite `people`
pour voir les groupes ; quand il n'y a ni copie à nettoyer ni rafale à trier, 👉 *Et maintenant*
en donne la commande complète. `[people] with_audit = true` le fait à chaque audit.

## Comment ça marche

| Étape | Ce qui se passe | Où |
|---|---|---|
| Trouver | YuNet (OpenCV Zoo, licence MIT) trouve chaque visage : un cadre et cinq points (yeux, nez, bouche). | Votre ordinateur |
| Décrire | SFace (OpenCV Zoo, licence Apache 2.0) transforme chaque visage, redressé, en 128 nombres : des nombres proches, sans doute la même personne. | Votre ordinateur |
| Regrouper | Les visages aux nombres assez proches sont regroupés, à nouveau à chaque exécution, en quelques secondes : un nouveau réglage regroupe autrement sans rien analyser à nouveau. | Votre ordinateur |
| Montrer | La page découpe chaque visage dans sa photo quand votre navigateur le demande ; rien n'est écrit. | `127.0.0.1` seulement |

Chaque photo est analysée **une seule fois** : les exécutions suivantes n'analysent que les
photos nouvelles ou modifiées. Ctrl+C s'arrête entre deux photos et garde ce qui est fait. Les
vidéos ne sont pas encore analysées. Une grande collection prend du temps la première fois :
mesurez d'abord (ci-dessous).

Les visages servent une fois de plus : dans une série de rafale que `people` a entièrement
regardée, la ⭐ de [la revue des rafales](clean/10-review-bursts.md) va à la photo dont les
visages sont les plus nets.

## Votre vie privée

Les nombres qui décrivent un visage sont des **données biométriques**, le type de données
personnelles le plus sensible (RGPD, article 9). L'outil les traite comme telles :

- ils restent dans l'index du cache (`/cache`), jamais dans vos photos, jamais dans les rapports ;
- rien n'est envoyé nulle part : les modèles tournent sur votre ordinateur, la page n'est servie
  que sur `127.0.0.1`, et les visages qu'elle montre sont découpés dans les photos à la demande,
  jamais enregistrés ;
- la télémétrie de la bibliothèque ONNX Runtime, qui fait tourner les modèles, est active par
  défaut dans ses versions officielles (elle le dit dans son `Privacy.md`) : nous la coupons
  (`ORT_DISABLE_TELEMETRY`) depuis novembre 2026, pour que cette promesse tienne ;
- le seul accès au réseau est le **téléchargement, une seule fois, des deux modèles** depuis
  OpenCV Zoo sur GitHub, vérifiés par leur SHA-256. Il n'envoie rien de vos photos. Sans réseau,
  l'erreur nomme les deux fichiers à enregistrer à la main dans le dossier `models` du cache ;
- les noms sont dans votre `config.toml`, en texte : les visages qu'ils nomment y sont écrits par
  photo et numéro, jamais sous forme de nombres qui décrivent un visage ;
- **`people --forget`** supprime tous les visages du cache (leur place dans le fichier est
  écrasée), puis relit l'index pour montrer qu'il n'en reste aucun. Il demande ensuite si les
  noms de `config.toml` partent aussi, et relit le fichier pour le montrer.

## Mesurer d'abord : `--sample`

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges -v "C:\Photos:/data/c/Photos:ro" -v media-hygiene-cache:/cache `
  cavo789/media-hygiene --locale fr people --sample 200
```

`--sample N` analyse N photos prises au hasard, affiche le temps par photo et l'estimation d'une
exécution complète, puis s'arrête. Les visages trouvés sont gardés : l'exécution complète repart
de là.

## Un dossier d'abord : `--path`

`--path "C:\Photos\2019"` n'analyse et ne regroupe que les photos sous ce dossier (chemin de
l'hôte, tel que vous l'avez monté) ; à répéter pour plusieurs dossiers.

## Réglages : `[people]`

| Réglage | Par défaut | Sens |
|---|---|---|
| `similarity` | `0.363` | À quel point deux visages doivent se ressembler (cosinus, de 0 à 1) pour être la même personne. Plus haut : des groupes plus nombreux et plus petits ; plus bas : des personnes mélangées. `0.363` est la valeur documentée de SFace. |
| `min_face` | `40` | Les visages plus petits que ce nombre de pixels (petit côté de leur cadre) sont laissés de côté : trop petits pour être reconnus. |
| `min_sharpness` | `30` | Les visages plus flous sont laissés de côté : un visage flou s'éloigne du même visage vu net. |
| `with_audit` | `false` | `true` : chaque `audit` cherche aussi les visages, après avoir demandé, comme `audit --people`. |
| `videos` | `false` | `true` : les visages sont aussi cherchés dans les vidéos, sur cinq images de chacune (de 10 % à 90 % de sa durée) ; une personne vue sur plusieurs images compte une fois. Environ une seconde par vidéo, quelques fois le temps d'une photo. *Identifier quelqu'un* montre alors les visages d'une vidéo comme ceux d'une photo. |
| `ignored`, `[[people.person]]` | aucun | Écrits par la page : les visages ignorés, et pour chaque personne son nom, ses visages confirmés (`faces`) et ceux qui lui ont été retirés (`rejected`). |

Ils choisissent quels visages sont regroupés, et comment : les changer ne fait rien analyser à
nouveau. `min_face` et `min_sharpness` décident quels visages comptent **tout court**, pas
seulement lesquels sont regroupés : un visage laissé hors de la page n'est le visage de personne
(dans `library`, `classify`, l'inventaire, les fichiers XMP), aucun nom n'est donc donné que vous ne
puissiez voir et corriger ; un visage que vous avez confirmé garde son nom. Pour essayer une autre valeur une fois :
`-e MEDIA_HYGIENE_PEOPLE__SIMILARITY=0.45`.

## Pas encore là

- Une colonne dans l'inventaire ; les noms dans les fichiers compagnons `.xmp`.
- Les visages des vidéos.

Pour **retrouver** les photos de quelqu'un, un gestionnaire de photos comme Immich le fait déjà
bien ; `people` est là pour les **ranger** selon qui y figure, avec `classify` et `sort`.
