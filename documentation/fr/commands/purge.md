# `purge` : vider la quarantaine pour de bon

[Documentation](../README.md) › [Commandes](../reference-commands.md) › `purge` · 🇬🇧 [English](../../en/commands/purge.md)

## En bref

**Récupérer la place pour de bon, une fois que vous avez vérifié ce que contient la
quarantaine.**

`clean` n'efface jamais : il déplace les copies en trop en [quarantaine](../reference-glossary.md#quarantaine). `purge` supprime **pour
de bon** la quarantaine d'une exécution, ou de toutes. C'est la seule commande qui efface du
contenu (avec `clean --delete`, si vous l'utilisez), et elle le dit avant de demander.

**Quand** : une fois vu ce que la quarantaine contient, en photos ([`mh undo --pick`](undo.md#remettre-quelques-photos) ;
sur la page d'accueil, *Libérer la place de la quarantaine* le propose d'abord, et *Place sur le disque* et *Historique et annulation* ont un lien *Purger* par exécution, qui montre d'abord ses fichiers), quand
vous avez besoin de la place ; [`status`](status.md) vous rappelle une quarantaine de plus de 30
jours.

**Essayer** :

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges -v "$HOME\media-hygiene\quarantine:/quarantine" cavo789/media-hygiene --locale fr purge
```

## D'un coup d'œil

| | |
|---|---|
| Vos photos | ⚠️ Efface les fichiers de la quarantaine ; vos dossiers eux-mêmes ne sont pas touchés. |
| Il faut | `/quarantine`, en écriture. |
| Conseillé | Les mêmes options `-v` que votre `clean` (ou `mh purge`). |
| Écrit | Rien : il supprime les dossiers de quarantaine. |
| Annuler | **Impossible** : après une purge, `undo` ne peut plus ramener ces fichiers. |
| Avec `mh` | `mh purge`, `mh purge <exécution>`. |

## Lancer

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "$HOME\media-hygiene\quarantine:/quarantine" `
  cavo789/media-hygiene --locale fr purge
```

Il prévient que les fichiers ne pourront pas revenir, donne combien de fichiers et quelle place,
puis demande : *Effacer la quarantaine de 20261011-100826 (41 fichiers, 16,4 Mo) ? [o/N]*.
Avec `o` : *✅ Quarantaine vidée : 16,4 Mo libérés.*

## Options

| Option | Rôle |
|---|---|
| `EXÉCUTION` | Seulement la quarantaine de cette exécution (voir [`history`](history.md)) ; toutes par défaut. |
| `--yes`, `-y` | Ne pas demander. |
| `--to DOSSIER` | Copier d'abord la quarantaine dans `DOSSIER`, vérifier chaque octet de la copie, et seulement ensuite l'effacer. |

## Garder une copie ailleurs : `--to`

Plutôt qu'effacer, `purge --to` sort la quarantaine du PC : un partage NAS, un disque externe ou
le dossier synchronisé d'un cloud (OneDrive, Dropbox…), monté dans le conteneur :

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "$HOME\media-hygiene\quarantine:/quarantine" `
  -v "\\NAS\archives_quarantaine:/archive" `
  cavo789/media-hygiene purge --to /archive
```

- Chaque exécution va dans `<dossier>/<exécution>/<disque>/…` (`C` pour la quarantaine par
  défaut, `D` pour celle de `D:`…) : deux quarantaines ne se mélangent jamais.
- L'espace libre du dossier est vérifié d'abord ; un seul fichier absent, d'une autre taille ou
  d'autres octets, ou modifié pendant la copie, et cette exécution n'est **pas** effacée.
- Le dossier synchronisé d'un cloud prouve la copie locale, pas l'envoi : c'est aussi sûr que
  votre synchronisation.
- Pour récupérer une exécution : recopiez chacun de ses dossiers `<disque>` dans la quarantaine
  de ce disque (`<dossier>/<exécution>/C` → `quarantine\<exécution>`), puis lancez
  [`undo <exécution>`](undo.md).
- Sans `--to` (et sans `--yes`), `purge` rappelle cette option avant sa question.

## Bon à savoir

- **Les copies uniques, montrées d'abord** : un fichier mis de côté comme copie exacte a
  toujours son jumeau gardé ; un quasi-doublon, une photo de rafale, un déchet ou un fichier
  illisible n'en a pas. Avant sa question, `purge` les liste (*37 fichiers mis de côté
  n'existent nulle part ailleurs*), puis demande une seule fois en les nommant (*Cela comprend
  les 37 fichiers listés ci-dessus*) : non, et rien n'est effacé. La page de la quarantaine les
  liste de même au-dessus de son bouton *Effacer*. Un fichier envoyé sur le NAS
  avant d'être mis de côté est dit à part (*5 fichiers n'existent que sur le NAS*) : le dernier
  [`push`](push.md) l'y a trouvé, même chemin, même taille, même date, mêmes 64 premiers et
  derniers Ko ; le push suivant déplace cette copie dans `.removed`, qui ne compte pas comme une
  copie. `purge` n'ouvre pas le NAS : elle dit quel dossier a été lu, et quand. Un dossier déplacé
  ou vidé depuis n'est pas vu.
- Une quarantaine vide dit *La quarantaine est vide* et ne fait rien.
- Un nom d'exécution sans quarantaine est refusé : *L'exécution … n'a pas de quarantaine*.
- La quarantaine contient ce que `clean` a déplacé (copies en trop, fichiers illisibles, fichiers
  compagnons orphelins, quasi-doublons et photos de rafale que vous avez écartés) et ce que `sort`
  a mis de côté (`Thumbs.db` et consorts). Les photos de rafale et les quasi-doublons ne sont
  **pas** des copies : une fois purgés, rien ne peut les reconstruire.

## Pour aller plus loin

- [9. Annuler, historique, purge](../clean/09-undo-history-purge.md#vider-la-quarantaine--purge)
- [Comment vos photos restent en sécurité](../reference-safety.md#rien-nest-effacé-tant-que-vous-ne-lancez-pas-purge)

## L'aide intégrée

<details>
<summary><code>purge --help</code></summary>

<!-- capture: help-purge.txt -->
```text
 Utilisation : media-hygiene purge [OPTIONS] [run_id]

 Effacer pour de bon la quarantaine d'une exécution : avec 'clean --delete', la
 seule façon dont l'outil supprime du contenu.

╭─ Arguments ──────────────────────────────────────────────────────────────────╮
│   run_id      RUN  Exécution dont la quarantaine est effacée ; toutes par    │
│                    défaut.                                                   │
╰──────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --yes   -y               Ne pas demander de confirmation (remplace           │
│                          clean.confirm).                                     │
│ --to            DOSSIER  Copier d'abord la quarantaine dans ce dossier,      │
│                          vérifier chaque octet de la copie, et seulement     │
│                          ensuite l'effacer.                                  │
│ --help  -h               Affiche ce message et quitte.                       │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [Toutes les commandes](../reference-commands.md) · [Documentation](../README.md)
