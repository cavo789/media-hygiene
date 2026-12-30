# `people` : trouver les visages, regrouper ceux qui se ressemblent, les nommer

[Documentation](../README.md) › [Commandes](../reference-commands.md) › `people` · 🇬🇧 [English](../../en/commands/people.md)

## En bref

**Retrouver les photos de quelqu'un par son nom, et les ranger selon qui y figure, sans qu'aucun
visage ne quitte votre ordinateur.**

`people` trouve les **visages** de vos photos, regroupe ceux qui se ressemblent (sans doute une
personne par groupe), et montre les groupes dans votre navigateur, les plus grands d'abord, où
vous les **nommez**. Ensuite, `search Chloé` trouve les photos de Chloé, et une règle `person`
de [`classify`](classify.md) les range. Les visages restent dans le [cache](../reference-glossary.md#cache), jamais envoyés nulle
part ; les noms vont dans votre `config.toml`.

**Quand** : après un audit lancé avec le cache, ou dans la foulée avec `audit --people` ; à
nouveau après de nouvelles photos : seules celles-là sont analysées. Depuis la page d'accueil, après la première
analyse, la page s'ouvre aussitôt sur les groupes déjà connus et analyse elle-même jusqu'à
1 000 nouvelles photos, avec leur progression et un bouton Arrêter ; les groupes sont gardés
dans le cache, sans être recalculés.
Les photos analysées par une version plus ancienne, dont la rotation reste à deviner ou dont
les visages plus lointains restent à ajouter, sont comptées à part (*N photos à regarder à
nouveau*), dans la console et sur la page : ce ne sont pas des nouvelles photos.

**Essayer** :

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -p 127.0.0.1:8088:8088 `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\config:/config" `
  cavo789/media-hygiene --locale fr people
```

## D'un coup d'œil

| | |
|---|---|
| IA locale | **Intégré** : les modèles de visages tournent sur le processeur, ni Ollama, ni carte graphique ([IA locale](../reference-ai.md)). |
| Vos photos | 🔒 Jamais modifiées : montez-les en `:ro`. |
| Il faut | Vos dossiers, `/cache` (en écriture : les visages y sont gardés), `/config` (en écriture, pour enregistrer les noms) et `-p 127.0.0.1:8088:8088`. |
| Écrit | Les visages et les deux modèles de visages (39 Mo, une fois), dans le cache ; les noms, dans `config.toml` ; les photos mises de côté, dans `decisions.json` de `/reports`. |
| Annuler | `people --forget` supprime tous les visages du cache, puis demande si les noms partent aussi (`--names` : ils partent sans question, le fichier précédent conservé dans `/config/.history/`). |
| Avec `mh` | `mh people` : le port est publié pour vous. |

## Lancer

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges -p 127.0.0.1:8088:8088 `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\config:/config" `
  cavo789/media-hygiene --locale fr people
```

Avec WSL ou Linux :

```bash
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges -p 127.0.0.1:8088:8088 \
  -v "/mnt/c/Photos:/data/c/Photos:ro" \
  -v media-hygiene-cache:/cache \
  -v "$HOME/media-hygiene/config:/config" \
  cavo789/media-hygiene --locale fr people
```

La première exécution télécharge les deux modèles de visages dans le cache, une fois. Chaque photo
est analysée une fois ; les exécutions suivantes n'analysent que les nouvelles. Il affiche ensuite
les groupes trouvés, les personnes déjà nommées et l'adresse de la page : un clic sur un visage
ouvre sa photo. Ctrl+C, ou fermer son onglet, l'arrête.

<!-- capture: people.txt|re:^✅| -->
```text
✅ 37 photos analysées : 14 visages, 0,08 s par photo.
✅ 17 visages dans 47 photos : 3 groupes de visages semblables, les plus grands
7, 5, 4 ; 1 vus une seule fois.
✅ Visages prêts, ouvrez http://127.0.0.1:8088/ dans votre navigateur pour les
nommer ; chaque nom est enregistré aussitôt dans config.toml. Ctrl+C l'arrête ;
les photos ne sont pas modifiées.
💡 La page ne s'ouvre pas ? docker run doit publier le même port des deux côtés,
avec -p 127.0.0.1:8088:8088.

✅ Page arrêtée ; rien n'a été modifié.
```

### Depuis la page d'accueil

Sur la page d'accueil (`mh`), le bouton **Dans cette page** à côté de `people` cherche les visages
sans la console. Il compte d'abord les photos dont le cache n'a pas encore les visages et le
temps que cela devrait prendre (une estimation tant qu'aucun passage n'a mesuré votre
ordinateur), puis demande : **Analyser maintenant**, **Analyser pendant 1 h** (il s'arrête tout
seul) ou **Pas maintenant**. Pendant l'analyse, la page montre les photos analysées, le rythme, le
temps restant et les visages de la dernière photo ; **Arrêter après cette photo** l'interrompt,
et le passage suivant reprend là où il s'était arrêté (les visages de chaque photo sont gardés
aussitôt dans le cache). La page des personnes montre ensuite les groupes. Seul le cache est
écrit : vos photos ne sont pas modifiées.

Une fois tous les visages trouvés, l'étape `people` elle-même ouvre les groupes **dans le serveur
même de la page d'accueil** (`/people/`) : pas d'attente, la page d'accueil continue. S'il reste
des visages à trouver, l'étape tourne comme avant dans la fenêtre de `mh` (sa barre de
progression, puis la page).

## Nommer les groupes

Dans la page, tapez un nom sur un groupe et appuyez sur Entrée : le nom est enregistré dans
`config.toml`, relu et affiché. `x` choisit plusieurs groupes à nommer d'un coup, × retire un
visage erroné, `i` ignore un groupe d'inconnus. Pour ne nommer que certains visages d'une section, choisissez-les
comme dans [les dossiers de `library`](library.md#parcourir-vos-dossiers), dans cette section :
Ctrl+clic en ajoute ou en retire un, Maj+clic une suite, un rectangle tiré sur les visages
prend ceux qu'il touche (Ctrl garde ceux déjà choisis), Ctrl+A tous les visages que montre la
section courante, Ctrl+I ou 🔀 *Inverser la sélection* les autres visages qu'elle montre (`i` seul
ignore toujours le groupe), ✎ ce visage seul ; puis *Ces N visages sont…* et le nom. Un simple clic
montre toujours la photo en grand. Chaque personne s'affiche ensuite deux fois au plus : **Chloé ✓ vérifié**, les visages que
vous avez confirmés, et **Chloé attribué**, les visages qui lui sont donnés parce qu'ils leur
ressemblent ; `y` confirme les visages attribués affichés, qui passent dans vérifié. Les
exécutions suivantes gardent tous les noms, et [`library`](library.md) retrouve les personnes par
leur nom : `search Chloé montagne`, `search person:chloe`. Les noms suivent les photos que
[`sort`](sort.md) déplace (et qu'`undo` remet en place) ; `config.toml` est mis à jour la
prochaine fois que la page enregistre un nom. Chaque nom est une entrée
`[[people.person]]` de `config.toml`. Détails :
[Les personnes](../reference-people.md#nommer-les-groupes).

Chaque titre replie ou déplie sa section (cliquez-le, ou `o`). Les sections **vérifiées**, déjà
faites, arrivent repliées : une ligne avec le nom, ✓, les nombres et une bande de quelques
visages, pour que le travail restant vienne en premier ; leurs visages ne sont chargés que quand
vous les ouvrez. La page retient dans ce navigateur ce que vous avez replié, personne par
personne ; Entrée sur une section repliée l'ouvre, puis va à son champ de nom.

Les personnes viennent par ordre alphabétique (`Chloé` avec `chloe`), chacune vérifiée puis
attribuée, puis les groupes sans nom, les plus grands d'abord : chaque nom donné là nomme le plus
de visages. Sur un grand écran, une colonne liste les personnes avec leurs nombres (✓ vérifiés,
attribués encore à confirmer, en gras tant qu'il en reste), et en dernier **Groupes sans nom
(n)** ; sur un téléphone, le champ **Aller à une personne** de la barre du haut tient la même
liste. Tapez quelques lettres (`/` atteint le champ), choisissez un nom : la page va à ses
sections et les ouvre ; **Montrer seulement cette personne** cache les autres jusqu'à Échap. La page a la disposition de toutes les pages de l'outil :
la liste à gauche avec les touches ⌨ dessous, une barre au-dessus des sections (ce qui reste,
**Prochain à faire**, le champ, la ligne relue du disque, **✅ Appliquer**). La personne choisie
reste dans l'adresse : un rechargement ou un favori y revient.

La barre du haut dit ce qui reste, relu du serveur après chaque changement : *À faire : 312
visages attribués (7 personnes) · 41 groupes sans nom (980 visages)*. **Prochain à faire** (`g`)
va à la prochaine section attribuée, puis au prochain groupe sans nom, et y place le focus ;
après `y`, la page avance d'elle-même : `y`, `y`, `y` parcourt le travail. **Seulement ce qui
reste** cache les sections vérifiées (la liste des personnes les atteint toujours).

Un groupe sans nom qui ressemble aux visages confirmés de quelqu'un le dit : **C'est Papy ?
(0.42)**, deux noms pour des frères et sœurs. Un clic (ou `y`) nomme le groupe ainsi, comme taper
le nom ; un visage retiré de quelqu'un ne compte jamais pour lui. Le nombre est la ressemblance,
de 0 à 1 : un indice montré dès 0,30, sous le `[people] similarity` qui attribue les visages.

## Retirer toutes les photos de quelqu'un

Pour oublier quelqu'un (un ex, par exemple), retirez les photos où il apparaît depuis le groupe
lui-même :

1. Cliquez sur **et N visages de plus** : la page montre tous les visages du groupe, pas
   seulement les quelques dizaines de l'échantillon. Retirez avec × chaque visage d'une autre
   personne : sa photo reste.
2. Cliquez sur **Mettre de côté ses N photos**. Le bouton attend que tous les visages soient
   affichés. Chaque photo où cette personne apparaît part, avec d'autres ou non. Rien n'est
   supprimé depuis la page : le choix est enregistré aussitôt dans `decisions.json` de vos
   rapports (`/reports`, monté par `mh`), relu sur le disque et affiché avec son nombre et sa
   taille. Les photos mises de côté quittent alors la page : ni affichées, ni comptées, jamais
   confirmées avec les autres. Leur section dit *N photos mises de côté, masquées* :
   **Afficher** les remontre, estompées, chacune avec ↺ pour reprendre celle-là ; **Retirer de
   la mise de côté** les reprend toutes. Il en va de même des photos mises de côté depuis une
   autre page ([`library`](library.md)), jusqu'à ce que `clean --decisions`
   les déplace.
3. Ouverte depuis la page d'accueil (`mh`), **Appliquer maintenant** lance
   [`clean --decisions`](clean.md), qui demande d'abord ; servie par l'accueil, la page reste ouverte
   et propose **↶ Annuler** de ce passage une fois fini, les fichiers étant alors recherchés là où ils
   étaient. Sinon, la commande le propose quand vous
   arrêtez la page. Il déplace les photos en quarantaine, journalisé ; [`undo`](undo.md) les
   remet, [`purge`](purge.md) libère la place.

**La page se souvient de la personne.** Mettre de côté les photos d'un groupe garde leurs
visages dans le cache, sans nom et sans les photos (rien ne va dans `config.toml`). À chaque
ouverture de la page, les photos qui ressemblent à cette personne viennent en premier, dans une
section à part : *N autres photos ressemblent à la personne mise de côté le <date>*, y compris
les visages d'aucun groupe (trop petits, trop flous, vus une seule fois). Elles sont montrées
pour que vous vérifiiez, jamais retirées toutes seules : × sur un visage dit *pas cette
personne*, retenu dans le cache, pour qu'il ne revienne plus pour elle (une autre personne mise
de côté peut encore le montrer) ; **Pas elle : ignorer ces N visages** le fait pour tous les
visages que la section montre, et la section disparaît. **Retirer aussi ces N photos
(quarantaine, annulable)** met les autres de côté : le prochain `clean --decisions` les déplace
en quarantaine, `undo` les ramène. Les visages ignorés restent listés, repliés, sous *N visages
ignorés pour la personne mise de côté le <date>* : ↺ en propose un de nouveau pour elle. Une photo ajoutée plus tard y
apparaît à l'ouverture suivante. Les visages restent après `clean` et `purge` ; reprendre les
photos (↺, **Retirer de la mise de côté**, ou `undo`) les oublie, avec les visages ignorés
pour cette personne, et `people --forget` les oublie avec tous les autres visages.

**Une photo à la fois.** Un visage que l'outil ne voit pas (de profil, flou, une photo penchée)
laisse sa photo dans la section de quelqu'un d'autre. Cliquez sur le visage : la grande vue
montre la photo avec **Mettre cette photo de côté** (ou la touche Suppr) ; la vue passe alors au visage
précédent (au suivant en début de liste). Retour arrière la reprend. C'est la même grande vue que dans `library` : ← → parcourent les visages de la
section, F plein écran, I le chemin de la photo, ? toutes les touches ; Échap, un clic à côté de
la photo ou le bouton Précédent du navigateur la ferme.

Le même `decisions.json` garde ce que [`library`](library.md#mettre-des-photos-de-côté) et
[`review`](review.md) ont mis de côté : un seul `clean --decisions` applique tout. Une photo
modifiée depuis votre choix reste en place.

## Les actions d'une personne : renommer, fusionner, mettre de côté, album

Chaque nom de la liste des personnes a un petit menu **⋯** (↓ l'ouvre, puis la lettre) :

- **✎ Renommer ou fusionner… (R)** : tapez le nouveau nom, puis *Vérifier* : la page dit
  ce qui va se passer avant de le faire. Un nom qui est déjà celui de quelqu'un (quelle
  que soit la casse) est une **fusion** : « Maria-Angelaela (12 visages) rejoint
  Maria-Angela (340 visages). 3 visages communs aux deux sont gardés une fois. » Un visage
  confirmé pour l'un et écarté pour l'autre est montré avec sa photo : coché, il reste
  confirmé ; décoché, ce n'est pas cette personne. Rien n'est écrit avant votre choix. Le
  nom suit dans `[slideshow] avoid`, dans `[[classify.rules]]` et dans les événements
  retenus (`/config/events/`) ; les albums gardent leur propre nom, et les fichiers XMP
  les noms qu'ils contiennent jusqu'au prochain `xmp`. Les fichiers précédents restent
  dans `/config/.history/`. Le même menu se trouve sur la ligne de nommage de `/person`
  (pour y renommer).
- **🗑 Mettre cette personne de côté… (S)** : ses photos sont d'abord montrées. Celles où
  elle est le seul visage trouvé sont cochées : décochez celles à garder. Celles où
  d'autres apparaissent sont listées et jamais touchées. *Retirer aussi le nom* est coché
  par défaut. *Mettre de côté ces N* écrit le fichier de décisions : *Appliquer
  maintenant* (ou `clean --decisions`) déplace les photos vers la quarantaine, `undo` les
  ramène ; *Annuler* dans le message reprend les photos et remet le nom, son fichier et
  son lien dans `config.toml`.
- **📚 Album en souvenir… (A)** : toutes les photos de la personne dans un album, à son
  nom (modifiable) ; les photos sont montrées avant l'enregistrement, et ce que contient
  `albums.json` est relu.

Sur le téléphone et la télévision, rien de tout cela n'est proposé : ils ne font que lire.

## Depuis n'importe quelle photo : nommer ou mettre de côté quelqu'un

Une photo montre quelqu'un que la page people ne vous a jamais demandé (« c'est tante
Juliette »), ou quelqu'un que vous ne voulez plus voir, sur n'importe quelle page (`review`,
`library`) : **👤 Identifier quelqu'un** sous une photo de `review` ou dans la grande vue de
`library` ouvre la page *Identifier quelqu'un* dans un nouvel onglet, sur cette photo. Vous pouvez aussi l'ouvrir vous-même à
`/person` sur l'adresse de l'une de ces pages, depuis la page people (**👤 Nommer quelqu'un
depuis une photo**, sous la liste des personnes), depuis la page d'accueil (*Retrouver*, *Nommer
quelqu'un depuis une photo*) ou depuis la console :
[`mh person C:\Photos\…\IMG_1234.jpg`](person.md) ; sur la page, collez le chemin d'une photo.

**Qui est sur cette photo, d'un coup d'œil, et les nommer sur place** : dans la grande vue de
chaque page (`library`, `person`, `people`, `review`…), une ligne sous la photo dit qui s'y
trouve, d'après l'index, chaque visage avec sa vignette : **👤 ✓ Chloé · ≈ Paul · ? sans nom**
(demandée seulement quand vous ouvrez une photo en grand). Un clic sur un visage ouvre en dessous
**Ce visage est… [nom]** (*Pas Paul, ce visage est…*) : tapez ou choisissez un nom, Entrée ; il est
enregistré dans `config.toml`, relu et affiché, et la ligne montre les noms tels que le fichier
les dit maintenant. **👤 Ses autres photos** ouvre cette page sur ce visage, pour confirmer ses
autres photos. Pas de ligne : aucun visage trouvé là par `audit --people` ; sur le téléphone, ou
sans `config.toml` à vous, les noms seulement.

1. La page montre les visages trouvés sur cette photo par `audit --people`, chacun avec son
   nom : **✓ Chloé** (confirmé par vous), **≈ Chloé** (donné par l'outil parce qu'il ressemble à
   ses visages confirmés) ou **? sans nom**. Cliquez sur le bon (un visage seul est pris
   d'office). Sous les visages, **Ce visage est… [nom]** (ou *Pas Chloé, ce visage est…*) :
   tapez un nom ou choisissez-le dans la liste, Entrée. Il est enregistré dans `config.toml`
   comme visage confirmé, relu et affiché (*Enregistré dans config.toml, relu : Juliette, 1
   visage confirmé*) ; un nouveau nom crée la personne, un nom existant s'y ajoute. Quand l'outil a
   deviné des noms (≈), **✓ Confirmer les noms devinés : N** les confirme tous en un clic, tels
   qu'affichés. Un nom faux que vous ne voulez pas remplacer : sa **×** (ou **✗ Ce n'est pas …**
   dans la grande vue) laisse le visage **? sans nom**, et plus aucun nom ne lui est deviné,
   jusqu'à ce que vous le nommiez vous-même.
2. À droite, les photos de cette personne, les plus ressemblantes d'abord, en grille à choisir
   comme dans [les dossiers de `library`](library.md#parcourir-vos-dossiers) : clic, Ctrl, Maj, rectangle, Ctrl+A, I, Suppr, la grande vue
   et ses touches. Si elles ressemblent à quelqu'un mis de côté avant, la barre le dit (*la
   personne mise de côté le <date>*) : ce que vous mettez de côté maintenant rejoint cette
   personne. Chaque photo montre, dans son coin, le visage qui a correspondu, et dessous son nom
   (✓, ≈ ou ?). Une fois le visage nommé (ou, tant qu'il n'en a pas, au nom le plus deviné sur ses photos : ≈ Diego), une ligne au-dessus de la grille dit quoi faire :
   *① Cochez les photos où c'est bien Juliette (Ctrl+A les coche toutes ; × quand ce n'est pas
   elle ou lui) ② puis :* **C'est Juliette : N**, qui confirme les photos cochées, N annoncé
   (tant qu'aucune n'est cochée, il dit *Cochez ses photos dans la grille, puis confirmez-les
   ici*) ; à côté, **Pas Juliette : N** dit l'inverse pour les photos cochées, enregistré
   aussitôt (elles quittent la recherche). **Afficher** choisit les photos d'après le
   nom du visage reconnu : *À confirmer (≈ et ?)* (par défaut : seul le travail restant),
   *Toutes les photos*, *✓ Confirmée comme cette personne*, *≈ Devinée comme cette personne*,
   *? Sans nom*, *Quelqu'un d'autre* (un visage qui lui ressemble mais nommé comme une autre
   personne). La ligne d'état compte les photos masquées ; Ctrl+A et les boutons n'agissent que
   sur les photos affichées. **S M L XL** dans la barre règle la taille des photos (XL pour
   reconnaître les jeunes enfants : le visage reconnu grandit aussi), et **◀ Masquer le
   panneau** donne toute la largeur à la grille ; les deux sont retenus dans ce navigateur.
   Quand le dossier ou le nom d'une photo contient le nom d'une personne nommée (*Avril 2004 -
   Manon 5 mois*, *Petite Manon.png* ; mots entiers, sans tenir compte des majuscules ni des
   accents), sa vignette affiche **📁 Manon**, en rouge quand il nomme quelqu'un d'autre que le
   nom du visage. Un indice seulement : rien n'est nommé d'après lui. **Afficher** garde
   *📁 Le dossier ou le nom du fichier nomme cette personne* (ouvrez la page depuis une photo de
   Manon, puis Ctrl+A et **C'est Manon : N**) ou *… nomme quelqu'un d'autre* (les
   ressemblances à vérifier d'abord). Seules les photos cochées sont confirmées ; les photos non cochées, ou non affichées, restent à
   décider. Une photo dont vous avez confirmé le visage comme quelqu'un d'autre est laissée de
   côté (l'infobulle du bouton les compte) : déplacez-la sur la page people. Le **×** d'une photo
   dit *pas Juliette* : enregistré dans `config.toml`, relu, la photo quitte la recherche pour de
   bon, et les photos retrouvées ne tiennent plus compte de ce visage. Avant que le visage soit nommé, × retire seulement la photo de cette recherche. Les
   visages confirmés font apparaître la personne sur la page people, qui lui donne ensuite ses
   autres groupes ressemblants, comme pour tout nom.
3. Suppr (ou **🗑 Mettre de côté**) les enregistre aussitôt dans
   `decisions.json`, relu et affiché, et retient le visage, comme
   [plus haut](#retirer-toutes-les-photos-de-quelquun) : la page people montrera les photos qui
   lui ressemblent. Si la page qui la sert a été ouverte par `mh` depuis l'accueil,
   **Appliquer maintenant** dans la barre lance `clean --decisions` comme sur cette page.
4. **📚 Album ▾** dans la barre ajoute les photos choisies à un album et, la page servie par la
   page d'accueil, **▶ Diaporama ▾** les montre sur ce PC ou sur la télé (rien de choisi : toutes
   les photos de la grille), comme dans [`library`](library.md).
5. Une photo de la grille montre la personne sous un autre angle ? Son **👤** (à côté de son nom,
   ou dans sa grande vue) rouvre la page sur cette photo, dans un nouvel onglet.

**Pas de visage sur la photo ?** Un visage penché, couché ou flou échappe souvent à l'audit, qui
regarde chaque photo droite. **Regarder encore, plus lentement** regarde cette seule photo
tournée (jusqu'à 90° de chaque côté) et moins exigeante (jusqu'à une certitude de 0,4, contre
0,6 pour l'audit), et une grande photo aussi en quatre parties qui se chevauchent, où les
petits visages d'une photo de groupe prise à quelques mètres paraissent plus grands : les visages trouvés que la photo n'avait pas sont gardés dans l'index, une
fois chacun, et nommés d'après les personnes que vous connaissez, comme les autres : confirmez
ou corrigez. Sur une fête de famille (215 vraies photos), 3 à 5 visages sur 6 trouvés sous la
certitude de l'audit sont bien des personnes : les autres, un motif ou un reflet, restent
simplement sans nom. Toujours rien, alors que
vous voyez le visage ? **✏ Tracer un visage manqué par l'outil** montre la photo : tracez un
cadre autour du visage. L'outil le cherche dans ce cadre, agrandi, ou prend le cadre lui-même ;
le visage est alors gardé dans l'index comme un visage trouvé (marqué *tracé*, un nouvel audit
le garde), nommé et cherché comme les autres. Un cadre tracé sur un visage que la photo a déjà
n'ajoute rien : la page choisit ce visage (*Ce visage est déjà sur la photo*). Seul un cadre qui
partage l'essentiel du cadre d'un visage compte comme ce visage : deux personnes joue contre joue
restent deux visages. Tracé par erreur, ou deux fois ? Le **×** d'un visage tracé l'oublie : il
quitte l'index, et son nom quitte `config.toml`, relu ; un visage trouvé par l'audit n'est pas
oublié (le prochain audit le retrouverait) : il est ignoré, voir plus bas. Un visage plus petit ou plus flou que ce que la
page des personnes montre peut être tracé : il sert à la recherche, sans apparaître sur la page
des personnes. Trop flou pour retrouver qui que ce soit (le visage lisse d'un bébé a peu de
détails), il est gardé quand même pour être nommé sur cette photo : la page ouvre *Ce visage
est… [nom]* et dit *il compte pour cette photo seulement* ; aucune autre photo n'est cherchée à
partir de lui. Sous 20 pixels, la page dit que le cadre est trop petit et n'écrit rien ; un cadre
sur une zone vide n'écrit rien non plus. Quand rien n'est trouvé, mettez la photo de côté toute seule (Suppr dans sa grande
vue).

Une personne figure une seule fois sur une photo : nommer un visage *Stéphanie* retire ce nom
de tout autre visage de la même photo (deux personnes du même prénom : distinguez-les,
*Stéphanie 1*, *Stéphanie 2*). Le **×** d'un visage nommé, nom confirmé (✓) ou deviné (≈),
retire le nom : le visage reste, à nommer.

Un visage que personne n'a nommé (**? sans nom**), sur `/person` ou dans toute grande vue, a
lui aussi son **×** : *Personne à nommer — ignorer ce visage* (un reflet dans une vitre, une
affiche, un inconnu). Il rejoint les visages ignorés (`/config/people/ignored.toml`, relu et
affiché) : il quitte la photo, les groupes de la page des personnes et les noms devinés, et le
même visage retrouvé par un nouvel audit, ou sur la photo déplacée ou renommée, reste ignoré
(il est reconnu à sa ressemblance). Rien n'est silencieux : la photo dit *N visages ignorés :
les montrer*, qui les affiche marqués ⊘, et **↩** sur l'un d'eux le reprend, à nommer.

## Photos à redresser

En cherchant les visages, `people` remarque aussi une photo couchée sur le côté : ses visages ne
sont droits qu'une fois la photo tournée (le modèle de visages intégré, YuNet : une supposition).
La page **Photos à redresser** de la page d'accueil (*Trier*, *Aller plus loin*) montre chacune
**tournée comme elle le serait**, une vignette par photo, choisie comme dans [`library`](library.md) :
clic, Ctrl+clic, Maj+clic, un rectangle, Ctrl+A, I pour inverser, Entrée ou un double clic pour la
grande vue.

- **↻ Tourner ces photos** tourne maintenant les photos choisies : seule leur balise d'orientation
  (deux octets) est écrite, journalisée, chacune relue ; le **↶ Annuler** du message (ou
  `mh undo <run>`) rend chaque fichier octet pour octet.
- **✋ Ne jamais tourner celles-ci** garde un refus : la photo n'est plus jamais proposée, même
  renommée ou déplacée par `sort`.
- **✅ Appliquer** (ouverte depuis la page d'accueil) tourne toutes les photos que la page montre,
  dans la fenêtre de `mh`, après sa question.

Les photos d'un dossier protégé ou d'une sauvegarde, et tout fichier qui n'est pas un JPEG, ne sont
jamais tournés ni montrés. Voie rapide pour une grande collection, toutes les photos d'un coup sans
les montrer : `mh people --straighten` (une question, le même journal).

Quand il a trouvé des photos à redresser, `people` finit sur elles : sa ligne 👉 *Et maintenant* les
compte et mène à cette page.

## Options

| Option | Rôle |
|---|---|
| `--path CHEMIN` | Seulement les photos sous ce dossier (chemin de l'hôte, tel que vous l'avez monté) ; à répéter pour plusieurs. |
| `--sample N` | Analyser N photos prises au hasard, afficher le temps par photo et l'estimation d'une exécution complète, puis s'arrêter. |
| `--forget` | Supprimer tous les visages du cache, puis montrer qu'il n'en reste aucun ; demande avant de supprimer aussi les noms de `config.toml`. |
| `--names` | Avec `--forget` : supprimer aussi les noms de `config.toml` et les visages ignorés, sans demander ; le fichier précédent est conservé dans `/config/.history/`. |
| `--expect N/M` | Avec `--names` : les noms et visages ignorés que la confirmation a listés (la page d'accueil l'ajoute) ; refuse, sans rien supprimer, si `config.toml` a changé depuis. |
| `--straighten` | Tourner toutes les photos trouvées couchées sur le côté, après une question, journalisé (la page *Photos à redresser* les montre d'abord). |
| `--port PORT` | Port de la page, 8088 par défaut ; publiez le même. |

## Votre vie privée

Les nombres qui décrivent un visage sont des **données biométriques**. Ils restent dans le cache,
jamais dans vos photos ni dans les rapports ; la page est servie sur `127.0.0.1` seulement et
découpe les visages dans les photos à la demande, sans jamais les enregistrer. Le seul accès au
réseau est le téléchargement, une fois, des deux modèles depuis OpenCV Zoo, vérifiés par leur
SHA-256 : il n'envoie rien sur vos photos.
Ni Ollama, ni carte graphique : les modèles de visages sont intégrés ([IA locale](../reference-ai.md)).

## Bon à savoir

- Les réglages `[people]` (`similarity`, `min_face`, `min_sharpness`) changent le regroupement,
  et les visages trop petits ou trop flous pour la page ne sont nommés nulle part (`library`,
  `classify`, XMP), sauf si vous les avez confirmés : rien n'est analysé à nouveau.
- `audit --people` cherche les visages juste après un audit, une fois que vous avez accepté le
  temps que ça prend ; `with_audit = true` dans `[people]` le fait à chaque audit.
- Vidéos : `videos = true` dans `[people]` y cherche aussi les visages, sur cinq images de
  chacune (environ une seconde par vidéo) ; une personne vue sur plusieurs images compte une fois.
- Les visages pris à quelques mètres, sur les photos de groupe, sont gardés depuis novembre
  2026 : deux fois plus de visages sur une fête de famille, presque tous nommés d'emblée
  d'après les personnes que vous avez déjà nommées. Les photos analysées avant sont regardées
  une fois de plus par le prochain `people` (ou `audit --people`) : seuls les visages qui leur
  manquent sont ajoutés, après les leurs, et chaque nom donné reste sur son visage
  (*N photos déjà analysées, regardées à nouveau : M visages ajoutés*). Pour une seule photo,
  *Chercher les visages maintenant* sur la page *Identifier quelqu'un* fait de même.
- Les vidéos ne sont pas encore analysées.
- Sans réseau, l'erreur nomme les deux fichiers de modèle à enregistrer à la main dans le dossier
  `models` du cache.

## Pour aller plus loin

- [Retrouver en bref](../find/quick-guide.md)
- [Les personnes](../reference-people.md) : comment ça marche, nommer, les réglages, ce qui vient
  ensuite.
- [Trier, étape 10 : trier par personne](../sort/10-sort-by-person.md) : des groupes nommés aux
  dossiers triés.

## L'aide intégrée

<details>
<summary><code>people --help</code></summary>

<!-- capture: help-people.txt -->
```text
 Utilisation : media-hygiene people [OPTIONS]

 🔒 Lecture seule : ne modifie jamais vos photos. Trouver les visages des
 photos, regrouper ceux qui se ressemblent et les nommer dans votre navigateur.
 Visages gardés dans le cache, jamais envoyés nulle part.

╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --path                DOSSIER        Seulement les photos sous ce dossier    │
│                                      (chemin de l'hôte, tel que vous l'avez  │
│                                      monté) ; à répéter pour plusieurs. Par  │
│                                      défaut : toutes les photos de l'index.  │
│ --sample              NOMBRE [x>=0]  Analyser ce nombre de photos prises au  │
│                                      hasard, afficher le temps par photo et  │
│                                      l'estimation d'une exécution complète,  │
│                                      puis s'arrêter.                         │
│ --forget                             Supprimer tous les visages du cache,    │
│                                      puis montrer qu'il n'en reste aucun ;   │
│                                      demande aussi avant d'effacer les noms  │
│                                      de config.toml.                         │
│ --names                              Avec --forget : supprimer aussi les     │
│                                      noms de config.toml et les visages      │
│                                      ignorés, sans demander (le fichier      │
│                                      précédent est conservé).                │
│ --expect              NOMS/IGNORÉS   Avec --names : ce que la confirmation a │
│                                      listé (noms/ignorés, p. ex. 3/12) ;     │
│                                      refuse, sans rien supprimer, si         │
│                                      config.toml a changé depuis.            │
│ --straighten                         Tourner toutes les photos trouvées      │
│                                      couchées sur le côté (la page Photos à  │
│                                      redresser les montre d'abord), après    │
│                                      une question, journalisé : mh undo les  │
│                                      rend.                                   │
│ --port                PORT [x>=1]    Port de la page. docker run le publie   │
│                                      sous le même numéro sur votre           │
│                                      ordinateur, par exemple -p              │
│                                      127.0.0.1:9000:9000 pour --port 9000.   │
│                                      Par défaut :  port dans config.toml,    │
│                                      8088.                                   │
│ --help        -h                     Affiche ce message et quitte.           │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [Toutes les commandes](../reference-commands.md) · [Documentation](../README.md)
