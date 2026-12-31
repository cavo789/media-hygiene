# `home` : la page d'accueil, dans votre navigateur

[Documentation](../README.md) › [Commandes](../reference-commands.md) › `home` · 🇬🇧 [English](../../en/commands/home.md)

## Que cherchez-vous ?

- 📱 [Ouvrir cette page sur un téléphone](#depuis-un-téléphone-du-wi-fi-de-la-maison--mh---lan)
- 🖼 [Mes albums sur le téléphone](#vos-albums-sur-le-téléphone)
- 🧳 [Mes photos hors de chez moi](#voir-vos-photos-hors-de-chez-vous)
- 📺 [L'adresse de la télé](slideshow.md#ladresse-de-la-télé)
- 💻 [Je suis sur le PC : lancer une étape](#lancer-une-étape)

> `mh` seul ouvre cette page ; `mh home` reste là pour un script, mais `mh --help` ne la liste plus.

## En bref

**Une page dans votre navigateur : où en sont vos photos, l'étape suivante en un gros bouton,
chaque action de l'outil à un clic ou à <kbd>Ctrl</kbd>+<kbd>K</kbd>.**

`home` montre dans votre navigateur ce que [`status`](status.md) et [`menu`](menu.md) montrent
dans le terminal, rangé comme le cycle de vos photos : **Importer** (un téléphone, votre NAS ou
un ancien disque), **Nettoyer**, **Trier**, **Retrouver**, **Sauvegarder** (prévu) ; puis, à part du cycle, **Partager**
(vos photos sur la télé : [`slideshow`](slideshow.md), un dossier ou un
[album](library.md#mettre-des-photos-dans-un-album)) et trois outils : **Historique et annulation**,
**Rapports**, **Réglages**. Chaque espace a sa page : son
parcours, numéroté, puis « Pour aller plus loin ». Chaque action montre sa commande `mh`, à
copier, et mène à son chapitre de cette documentation. La page peut aussi lancer l'audit
elle-même, sa progression affichée dans la page.

**Quand** : chaque fois que vous préférez cliquer plutôt que taper, ou que vous ne savez plus
quelle est la suite.

**Essayer** :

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

![La page d'accueil : le menu de gauche avec les cinq étapes du cycle et les outils, le cycle, l'étape suivante en une carte compacte, les tuiles de là où vous en êtes, ce que le dernier audit a trouvé et les rapports récents](../images/home.webp)

## D'un coup d'œil

| | |
|---|---|
| Vos photos | 🔒 Rien ne bouge sans votre GO sur une page (search), noté au journal : `undo` le remet. `mh home` les monte accessibles en écriture, avec `/journal` ; l'audit lancé depuis la page ne fait que les lire. |
| Il faut | Les dossiers de l'outil (`/reports`, `/journal`, `/quarantine`, `/cache`), comme pour `status` ; vos dossiers pour l'audit ; `-p 127.0.0.1:8088:8088` pour la page. |
| Écrit | Rien par elle-même ; l'audit lancé depuis la page écrit son cache et son rapport, comme `audit` ; la [page des albums](#vos-albums-sur-le-téléphone) ne change que `albums.json`. |
| Annuler | Rien à annuler ; chaque étape garde sa propre annulation. |
| Pendant le travail | Sur chaque page, un bouton qui enregistre devient gris avec une roue jusqu'à la réponse (un second clic ne fait rien de plus) ; une grille en chargement montre d'abord des tuiles grises, elle ne saute donc jamais. Après 10 s, une ligne dit que le travail continue. Résultats et erreurs s'affichent en bas de la page : un résultat s'efface, une erreur reste jusqu'à ce que vous la fermiez. |
| Avec `mh` | `mh home`. |

## Ce que montre la page

- **La langue** : une liste *Langue* dans la colonne de gauche de la page d'accueil et dans la barre du haut de chaque autre page (PC seulement) écrit `[general] locale` de `config.toml` et dit ce que le fichier contient, relu sur le disque ; elle s'applique tout de suite : la page se recharge dans cette langue, comme toutes les autres pages ouvertes et les messages de la console à leur prochain chargement.
- **Le menu de gauche** : les cinq étapes du cycle, **Partager** (un but, pas une étape : sans numéro) et les outils, chacun avec son compte (*9*
  copies à mettre de côté, *214* fichiers que seul le NAS garde), *Vos dossiers* (chacun trouvé
  ou non), la version (*0.5.0 disponible* quand une plus récente est publiée,
  [`mh update`](launcher.md#une-nouvelle-version--mh-update)) et le choix du thème.
- **Un bandeau quand `mh` est plus ancien que son image** (une nouvelle image téléchargée ou
  construite, `mh` pas réécrit) : la ligne que dit la console, et un bouton **Mise à jour**
  qui lance [`mh update`](launcher.md#une-nouvelle-version--mh-update) ; il disparaît dès que
  `mh` est réécrit.
- **La barre du haut** : *Que voulez-vous faire ?* (la palette), **Annuler la dernière
  exécution** tant qu'une exécution est annulable, et **Documentation** : le chapitre de la page
  où vous êtes, et son jumeau anglais.
- **Le cycle de vos photos** : les cinq étapes, la prochaine mise en évidence (*Vous êtes ici*),
  chacune avec une ligne (*9 copies à mettre de côté*, *Une proposition à appliquer*) et le
  nombre d'étapes faites de son parcours.
- **Vos favoris** : une rangée de grandes cartes, les actions que vous avez marquées d'une
  étoile. Chaque action d'un espace, et chaque ligne de la palette, a un ☆ qui l'ajoute ou la
  retire ; faites glisser une carte par son ⋮⋮ (souris ou doigt), ou <kbd>Alt</kbd>+<kbd>←</kbd>
  / <kbd>→</kbd> dessus, pour la déplacer. La liste est écrite dans `config.toml` (`[home]
  favorites = ["search", "import"]`, vos commentaires gardés) et affichée telle que relue du
  fichier ; un nom qu'une version plus récente ne connaît plus est ignoré. Rien de marqué :
  trois sont suggérées (la bibliothèque, un import, un audit). Pas sur un téléphone.
- **L'étape suivante**, une carte compacte sous le cycle : pourquoi, ce qu'elle risque en mots (*Annulable*), le bouton qui la
  lance et sa commande : *le dernier audit a trouvé des copies en trop : 'clean' les met de
  côté*, **mh clean**. Son bouton a le focus à l'ouverture : <kbd>Entrée</kbd> la lance, comme
  dans `mh menu`. Quand tout est appliqué, la page le dit.
- **Où vous en êtes** : une tuile par fait (le dernier audit, les copies en trop, les fichiers
  intrus, la quarantaine, les fichiers seulement sur le NAS, le tri, les mots, les visages),
  chacune mène à son espace ; une tuile dont une page montre le chiffre ouvre cette page :
  *Fichiers intrus* la page qui les met de côté, *Visages* la page `people`, *Mots* la
  Bibliothèque (dès qu'il y a quelque chose). **Modifier** masque une tuile (✕) ou la déplace (← →) ; **Rétablir** remet
  l'ordre par défaut. Le choix est enregistré aussitôt dans `config.toml` (`[home] tiles`), relu
  et affiché ; une tuile masquée le reste, même si elle demande quelque chose. Un téléphone
  montre la disposition du PC et ne peut pas la changer.
- **Ce que le dernier audit a trouvé** : chaque constat avec son bouton (*9 copies
  identiques* : **Mettre les copies en trop de côté** ; *3 fichiers illisibles* : le rapport).
  Avant tout audit : trois choses à savoir (rien ne bouge sans
  vous, tout ce qui bouge s'annule, une seule chose est définitive).
- **Photos au hasard** : une dizaine de photos tirées de votre index à chaque visite, pour le
  plaisir de les voir ; un clic ouvre la bibliothèque sur le dossier de la photo. Sans index, pas
  de bloc.
- **Rapports récents**.
- **Auditer dans cette page** 🔒, en haut de l'étape *Nettoyer* (sa première étape, l'audit, a
  aussi **Dans cette page**) : **Auditer maintenant** lit vos
  dossiers comme `mh audit`, avec les mêmes réglages. Chaque étape s'affiche avec ses comptes au
  fil de l'eau ; à la fin, les chiffres de l'audit, le temps de chaque étape, *Ce que vous
  pouvez faire*, et un lien vers le nouveau rapport. Un audit à la fois ; **Arrêter l'audit**
  l'arrête entre deux fichiers : le cache garde ce qu'il a lu, et l'audit suivant repart de là.
- **Une page par espace** : son parcours, numéroté, puis « Pour aller plus loin » en cartes.
  Chaque action dit ce qu'elle risque (🔒 *Photos intactes*, ↩️ *Annulable*, ⚠️ *Définitif*),
  *Facultatif*, *Windows*, *IA locale* (🤖), *Prévu* ; **Fait** quand les dossiers de l'outil le
  prouvent ; quand elle ne peut pas encore tourner, pourquoi à la place de son texte (*Rien à
  annuler pour l'instant.*). *Historique et annulation* montre l'exécution encore annulable (des
  7 derniers jours, ou la plus récente) et la quarantaine par exécution ; *Réglages* vos dossiers, la mise à jour, Windows, l'IA locale,
  la vie privée, les actions avancées et *À propos*.
- **Vos dossiers, même sur un disque pas branché** : *Réglages*, *Voir vos dossiers* montre ce
  que `mh folders` affiche ([ce que `mh` a vu, et quand](launcher.md#changer-vos-dossiers--mh-folders)).
  *Vos dossiers* de la barre latérale ne liste que ceux que cette page peut lire.
- **Ce que la page montre déjà reste dans la console** : la page ne propose ni `mh home`, `mh status`, `mh menu` (cette page
  même), ni `mh open` et `mh reports` (le lien *Tous les rapports* de la page ouvre le même
  index, toujours à jour). `mh menu` et `mh --help` les gardent.

Ouverte par un clic droit sur un dossier (ou `mh --photos "E:\Dossier"`), la page nomme ce
dossier en premier : *Cette page analyse aussi : E:\Dossier* ; l'audit de la page et chaque
étape lancée depuis elle l'analysent aussi.

Le panneau de l'audit dit ce que l'audit analyse et ignore : *Analysés : photos, RAW, vidéos ·
dossiers ignorés : …* (`[scan] extensions` et `excluded_names` de `config.toml`). *Modifier*
propose les sortes de fichiers en cases à cocher et les noms de dossiers en liste, un par ligne
(`*` permis) ; *Enregistrer* écrit `config.toml` (vos commentaires gardés) et montre ce que le
fichier contient, relu sur le disque. Le dernier audit a été fait avec les anciens réglages : la
page le dit et propose *Relancer l'audit*.

## Place sur le disque

La tuile *Place sur le disque* ouvre une page avec la place que prennent les aperçus et la
quarantaine. Chaque limite est à côté de son effet, écrite dans `config.toml` et relue avant d'être
affichée : *Garder au plus (Go)* (`[cache] previews_max_gb`) et *Proposer la purge après (jours)*
(`[clean] purge_hint_days`). *Vider les aperçus* annonce la place libérée ; ils sont refaits à
l'affichage. Chaque exécution de la quarantaine dit combien de ses fichiers n'existent **nulle part
ailleurs** (quasi-doublons, photos de rafale, fichiers inutiles ou illisibles : pas les copies
exactes, dont le jumeau gardé reste dans vos photos ; comptés depuis l'index, `?` sans lui), et le
total est dit sous le titre : la sauvegarde ne les contient pas. Sa colonne *Seulement sur le
NAS* compte les fichiers dont la seule autre copie est celle que le dernier [`push`](push.md) a
trouvée sur le NAS : le push suivant la déplace dans `.removed`, qui ne compte pas comme une
copie. Chaque exécution a son lien
*Voir les photos*, ses fichiers en vignettes
([`undo --pick`](undo.md#remettre-quelques-photos)), et son lien *Purger* : les mêmes vignettes d'abord, puis un
bouton qui annonce combien de fichiers il efface et la place qu'il libère. Il demande une fois là, `mh`
lance [`purge`](purge.md) dans sa fenêtre, et la page revient dire ce que dit le disque : l'exécution
partie, la place libérée. Avec un autre `mh`, tapez la commande.

## Tous les réglages

*⚙ Réglages*, dans le menu à gauche de chaque page, liste les réglages que les pages changent : la
langue, le rythme du diaporama, le regroupement en événements, l'IA locale, les limites de place
sur le disque, ce que l'audit analyse, les téléphones, les étapes après un import, les rôles des
dossiers, le tri, la sévérité des revues, les lieux, les règles d'événements et les tags. Chaque
ligne montre la valeur que `config.toml` contient maintenant (relue sur le disque à chaque
ouverture, *par défaut* quand le fichier ne la contient pas), une ligne sur ce qu'il fait, et un
lien qui ouvre le réglage **sur sa propre page** : rien ne se change dans cette liste. Le champ de
recherche réduit les lignes pendant la frappe (le texte reste dans l'adresse : un rechargement le
garde). En bas, *Dans config.toml seulement* liste et compte les réglages qu'aucune page ne change
encore : modifiez `config.toml`, puis relancez `mh`. Sur le PC seulement : un téléphone ne l'ouvre pas.

## Chemins rapides et ce qui montre les fichiers d'abord

Ces commandes agissent sur des fichiers sans les montrer ; elles restent, pour les grandes collections.
Chacune le dit en une ligne avant sa question, et la page d'accueil propose la page d'abord (*Les voir
d'abord*, ou *Continuer sans les voir*) :

| Chemin rapide | Ce qui montre les fichiers d'abord |
|---|---|
| `clean`, `clean --delete` | Le rapport de l'audit ; `review --near` pour `--tier near`, `near-all` |
| `sort` | Le rapport de `classify` ; 🗂 Événements de `library`, un événement à la fois |
| `undo` | `undo --pick` |
| `purge` | `undo --pick` |
| `import`, `import <dossier>` | `import --pick` |
| `upkeep` | Le rapport, puis la ligne que chaque étape dit d'abord |

## 10 minutes de rangement

La tuile *10 minutes de rangement* ouvre les rafales puis les quasi-doublons, le plus gros gain
d'abord. La barre compte le temps à côté de la part du gain déjà vue, et *Page suivante* avance. À
10 minutes, elle demande : continuer, ou s'arrêter sur le bilan, *Appliquer maintenant* restant dans
la barre. Rien ne bouge avant que vous appliquiez.

## Lancer une étape

L'objectif est une seule interface : tout depuis cette page, PowerShell seulement pour démarrer
`mh`. Les pages, les étapes qui répondent dans une boîte de dialogue et la plupart de celles qui
modifient des fichiers y sont déjà ; les autres (`tags`, `classify`, `xmp`, `album`,
`import --phone`…) vous demandent encore de passer à la fenêtre PowerShell, comme dit ci-dessous. La
console reste une interface complète, pour les scripts et pour qui la préfère : elle ne sera pas
retirée.

La page ne modifie jamais vos photos elle-même. Ce que fait le bouton d'une étape dépend du `mh`
qui a ouvert la page :

- **`mh` seul** (et donc le raccourci du Bureau et le clic droit d'un dossier) lance les étapes
  de la page : **Lancer** (ou le gros bouton) confie l'étape à `mh`, dans la fenêtre où `mh`
  tourne (PowerShell sous Windows), avec les dossiers dont l'étape a besoin. Avec les rapports
  dans un dossier de votre disque (le cas par défaut), la page **reste ouverte** pendant qu'une
  étape tourne dans cette fenêtre : *mh clean s'exécute dans la fenêtre PowerShell de mh (dans
  la barre des tâches) : répondez-y s'il vous demande quelque chose. Cette page reste ouverte
  et montre le résultat à la fin* ; puis *mh clean : terminée.* et la page montre son nouvel
  état, sans se recharger. *search* s'ouvre aussitôt dans ce même onglet,
  servies par la page d'accueil elle-même ; une étape qui ouvre une autre page à elle (review,
  people…) ferme celle-ci entre-temps : *Retour à l'accueil* la ramène. Une deuxième étape demandée pendant
  qu'une autre tourne attend : *Une étape tourne dans la fenêtre de mh : attendez sa fin.*
  Sinon (rapports dans un volume nommé, un `mh` plus ancien), la page se ferme et revient
  d'elle-même après l'étape. Dans les deux cas, la page dit aussitôt, en gras, *Passez maintenant à la fenêtre PowerShell de mh (dans la barre des
  tâches) (Alt+Tab, ou son bouton dans la barre des tâches) : mh peut vous y demander quelque
  chose*. `mh` fait aussi sonner la cloche du terminal et joue le son de Windows, souvent
  inaudible (haut-parleurs coupés). Ce qui se voit : Windows Terminal fait clignoter son bouton
  dans la barre des tâches sur cette cloche une fois ses paramètres réglés (par défaut, le son
  seulement) : *Paramètres* → *Ouvrir le fichier JSON*, puis `"bellStyle": "taskbar"` dans
  `profiles` → `defaults` (`["audible", "taskbar"]` pour garder le son). Avec la console
  classique, `mh` ramène aussi sa fenêtre au premier plan quand Windows le permet (une fenêtre
  réduite reste réduite). Après 30
  secondes elle ajoute *Rien ne bouge ? Regardez la fenêtre PowerShell de mh (dans la
  barre des tâches) (Alt+Tab)*. L'étape choisie arrive à `mh` par `.mh-step.json` de votre dossier
  des rapports, comme les mots d'un formulaire ci-dessous : `mh` les lance aussitôt (il lançait
  d'abord `mh menu` dans un conteneur à lui, 2 s par clic). Avec des rapports dans un volume
  nommé, c'est le code de sortie de la commande, `20 + n` pour l'étape `n` de `mh menu`.
  L'onglet montre la page suivante dès que son serveur répond. Ctrl+C pendant une
  étape (ou sur une page qu'elle a ouverte) rend l'invite : la page d'accueil ne revient pas,
  et aucune autre étape ne se lance.
- **Une étape qui n'attend aucune réponse tourne sans la fenêtre** (`audit`, `share`, `push`,
  `pull`, les raccourcis, les dossiers) : la page montre ce qu'elle écrit au fur et à mesure, et dit
  comment elle s'est terminée. `clean`, `import`, `sort`, `undo`, `purge`, `shrink` et **Tout
  appliquer** se confirment **dans la page**, une fois, avec les chiffres connus : *Mettre de côté
  128 copies en trop ?*, où elles vont, comment les reprendre ; *Annuler l'exécution … ?* nomme son
  exécution. Le nombre est relu quand vous dites oui : s'il a changé entre-temps, la page redemande
  avec le nouveau. **Annuler** ne lance rien. Pour `sort`, *Essayer avec le mois le plus récent*
  lance l'essai à la place. Les dernières lignes restent dans la fenêtre de dialogue, avec *Pour la
  reprendre : mh undo …*. **Arrêter** demande à une étape de s'arrêter : le fichier en cours se
  termine d'abord, et ce qui est fait reste dans le journal. `push`, `pull` et les étapes que Windows
  lance lui-même s'arrêtent seulement depuis la fenêtre (Ctrl+C). La fenêtre de `mh` montre toujours
  chaque ligne. Un `mh` écrit avant cette version les lance dans sa fenêtre, comme avant :
  `mh update` le réécrit.
- **Une étape qui prend des mots** (le nom d'un album, le dossier de votre NAS,
  un dossier à retirer, combien de rapports garder) : **Compléter** ouvre son formulaire,
  l'exemple déjà rempli. Le serveur vérifie chaque valeur et dit pourquoi il en refuse une (*pas
  de guillemet double*, *aucun caractère de contrôle*, *elle ne peut pas commencer par '-'*, *un
  dossier tel que l'Explorateur le montre*) ; puis il écrit les mots dans `.mh-step.json` de
  votre dossier des rapports et s'arrête avec `199`. `mh` lit ce fichier une fois, le retire, et
  lance ces mots : `Noël 2025` reste un seul mot. Avec des rapports dans un volume nommé, ou un
  `mh` plus ancien, la page donne la commande à copier à la place.
- **Une étape courte qui ne demande rien** (*Voir chaque réglage et d'où il vient* `config`,
  *Sauvegarder l'index et les réglages* `backup`, *Voir ce qu'a fait chaque exécution*
  `history`, *Ne garder que les rapports récents* `reports --prune`,
  *Oublier tous les visages* `people --forget`) : la page d'accueil la
  lance **elle-même**, quel que soit le `mh` qui l'a ouverte, et montre ce qu'elle a écrit dans
  une fenêtre (*Tourne dans la page*, puis *Terminé. Ce qu'elle a écrit :*) : aucune fenêtre
  où basculer. Une à la fois (*Une autre étape tourne : attendez sa fin.*) ; une étape qui
  dépasse 2 minutes est arrêtée ; une erreur ne montre que son message. *Oublier tous les
  visages* n'efface que les visages, relus. *Oublier tous les visages et tous les noms*
  (`people --forget --names`) ouvre d'abord une confirmation qui dit combien de noms partent et
  les liste ; elle n'est proposée que si `config.toml` nomme quelqu'un. Après, sa fenêtre montre
  `config.toml` relu (*0 noms*), les noms supprimés et où le fichier précédent est conservé
  (`/config/.history/`).
- **Une étape longue** (`audit`, `clean`, `import`…) tourne dans la fenêtre de `mh` pendant que
  la page reste ouverte : sa fenêtre montre l'étape en cours, une barre, combien de fichiers sont
  faits et combien par seconde. Fermez ou rechargez l'onglet entre-temps : l'étape continue, et
  la page, rouverte, la montre à nouveau (*Une étape tourne encore*) jusqu'à sa fin. Le navigateur demande une
  fois s'il peut vous prévenir : dites oui, et la fin de l'étape s'annonce par une notification
  pendant que vous êtes sur un autre onglet.
  **Chaque page** du serveur de l'accueil la montre aussi, pas seulement l'accueil : une pastille
  dans sa barre du haut (*⏳ Audit · 45 % · 3 min restantes* ; rien quand aucune étape ne tourne)
  ouvre la même fenêtre de suivi, le titre de l'onglet commence par l'avancement
  (*45 % · Audit — …*), si bien que la barre des onglets sert de jauge pendant que vous travaillez
  ailleurs, et sa fin s'annonce sur la page affichée (*Terminé : Audit.*, puis la dernière ligne ✅ de l'étape, puis sa ligne 👉 *Et maintenant :*
  quand elle en a écrit une ; une étape arrêtée n'affiche pas de ligne ✅), ou par la notification
  quand l'onglet est caché. Un téléphone du Wi-Fi de la maison voit la pastille aussi, en lecture seule.
- **Des choix en attente sur plusieurs pages** (séries en rafale, quasi-doublons, paires de
  dossiers, photos indésirables, fichiers disparus, fichiers intrus, les visages de `people`, `library`) : la page d'accueil dit combien
  attendent (*Choix en attente d'application : 3*), chaque page nommée avec son nombre et un
  lien vers elle, et **Tout appliquer** lance un seul `clean --decisions` pour tous : une seule
  exécution, donc un seul `mh undo` les reprend tous. Le nombre est relu dans le fichier des
  décisions à chaque fois ; une fois appliqués, il disparaît.
- **⚠️ Définitif** : `clean --delete` se confirme une fois, en rouge, dans la page ; pour
  `import --phone --free`, la page demande d'abord et `mh` redemande dans sa fenêtre avant de
  toucher quoi que ce soit. `purge` ouvre d'abord les fichiers de
  l'exécution, et sa page demande une fois : rien n'est demandé dans la fenêtre.
- **Sinon** (`mh home` tapé, un `mh` plus ancien, ou `docker run` seul) : le bouton copie la
  commande (*Commande copiée*) et la page continue ; arrêtez-la avec Ctrl+C dans la fenêtre où
  `mh` tourne, collez-y la commande (clic droit) et appuyez sur Entrée. Quand le navigateur
  refuse de copier (une adresse autre que `127.0.0.1` ou `localhost`), la commande est
  sélectionnée : faites Ctrl+C.

Chaque autre page ([`review`](review.md), [l'onglet 🗂 Événements de `library`](library.md#les-événements-du-dernier-classify),
[`places`](places.md), [`library`](library.md), [`people`](people.md))
prend l'allure et le thème de la page d'accueil, sous une barre : **Documentation** ouvre le
chapitre de cette page, à côté de son jumeau anglais (*In English*). Quand la page d'accueil l'a
ouverte, la page s'affiche dans **le même onglet** (pas de nouvel onglet), et **⌂ Retour à
l'accueil** la ferme (ce que vous y avez décidé est déjà enregistré) et ramène cet onglet à la
page d'accueil, sur l'espace que vous aviez quitté (*Nettoyage*, *Tri*…). Fermer l'onglet, au
contraire, arrête la page et `mh` avec elle : l'invite revient ou, lancé depuis l'icône du
bureau, sa fenêtre PowerShell se ferme aussi.

La documentation elle-même est dans l'image : chaque lien **Doc** et **Documentation** de ces
pages ouvre son chapitre servi par l'outil, avec la même allure, hors ligne, et écrit pour la
version que vous utilisez (le site peut déjà décrire une version plus récente). Sa barre latérale
liste chaque chapitre, sa barre du haut passe à l'autre langue (**EN**), chaque page liste ses
sections et se termine sur la précédente et la suivante. Les liens qu'affiche le terminal, et
les rapports HTML ouverts depuis le disque, mènent toujours au
[site](https://cavo789.github.io/media-hygiene/) : aucune page de l'outil n'y répond.

## Depuis un téléphone du Wi-Fi de la maison : `mh --lan`

Sous Windows, **`mh` et son raccourci du bureau ouvrent la page d'accueil aux téléphones du
même Wi-Fi aussi**, jusqu'à l'arrêt de `mh` : c'est le défaut (`lan = true`). Vous préférez la
page sur ce PC seulement ? Voyez [Garder la page sur ce PC seulement](#garder-la-page-sur-ce-pc-seulement)
plus bas.

1. `mh` trouve l'adresse du PC sur le réseau de la maison (*192.168.1.20*) et dit *La page
   d'accueil s'ouvre aussi aux téléphones du réseau de la maison*. Windows peut demander si
   **Docker Desktop** peut accepter des connexions : autorisez-le sur les **réseaux privés**
   seulement.
2. La page du PC montre, dans sa barre latérale, *Sur votre téléphone* : l'adresse, un **code**
   de 8 chiffres et son **QR code** (la fenêtre de `mh` dit la même adresse et le même code).
3. Sur le téléphone, scannez le QR code, ou ouvrez l'adresse et tapez le code : la page d'accueil
   s'ouvre. Le téléphone reste appairé **pour de bon** (un cookie à lui, 400 jours) : le
   `mh --lan` suivant s'y ouvre sans code. Sans HTTPS, jusqu'à l'arrêt de `mh` seulement.

Sur le téléphone, la page d'accueil est la porte de la famille, **Nos photos** : *Retrouver une
photo* (la recherche et le parcours), les albums, *Voir les lieux sur une carte* (en lecture seule : regarder les lieux et leurs photos, rien n'est enregistré) et où vous en êtes ; les étapes qui changent les
photos (importer, nettoyer, trier, sauvegarder) et les outils n'y sont pas montrés, le PC garde
tout le cycle. Son titre est le vôtre avec `[home] family_title = "Les Dupont"` dans
`config.toml` (vide : *Nos photos*).

🔒 **Le téléphone ne fait que lire : tout changement se fait sur le PC.** Depuis le téléphone : la page, où vous en êtes, les rapports, l'avancement d'un audit lancé sur le PC,
[vos albums](#vos-albums-sur-le-téléphone), ainsi que **la recherche** et **le parcours** (leurs
photos ouvertes à la taille du téléphone, et leurs vidéos ; les originaux seulement quand l'interrupteur *Les téléphones peuvent télécharger les originaux* de la barre latérale de la page d'accueil est activé (`lan_phone_originals` sous `[review]` de `config.toml`), désactivé par défaut : pleine taille, position GPS comprise ; *mettre de côté*, *Appliquer maintenant* et un
déplacement restent au PC). Seul un téléphone appairé les atteint : tout autre appareil du Wi-Fi
(un invité, une télé) reçoit la page d'appairage, ou rien, à toute adresse. Tant que le téléphone montre une page, `mh` continue même onglet du
PC fermé ; une fois `mh` arrêté, la page du téléphone le dit.
Toute autre étape reste sur le PC (*Lancez cette étape sur le PC*) : ses questions sont posées
dans la fenêtre de `mh`, que personne ne voit depuis le canapé. Une exception :
**Montrer sur la télé**, sur la page du téléphone, propose quatre choix : **🎲 Au hasard** (un long diaporama à travers les années, voir
[slideshow](slideshow.md)), un album enregistré sur
le PC, **un dossier** (un des dossiers analysés, les photos les plus récentes d'abord, montré par sa
fin : `2024-08 Vacances`) ou, en dessous, **un mois** (selon la date lue par l'audit, tous dossiers confondus).
Quel que soit le nombre d'albums, la page reste courte : un bouton **Albums (N)** et, devant lui,
les 3 albums montrés en dernier sur la télé, quel que soit le téléphone (le PC garde cette date dans `albums.json`) ; la page des albums qu'il ouvre les liste
tous, avec une case pour en trouver un par son nom, les derniers montrés d'abord, et un appui sur
un album le montre sur la télé.
Un appui lance ce [diaporama](slideshow.md) dans le serveur même de la page d'accueil, et le
téléphone ouvre aussitôt sa télécommande. Il ne fait que montrer : rien n'est écrit, rien ne
bouge. Aucun album enregistré : le dossier et le mois restent là. Le favori de la télé
(`http://<adresse du PC>:8089/` : une page d'accueil, **📺 Diaporama**, puis sa page) attend un diaporama et reste appairé tant que `mh` tourne.

L'étape *Montrer vos photos sur la télé*, choisie sur le PC, ouvre aussi le [diaporama](slideshow.md)
au réseau de la maison : le téléphone déjà appairé recharge sa page et obtient la télécommande du
diaporama.

| | |
|---|---|
| Qui | Un appareil du même Wi-Fi **avec le code**. Après 3 codes erronés, **cet appareil** attend 30 s (le double à chaque nouveau code erroné, 10 min au plus) : les autres s'appairent toujours. 20 codes erronés sur un lancement ferment l'appairage pour tous. La carte du PC montre chaque tentative (*⚠ 5 codes erronés depuis 192.168.1.37 à 14:02*) avec **Rouvrir l'appairage** (un nouveau code, l'ancien n'ouvre plus rien ; les téléphones déjà appairés le restent ; sans relancer `mh`) et **C'était moi** (la ligne rangée). Chaque appareil appairé pendant le lancement y est listé avec son heure, et un message le dit sur le PC. |
| Charge | Un appareil garde au plus 48 connexions ouvertes, et les portes du réseau domestique 128 en tout ; au-delà, la connexion est fermée aussitôt et la carte du PC le dit (*⛔ 52 connexions refusées de 192.168.1.37 à 14:02*). Un téléphone qui charge une page de vignettes en utilise 6, une télé autant : ils n'atteignent jamais ces plafonds. Une requête y a 5 s pour envoyer ses premières lignes (30 s pour un contenu), un téléphone 10 s pour établir le HTTPS. La page du PC lui-même n'est jamais plafonnée. Sous Docker Desktop, tous les appareils peuvent apparaître sous une seule adresse (celle de la passerelle) : les 48 sont alors partagées entre eux, assez pour plusieurs téléphones et une télé à la fois. |
| Où | L'adresse privée du PC seulement (`10.x`, `172.16–31.x`, `192.168.x`) : jamais toutes les interfaces, jamais Internet ; `mh` n'ouvre aucun port sur votre box. Elle s'ouvre d'elle-même [chez vous seulement](#sur-un-autre-wi-fi-que-le-vôtre). |
| Comment | HTTPS (`https://192.168.1.20:8088`), signé par une autorité de certification que `mh` crée sur votre PC : le téléphone l'installe une fois (ci-dessous) ; le code et le cookie ne circulent jamais en clair. |
| Gardé | `C:\Users\<vous>\media-hygiene\lan\` contient cette autorité et le certificat de la page ; ses clés n'en sortent jamais ([ce dont elle répond, comment la renouveler ou la révoquer](#le-certificat-des-téléphones--ce-dont-il-répond-le-renouveler-le-révoquer)). |
| La fois suivante | Un téléphone appairé ouvre la page directement. La carte du PC liste les **téléphones appairés pour de bon** (Android, iPhone… et la date) avec **Oublier ce téléphone** : son cookie n'ouvre plus rien. `phones.json` (dans le dossier `lan`) ne garde qu'un hash du jeton de chaque téléphone. |
| Qui est venu, et quand | Chaque appareil de la carte montre sa date de **dernière visite** et son adresse, et ses 30 derniers jours : **pages ouvertes** et **images vues** (des nombres seulement, jamais quelles photos ; `activity.json`, écrit toutes les quelques minutes et à l'arrêt de mh). Tapez un nom (*Téléphone de Léa*) puis **Renommer**. Un téléphone **pas vu depuis 90 jours** est oublié au démarrage suivant, et la carte dit lequel (les TV restent appairées pour de bon). **Oublier tous les appareils** demande d'abord dans une fenêtre de la page (Échap ou **Annuler** les gardent tous), puis oublie d'un coup téléphones et TV : chacun devra retaper un code. Un appareil oublié pendant qu'il est connecté est refusé à sa requête suivante. Si le dossier `lan` est restauré depuis une copie plus ancienne, sa liste s'applique dès lors ; un dossier neuf et vide veut dire appairer à nouveau. |

### Une fois par téléphone : installer le certificat

La carte du PC dit *Première fois sur ce téléphone ? Installez d'abord le certificat :*
`http://192.168.1.20:8089/`. Ouvrez-la sur le téléphone (la page d'accueil de la télé : touchez
**📱 Installer sur mon téléphone**), puis touchez **Télécharger le
certificat (Android)** sur Android, **Télécharger le profil** sur un iPhone :

- **Android** : dans l'appli **Paramètres du téléphone** (la roue dentée de l'écran d'accueil,
  pas les paramètres de Chrome). N'appuyez pas sur *Ouvrir* après le téléchargement : Android 11
  et plus le refuse (*Impossible d'installer les certificats AC*).
  1. **Samsung** : *Paramètres › Sécurité et confidentialité › Autres paramètres de sécurité ›
     Installer depuis stock. appar. › Certificat AC › Installer quand même*.
     **Autres téléphones** (Pixel…) : *Paramètres › Sécurité › Autres paramètres › Chiffrement
     et identifiants › Installer un certificat › Certificat CA › Installer quand même*.
  2. Ouvrez le dossier *Download* et touchez `media-hygiene-ca.crt`.

  Android prévient que le réseau peut être surveillé : c'est votre propre PC. Le télécharger
  ne suffit pas, et **Certificat CA** compte (ni *VPN et appli*, ni *Wi-Fi*). Vérifiez : *Identifiants de confiance › Utilisateur* montre
  *Media Hygiene (this PC)*, et Chrome affiche `https` sans croix rouge ; sinon *Installer*
  échoue (*Impossible d'installer cette appli*).
- **iPhone, iPad** (dans Safari) : touchez **Télécharger le profil (iPhone, iPad)** et
  autorisez-le, installez *Media Hygiene (this PC)* dans *Réglages › Général › VPN et gestion de
  l'appareil* (l'iPhone dit *Non signé* : il vient de votre propre PC, et ne contient que son
  certificat public), puis activez **Media Hygiene** dans *Réglages › Général ›
  Informations › Réglages des certificats*.

La page dit, au-dessus du bouton, ce que signifie l'installer et jusqu'à quand il est valable.

Touchez ensuite **C'est fait : ouvrir Média Hygiène**, et appairez avec le code comme plus haut.
Quand l'adresse du PC change, ou dans les 60 derniers jours du certificat de la page, `mh` en signe
un nouveau avec la même autorité : rien à réinstaller. Pour garder aussi le favori du
téléphone, demandez à votre box une **réservation DHCP** du PC, ou ouvrez la page
[par le nom du PC](#la-même-adresse-chaque-jour--le-nom-du-pc). Le [diaporama](slideshow.md) reste en HTTP simple : une
télé ne peut pas installer de certificat.

### La même adresse chaque jour : le nom du PC

Votre box peut donner un jour une autre adresse au PC, et le favori du téléphone n'ouvre plus rien.
Le nom du PC, lui, reste : Windows 10 et 11 y répondent sur le réseau de la maison, donc la page
s'ouvre aussi à `https://<nom du PC>.local:8088`. La carte *Sur votre téléphone* l'écrit en entier
(*La même page par le nom de ce PC*).

- **Le certificat des téléphones doit connaître ce nom.** Créé avant cette version, il ne le connaît
  pas : la carte le dit (*Renouvelé, le certificat permet aussi aux téléphones d'ouvrir cette page
  par…*). Rien ne change tout seul :
  [renouvelez-le](#le-certificat-des-téléphones--ce-dont-il-répond-le-renouveler-le-révoquer) quand
  vous voulez, puis installez le nouveau sur chaque téléphone.
- **Appairez à nouveau sous ce nom**, une fois : pour un navigateur, c'est une autre page que celle
  à l'adresse. Une app déjà sur l'écran d'accueil garde l'adresse : retirez-la, puis ajoutez-la à
  nouveau.
- **iPhone, ou Android 12 et plus récent.** Si le nom n'ouvre rien (un Android plus ancien, une box
  qui isole ses appareils, *DNS privé* sur le téléphone), l'adresse marche toujours : le QR code la
  donne.
- **À la maison seulement** : pas [par un VPN](#par-votre-propre-vpn--mh---lan---vpn), où ce genre de nom ne passe pas.
- Le PC renommé dans Windows : l'adresse continue de marcher, le nom demande de renouveler le
  certificat.

### Le certificat des téléphones : ce dont il répond, le renouveler, le révoquer

Installer une autorité de certification sur un téléphone est un acte de confiance : le téléphone
accepte alors toute page signée par elle. Celle que `mh` crée est donc limitée :

- **des adresses du domicile et de Tailscale seulement** (`10.x`, `172.16–31.x`, `192.168.x`, et
  `100.64–127.x`) et le nom de ce PC (`<nom>.local`), jamais le nom d'un site web : qui volerait sa clé pourrait imiter une page de
  votre réseau domestique ou de votre réseau Tailscale, pas votre banque. `mh` n'ouvre
  sa page sur une adresse de Tailscale
  [que si vous le demandez](#par-votre-propre-vpn--mh---lan---vpn) ;
- **cinq ans** ; la carte du PC et la page du téléphone donnent la date, et la carte prévient 60
  jours avant la fin, pour que vous puissiez le renouveler et passer à temps sur chaque téléphone ;
- la clé de ce que le téléphone installe (`ca.crt`) n'est **gardée nulle part** : elle signe une
  fois, en mémoire. La clé qui signe la page, `issuer.key`, reste dans
  `C:\Users\<vous>\media-hygiene\lan\authority-1\`. Ni [`mh backup`](backup.md) ni
  [`mh push`](push.md) ne la copient. Ne copiez pas vous-même le dossier `lan` sur un partage ou
  dans un dossier synchronisé.

**Créée par une version précédente (0.5 ou avant)**, l'autorité n'a pas cette limite et dure
20 ans : qui aurait copié `ca.key` pourrait imiter n'importe quel site web auprès de vos
téléphones. Elle continue de fonctionner, rien ne change tout seul, et la carte du PC le dit
(*⚠ Le certificat des téléphones a été créé par une version précédente*).

**La renouveler**, sur le PC seulement : **Renouveler le certificat** sur la carte *Sur votre
téléphone*. Une question est posée d'abord, car chaque téléphone a ensuite besoin de son nouveau
certificat (les téléphones restent appairés) :

1. Sur le téléphone, supprimez l'ancien. **Android** : dans *Paramètres*, cherchez *Certificats
   utilisateur* (ou *Identifiants de confiance › Utilisateur*), puis *Media Hygiene (this PC)* ›
   *Supprimer*. **iPhone, iPad** : *Réglages › Général › VPN et gestion de l'appareil*, le profil
   *Media Hygiene (this PC)* › *Supprimer*.
2. Installez le nouveau [comme la première fois](#une-fois-par-téléphone--installer-le-certificat).

L'ancienne autorité fonctionne jusqu'à ce que la nouvelle soit écrite en entier, puis sa clé est
supprimée. Interrompu (une coupure de courant), le renouvellement laisse soit l'ancienne, soit la
nouvelle, jamais un mélange : la carte dit laquelle.

**La révoquer** (un téléphone donné, une clé copiée, plus de `mh --lan`) : supprimez le certificat
**de chaque téléphone**, étape 1 ci-dessus. Cela seul met fin à la confiance du téléphone. Sur le
PC, arrêtez `mh` et supprimez le dossier `lan` : le prochain `mh --lan` crée une nouvelle autorité,
à installer et à appairer à nouveau.

### Média Hygiène comme une app sur le téléphone

Une fois appairé en HTTPS, le téléphone peut garder la page d'accueil comme une app, avec le
suricate pour icône : **Android** (Chrome) propose *Installer l'application* (ou ⋮ › *Ajouter à
l'écran d'accueil*) ; sur un **iPhone**, Safari le dit en une ligne : *Partager*, puis *Sur
l'écran d'accueil*. L'icône ouvre alors directement la page d'accueil, sans QR code ni code.
Quand Média Hygiène ne tourne pas sur le PC, l'app montre le suricate endormi, *Média Hygiène
dort*, au lieu de l'erreur du navigateur, et rouvre la page d'elle-même dès que `mh` tourne.
Pendant qu'elle s'ouvre, un iPhone montre le suricate de l'écran de démarrage, pas une page blanche.
L'app ne garde que cette page : jamais une photo. Rien n'est publié : ni magasin, ni compte, ni
Internet.

Le téléphone n'ouvre pas la page ? La carte *Sur votre téléphone* dit pourquoi : *Aucun réseau
domestique trouvé* (la page s'ouvre pour le PC seul, rien n'échoue), ou Windows considère le
Wi-Fi comme **public** : passez-le en privé dans *Paramètres › Réseau et Internet › Wi-Fi ›
Réseau privé*. La première fois, Windows peut poser une fois la question pour Docker Desktop :
cochez **Réseaux privés**, puis **Autoriser**.

### Garder la page sur ce PC seulement

Pas de téléphone à la maison, ou vous n'en voulez pas ? Coupez-le une fois avec l'interrupteur **Ouvrir cette page aux téléphones** de la barre latérale de la page d'accueil (il écrit `config.toml`, le relit, et s'applique au prochain démarrage de `mh`), ou à la main dans `config.toml` :

1. Dans Windows PowerShell, ouvrez le fichier (`mh config` le crée la première fois) :

   ```powershell
   mh config
   notepad "$HOME\media-hygiene\config\config.toml"
   ```

2. Trouvez la ligne `lan = true` (sous `[review]`) et changez-la en :

   ```toml
   lan = false
   ```

3. Enregistrez, fermez le Bloc-notes, puis tapez `mh update` (il écrit le changement dans `mh`
   et le raccourci).

Dès lors, `mh` et son raccourci gardent la page sur ce PC : pas de carte *Sur votre téléphone*,
pas de question du pare-feu de Windows. Pour une soirée avec un téléphone, tapez `mh --lan` :
la page s'ouvre au Wi-Fi pour cette fois seulement. Pour la rouvrir à chaque fois, remettez
`lan = true`, puis `mh update`.

Windows PowerShell seulement pour l'instant.

## Vos albums, sur le téléphone

À la maison, montrez un album à la famille **sur votre propre téléphone**, sans la télé :
appairez-le une fois avec `mh --lan` (ci-dessus), puis touchez **Ouvrir les albums** sur sa page
d'accueil (ou, sur le PC, *Partager › Vos albums*). Les proches regardent votre écran et
n'appairent rien.

- **La liste** : chaque [album](library.md#mettre-des-photos-dans-un-album), sa couverture, ses
  dates, son lieu et combien de photos il contient.
- **Un album**, comme le montrent les grandes applications de photos : une **couverture** (la
  photo la plus nette du premier jour), le nom de l'album, ses dates et son lieu (nommé hors
  ligne, d'après le GPS des photos), puis une **mosaïque** groupée par jour, *lundi 10 juillet
  2023 · Héraklion*.
- **Un toucher** ouvre la photo en plein écran ; **un glissement** passe à la suivante ou à la
  précédente ; **un toucher** (ou le *Retour* du téléphone) la ferme. Les photos suivantes sont
  chargées d'avance.
- **Les vidéos** se lisent sur place, comme sur la télé : le H.264 tel quel ; un autre format
  (HEVC, AVI) est signalé, jamais converti.
- 🔒 **Lecture seule** : les albums se font et se changent sur le PC (*➖ Retirer*, *➕ Ajouter*,
  *🖼 Couverture*, [la référence des albums](../reference-albums.md)) ; le téléphone les montre.

| | |
|---|---|
| Vos photos | 🔒 Seulement lues. Le téléphone reçoit des images à sa taille (1440 pixels au plus, gardées dans `/cache`), un original seulement avec `[review] lan_phone_originals = true`. |
| Ce que le téléphone atteint | Les albums et **leurs** fichiers ; le reste de votre bibliothèque par *Rechercher* et *Parcourir* seulement (en lecture). |
| Où | Le Wi-Fi de la maison seulement, tant que `mh` tourne sur le PC (dit sur la page). |

## Voir vos photos hors de chez vous

| Où vous êtes | Que faire |
|---|---|
| Votre téléphone est loin de la maison, le PC est allumé à la maison | [`mh --lan --vpn`](#par-votre-propre-vpn--mh---lan---vpn) : le téléphone rejoint le PC par votre propre réseau privé |
| Vous avez emporté le portable (chez les beaux-parents) | `mh`, puis [répondez à la carte](#sur-un-autre-wi-fi-que-le-vôtre) : ce Wi-Fi voit la page pour cette session seulement |

⛔ **Ne redirigez jamais un port de votre box vers `mh`**, et ne le placez pas derrière une adresse
publique : ses pages sont faites pour le réseau d'une maison, pas pour tout Internet. `mh` refuse
une adresse publique dans tous les cas.

### Par votre propre VPN : `mh --lan --vpn`

Un VPN comme **Tailscale** ou **WireGuard** relie vos appareils comme s'ils étaient sur le même
Wi-Fi, où qu'ils soient. Le PC reste à la maison, allumé ; seuls vos appareils atteignent la page.

1. Installez le VPN sur le PC **et** sur le téléphone, et connectez les deux (voyez son propre
   site ; c'est le logiciel d'un autre éditeur, pas une partie de Media Hygiene).
2. Sur le PC, dans Windows PowerShell :

   ```powershell
   mh --lan --vpn
   ```

3. Avant de partir, sur le téléphone, VPN activé : scannez le QR code de la carte
   *Sur votre téléphone*, ou ouvrez son adresse et tapez le code. Le téléphone doit avoir
   [le certificat](#une-fois-par-téléphone--installer-le-certificat) ; s'il l'a déjà pour le Wi-Fi de
   la maison, il n'y a rien de plus à installer.
4. Hors de chez vous, activez le VPN et ouvrez la même adresse.

| | |
|---|---|
| Pour ce lancement seulement | Rien n'est enregistré : le prochain `mh` s'ouvre au Wi-Fi de la maison comme d'habitude, et l'adresse d'un VPN est à nouveau refusée. Tapez `--vpn` à chaque fois. |
| À la place du Wi-Fi | La page s'ouvre sur l'adresse du VPN **seulement** : une télé ou un téléphone sans le VPN ne l'atteint pas, même à la maison. |
| Appairé | Une fois de plus sur cette adresse, puis pour de bon comme à la maison. Famille, invités, lecture seule : les mêmes règles. |
| Aucun VPN trouvé | La carte le dit et la page reste sur ce PC : connectez le VPN, puis retapez la commande. |

### Sur un autre Wi-Fi que le vôtre

La première fois que la page s'ouvre à un réseau, `mh` le retient comme **votre maison**. Sur un
autre (chez les beaux-parents, à l'hôtel), la page reste sur le PC et la carte *Sur votre téléphone*
demande :

- **Ouvrir pour cette session seulement** : jusqu'à l'arrêt de `mh`. Les appareils appairés à la
  maison doivent taper le code affiché, sauf si vous cochez **Accepter sans code les appareils
  appairés à la maison** ;
- **C'est ma maison : ouvrir ici à chaque fois** : après un déménagement ou avec une nouvelle box.
  Ce réseau s'ajoute à ceux déjà retenus.

La page redémarre et revient d'elle-même en quelques secondes ; un audit en cours s'arrête, ce qu'il
a lu est gardé. Un réseau que Windows considère comme **public** n'est jamais retenu sans votre clic.
[`mh slideshow --lan`](slideshow.md) pose la même question dans sa fenêtre (Entrée : non).

`mh` reconnaît votre maison à l'adresse matérielle de sa box. Elle reste dans
`C:\Users\<vous>\media-hygiene\home-network.txt` : jamais envoyée, jamais affichée, jamais copiée
par [`mh push`](push.md) ni [`mh backup`](backup.md). Supprimez ce fichier pour oublier toutes les
maisons : le prochain réseau privé devient alors la nouvelle.

## Une clé USB ou un NAS qui va et vient

`mh` démarre la page d'accueil avec ce qui est là, et suit le reste tant que la page est ouverte.

| | Ce qui se passe |
|---|---|
| **Un disque ou une clé pas branchés** | La page démarre sans leur dossier (une ligne dans la fenêtre : *pas branché, affiché dès qu'il l'est*). `mh` regarde vos dossiers toutes les 3 secondes : une fois branché, la page redémarre avec lui (2 à 3 secondes, estimé). |
| **Un disque retiré** | La même chose dans l'autre sens : la page redémarre sans lui. |
| **Un NAS éteint au démarrage de la page** (votre sauvegarde) | La page démarre sans lui. `mh` frappe à sa porte une fois par minute, sans l'attendre ; dès qu'il répond, la page redémarre avec lui. Seulement si son mot de passe est gardé, ou a été tapé dans cette fenêtre : rien n'est redemandé. |
| **Un NAS qui se met en veille** | La page reste ouverte, et rien ne frappe pour le réveiller. Une de ses photos que vous ouvrez a quelques secondes pour venir, puis elle est dite hors de portée. |

La page ne redémarre jamais pendant qu'elle travaille sur vos photos (un audit, une étape) : elle
attend la fin. **Un onglet ouvert suit tout seul** : il se recharge une fois la page redémarrée, là
où vous étiez. L'arrêt de Media Hygiene n'est annoncé que si rien n'a répondu pendant 5 secondes.

**Une photo dont le disque est absent** reste dans la photothèque : sa vignette montre un *Pas
branché* gris (ou *NAS injoignable*) à la place de l'image quand aucun aperçu n'a été gardé, et la
grande vue dit quel dossier brancher, ou que le NAS ne répond pas. Rien n'est supprimé, et rien
n'est noté comme illisible : branchez-le, la photo est de retour. Sur la télé, une telle photo est
passée.

**Pour retirer une clé USB**, prenez **⏏ Retirer la clé USB (E:)** en haut de la page : elle libère
la clé, vous l'éjectez dans Windows, et la page dit quand vous pouvez la retirer
([`mh eject`](launcher.md#retirer-une-clé-usb--mh-eject)).

## Montrer des photos à des visiteurs

Une tablette chez les beaux-parents, le téléphone d'un ami à la maison : appairez-le comme
**invité**, il ne voit que les albums choisis pour les invités, jamais le reste de votre
photothèque.

1. Sur le PC, ouvrez un album (*Partager › Vos albums*, puis l'album) et cochez
   **🧳 Montrer aux invités**. Cochez autant d'albums que vous voulez ; la coche est enregistrée
   dans `albums.json` et relue.
2. Sur la carte *Sur votre téléphone* de la page d'accueil, choisissez **🧳 Invité** : la carte
   affiche le code des invités et son QR code (celui de la **👪 Famille** reste pour vos
   propres téléphones).
3. Sur l'appareil du visiteur, scannez le QR code ou tapez le code, comme pour un téléphone.

| | 👪 Famille | 🧳 Invité |
|---|---|---|
| Voit | Toute la photothèque (*Rechercher*, *Parcourir*), les albums, les rapports | Les albums cochés **Montrer aux invités**, leurs photos et vidéos |
| Le reste | Lecture seule | Rien : toute autre adresse répond *introuvable* |
| Appairé | 400 jours (HTTPS) ou ce lancement | Jusqu’à minuit le jour de l’appairage : le lendemain, il reçoit la page d’appairage et tape à nouveau le code des invités (*Oubliez*-le plus tôt sur la carte du PC) |

Décochez un album : il disparaît des appareils des invités à leur prochain geste. La carte du
PC liste chaque appareil, *Invité* et l’heure où son appairage prend fin à côté de son nom. Pour une seule fois, le lien 🔗 d'un
album (24 heures, sans appairage) reste là.

## Le clavier, la palette, le thème

| Touche | Ce qu'elle fait |
|---|---|
| <kbd>Entrée</kbd> | À l'ouverture, lance l'étape suivante : son bouton a le focus. |
| <kbd>Ctrl</kbd>+<kbd>K</kbd> ou <kbd>/</kbd> | *Que voulez-vous faire ?* : chaque action et chaque espace, trouvés par des mots de tous les jours (*téléphone*, *NAS*, *annuler*), puis les sections de la documentation (ouvertes dans un nouvel onglet) ; <kbd>↑</kbd> <kbd>↓</kbd> choisissent, <kbd>Entrée</kbd> lance. |
| <kbd>↑</kbd> <kbd>↓</kbd> | Dans le menu de gauche, d'un espace à l'autre (un seul arrêt de <kbd>Tab</kbd> pour tout le menu). |
| <kbd>?</kbd> | Les touches. |
| <kbd>Échap</kbd> | Ferme ce qui est ouvert. |

Un parcours au clavier seul : <kbd>Tab</kbd> une fois montre *Aller au contenu* ;
<kbd>Entrée</kbd> dessus saute le menu de gauche. <kbd>Maj</kbd>+<kbd>Tab</kbd> revient au menu,
<kbd>↓</kbd> jusqu'à *Nettoyer*, <kbd>Entrée</kbd> ouvre sa page. <kbd>Ctrl</kbd>+<kbd>K</kbd>,
tapez *téléphone*, <kbd>Entrée</kbd> : l'étape du téléphone se lance. Rechargez la page :
<kbd>Entrée</kbd> lance l'étape suivante. Le contour du focus ne s'affiche qu'au clavier ; les
messages passagers sont lus par les lecteurs d'écran.

Le thème suit Windows (clair ou sombre) ; **Auto**, **Clair** et **Sombre** en bas du menu de
gauche choisissent pour ce navigateur. Les animations s'arrêtent quand Windows demande moins de
mouvement. Les polices et les images viennent de l'image elle-même : la page ne demande rien à
aucun autre site.

## Options

| Option | Rôle |
|---|---|
| `--port PORT` | Port de la page, 8088 par défaut ; publiez le même. |

## Bon à savoir

- **Une clé USB, un disque ou un NAS qui va et vient** : la page le suit
  ([plus haut](#une-clé-usb-ou-un-nas-qui-va-et-vient)). Une commande tapée seule refuse toujours
  un dossier absent.
- La page ne répond qu'à `127.0.0.1` ou `localhost` (et, sous `mh --lan`, à l'adresse du PC pour
  un téléphone appairé), et seulement à ses propres boutons : un autre site ne peut pas choisir
  une étape à votre place.
- Fermer l'onglet de la page, ou Ctrl+C dans le terminal arrête la
  page et rend l'invite ; un audit en cours s'arrête entre deux fichiers. Un onglet fermé est vu
  une dizaine de secondes plus tard (*L'onglet de la page d'accueil a été fermé : la page d'accueil
  s'est arrêtée.*) ; un rechargement, ou un onglet laissé en arrière-plan, ne l'arrête jamais.
- Les étapes sont relues dans les dossiers de l'outil à chaque chargement de la page : ce
  qu'une autre fenêtre a fait apparaît au rechargement suivant. Un bouton d'une page dessinée
  avant un tel changement est refusé (*Les étapes ont changé depuis l'affichage de la page*) et
  la page remontre les étapes.
- `config.toml` est relu quand vous le modifiez, y compris pour le prochain audit lancé depuis la
  page. Une faute de frappe qui le rend illisible est signalée en haut de la page (*…config.toml
  ne peut pas être lu : … Les derniers bons réglages restent jusqu'à sa correction.*) ; la ligne
  disparaît une fois le fichier corrigé.
- Si la page s'arrête de façon inattendue (un bug, Docker à court de mémoire), `mh` la relance
  tout seul (*La page d'accueil s'est arrêtée de façon inattendue : relancée.*) ; un second arrêt
  dans la minute rend l'invite.

## Aller plus loin

- [`menu` : les mêmes étapes dans le terminal](menu.md)
- [`status` : où vous en êtes, en une seconde](status.md)

## L'aide intégrée

<details>
<summary><code>home --help</code></summary>

<!-- capture: help-home.txt -->
```text
 Utilisation : media-hygiene home [OPTIONS]

 La page d'accueil dans votre navigateur : où vous en êtes, l'étape suivante en
 un bouton, toutes les étapes des guides, les rapports.

╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --port          PORT [x>=1]  Port de la page. docker run le publie sous le   │
│                              même numéro sur votre ordinateur, par exemple   │
│                              -p 127.0.0.1:9000:9000 pour --port 9000. Par    │
│                              défaut :  port dans config.toml, 8088.          │
│ --help  -h                   Affiche ce message et quitte.                   │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [Toutes les commandes](../reference-commands.md) · [Documentation](../README.md)
