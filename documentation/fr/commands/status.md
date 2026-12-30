# `status` : où en suis-je ?

[Documentation](../README.md) › [Commandes](../reference-commands.md) › `status` · 🇬🇧 [English](../../en/commands/status.md)

## En bref

**De retour après quelques jours ? Savoir en une seconde où vous en êtes, et la prochaine étape
à faire.**

Vous ne savez plus quelle exécution est en [quarantaine](../reference-glossary.md#quarantaine), ni si un tri a été appliqué ? `status`
lit les dossiers de l'outil, sans analyser vos photos (environ une seconde), vous dit où vous en
êtes, puis donne **une** étape suivante, en commande complète.

**Quand** : chaque fois que vous revenez à vos photos, ou que vous ne savez plus ce qui a été
fait.

**Essayer** :

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v media-hygiene-cache:/[cache](../reference-glossary.md#cache) `
  -v "$HOME\media-hygiene\reports:/reports" `
  -v "$HOME\media-hygiene\journal:/journal" `
  -v "$HOME\media-hygiene\quarantine:/quarantine" `
  cavo789/media-hygiene --locale fr status
```

## D'un coup d'œil

| | |
|---|---|
| Vos photos | 🔒 Jamais modifiées, même pas lues : aucune analyse. |
| Il faut | Rien ; il lit ce que vous montez. |
| Conseillé | Les mêmes dossiers de l'outil que pour `clean` : `/reports`, `/journal`, `/quarantine`, `/cache`. |
| Écrit | Rien. |
| Annuler | Rien à annuler. |
| Avec `mh` | `mh status` : chaque dossier est monté pour vous. Depuis la page d'accueil, cette étape affiche ce qu'elle écrit dans la page elle-même (rien dans le terminal) ; tapée, elle écrit comme avant. |

## Lancer

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\reports:/reports" `
  -v "$HOME\media-hygiene\journal:/journal" `
  -v "$HOME\media-hygiene\quarantine:/quarantine" `
  cavo789/media-hygiene --locale fr status
```

## Ce qu'il dit

Sous le titre *Où vous en êtes* :

- **le dernier audit ou nettoyage** : quand, et ce qu'il a trouvé ;
- **la quarantaine** : combien de fichiers, quelle place, depuis quand ;
- **les exécutions que `undo` peut encore restaurer**, avec la commande `undo` complète : celles
  des 7 derniers jours, et toujours la plus récente ([`history`](history.md) liste les plus
  anciennes) ;
- **les rafales encore à voir** et les décisions de `review` pas encore appliquées ;
- **la dernière proposition de `classify`**, et si `sort` l'a appliquée ;
- **où en est le tri, lu dans l'arborescence elle-même**
  ([la convention](../sort/04-classify.md#la-convention--année-mois-événement)) : *Trié : 62 % ·
  rien de spécial : 9 % · reste : 16 400 fichiers dans 214 dossiers.* Un fichier dans
  `année/année-mois/<nom>` est trié, un fichier posé directement dans `année/année-mois` a été vu
  (rien de spécial), tout le reste est à faire — quoi qui l'y ait mis, un déplacement dans
  l'Explorateur compris (après le prochain audit). Vos dossiers protégés et vos sauvegardes sont
  comptés à part. Puis **les dix plus gros dossiers restants**, avec
  `mh library --folder "<dossier>"` pour en ouvrir un dans la page de recherche, choisir, puis
  *📂 Déplacer vers un événement…* ;

puis, sous *Mes photos sont-elles en sécurité ?*, une ligne par filet de sécurité, 🟢 en ordre,
🟠 à regarder, 🔴 manquant, ⚪ inconnu d'ici ([la carte](../reference-safety.md#mes-photos-sont-elles-en-sécurité-)) :
le dernier [`push`](push.md) et les fichiers absents de sa copie, si cette copie est hors de ce PC,
la dernière [`backup`](backup.md) et si elle est aussi hors de ce PC, le retour arrière de
[`undo`](undo.md), la quarantaine, les fichiers abîmés et où en est la relecture, la dernière
restauration [essayée](pull.md#essayer-une-restauration) ;

puis **une** étape suivante, en commande complète prête à coller. Une quarantaine de plus de
30 jours est la première chose qu'il propose de vider avec [`purge`](purge.md).

## Bon à savoir

- `status` n'a pas d'option.
- Un dossier non monté est signalé, jamais une erreur : montez celui qu'il nomme pour en savoir plus.
- Les 30 jours sont `purge_hint_days`, dans la section `[clean]` de `config.toml`.

## Pour aller plus loin

- [9. Annuler, historique, purge : où en suis-je ?](../clean/09-undo-history-purge.md#où-en-suis-je--status)
- [`history`](history.md) : chaque exécution, en détail.

## L'aide intégrée

<details>
<summary><code>status --help</code></summary>

<!-- capture: help-status.txt -->
```text
 Utilisation : media-hygiene status [OPTIONS]

 🔒 Lecture seule : ne modifie jamais vos photos. Où en suis-je ? Le dernier
 audit, la quarantaine, ce qu'il reste : sans analyse.

╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --help  -h        Affiche ce message et quitte.                              │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [Toutes les commandes](../reference-commands.md) · [Documentation](../README.md)
