# `backup` : l'index et les réglages, gardés hors de Docker

[Documentation](../README.md) › [Commandes](../reference-commands.md) › `backup` · 🇬🇧 [English](../../en/commands/backup.md)

## En bref

**Ce que les audits et `mh tags` ont appris, à l'abri d'une remise à zéro de Docker.**

Le [cache](../reference-glossary.md#cache) (`/cache`) est un volume Docker, `media-hygiene-cache` :
un `docker volume prune`, une réinitialisation de Docker Desktop ou un nouveau WSL l'effacent. Il
contient l'index : l'empreinte de chaque fichier, ce que les audits ont lu, les mots de `tags`, les
descriptions, les visages — des heures de travail à refaire. `backup` écrit l'index et vos réglages
(`config.toml`, `people\*.toml`), chaque [journal](../reference-glossary.md#journal) (le
chemin du retour de chaque nettoyage et tri) et les choix pas encore appliqués (`decisions.json`,
`sort-decisions.json`, la liste des albums) dans un seul zip, `mh-backup-AAAAMMJJ-HHMMSS.zip`, dans
`$HOME\media-hygiene\backups` ; [`restore`](restore.md) le remet en place.

À ne pas confondre avec `--backup` (un dossier
[comparé](../clean/05-choose-the-kept-copy.md#comparer-une-sauvegarde-ou-un-ancien-disque)) ni avec
[`push`](push.md) (vos photos copiées sur le NAS) : `backup` garde la mémoire de l'outil, jamais une
photo.

**Quand** : après un long `mh tags` ou `mh people`, avant une mise à jour ou une réinitialisation de
Docker Desktop.

## D'un coup d'œil

| | |
|---|---|
| Vos photos | 🔒 Ni lues ni modifiées. |
| Besoins | `/cache` (l'index), `/config`, `/backups` (où va l'archive). |
| Écrit | Dans `/backups` seulement : l'archive ; les 3 plus récentes sont gardées, les plus anciennes supprimées. |
| Avec `mh` | `mh backup` : `mh` monte `$HOME\media-hygiene\backups` pour `backup` et `restore` seulement. |

## Lancer

Dans Windows PowerShell :

```powershell
mh backup
```

L'index est copié par la sauvegarde propre à SQLite (cohérente même si une autre fenêtre le lit),
puis l'archive est **relue sur le disque** : chaque fichier comparé à son SHA-256 de
`manifest.json`, l'index vérifié en entier (`PRAGMA integrity_check`). La fenêtre montre alors
l'archive, sa taille et les lignes de chaque table relues (`files`, `tags`, `descriptions`,
`meanings`, `faces`).

### Une copie hors du PC

Sur `C:` seul, l'archive protégerait d'une fausse manœuvre, pas d'une panne du disque. `mh` la
copie donc lui-même dans un autre dossier, une fois relue :

- quand [`push`](push.md) a une cible (le NAS), dans son dossier `.mh-backups`
  (`\\NAS\backup_photos\.mh-backups`), sans option ;
- ailleurs avec `--to` : `mh backup --to E:\mh-backups` (une clé USB, un autre partage).

Ce dossier garde les 3 mêmes archives que le PC ; une copie est écrite entière ou pas du tout,
puis relistée : `Relu : 3 archive(s) dans …`. Un NAS qui ne répond pas est signalé, et l'archive
reste sur le PC ; un dossier donné avec `--to` qui ne s'ouvre pas arrête la commande. Il y a donc
deux copies : un [`restore`](restore.md) fonctionne NAS éteint, depuis celle du PC.

L'archive la plus récente est ensuite **relue depuis ce dossier**, et son SHA-256 comparé à celui
de l'archive du PC : c'est seulement s'ils sont égaux que la ligne *La mémoire de l'outil* de
[*Mes photos sont-elles en sécurité ?*](../reference-safety.md#mes-photos-sont-elles-en-sécurité-)
devient verte. La sauvegarde suivante la remet à l'orange jusqu'à ce que sa propre copie soit relue.

`backup` fonctionne **pendant qu'une page est ouverte** ou qu'un audit tourne : il ne fait que lire,
et un réglage enregistré pendant ce temps part entier, ancien ou nouveau. Seul `restore` est alors
refusé.

Avec `docker run`, montez vous-même le dossier des archives :

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v media-hygiene-cache:/cache `
  -v "$HOME\media-hygiene\config:/config" `
  -v "$HOME\media-hygiene\backups:/backups" `
  cavo789/media-hygiene backup
```

## Bon à savoir

- Pas dans l'archive : les aperçus (refaits par les rapports), les modèles (téléchargés à nouveau),
  les mots de passe du NAS (lisibles par votre compte Windows sur ce PC seulement).
- Les journaux y sont bien qu'ils vivent hors du volume : un `C:` réinstallé les perd, et `undo`
  avec eux. `restore` ne remet que les journaux et fichiers de choix absents, jamais par-dessus
  un fichier présent.
- Les 3 archives les plus récentes sont gardées dans `$HOME\media-hygiene\backups` ; une quatrième
  supprime la plus ancienne, dit en une ligne.

## Pour aller plus loin

- [`restore` : remettre une sauvegarde](restore.md)

## L'aide intégrée

<details>
<summary><code>backup --help</code></summary>

<!-- capture: help-backup.txt -->
```text
 Utilisation : media-hygiene backup [OPTIONS]

 🔒 Lecture seule : ne modifie jamais vos photos. Sauvegarde l'index et les
 réglages dans une archive hors du volume de cache de Docker, relue.

╭─ Options ────────────────────────────────────────────────────────────────────╮
│ --help  -h        Affiche ce message et quitte.                              │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [Toutes les commandes](../reference-commands.md) · [Documentation](../README.md)
