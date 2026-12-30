# `pull` : vos photos de retour du NAS, après une panne

[Documentation](../README.md) › [Commandes](../reference-commands.md) › `pull` · 🇬🇧 [English](../../en/commands/pull.md)

> **Windows seulement.** Tapez-la dans **Windows PowerShell** : `mh pull`. Windows recopie ce
> qu'il a copié avec [`mh push`](push.md) ; le `mh` de WSL ou de Linux la refuse et donne cette
> même commande.

## En bref

**Un disque perdu, un dossier effacé : `mh pull` remet dans vos dossiers de photos ce qui leur
manque, depuis le dossier rempli par [`push`](push.md), chaque fichier vérifié, rien de remplacé
sur le PC.**

**Quand** : après une panne, ou un dossier supprimé par erreur. Pour une seule photo,
[`import`](import.md) ou une copie à la main va plus vite.

**Essayez** :

```powershell
mh pull
```

Elle dit ce qu'elle recopierait et demande avant le premier fichier.

## D'un coup d'œil

| | |
|---|---|
| Vos photos | ✋ Des fichiers ajoutés là où ils étaient ; aucun remplacé, déplacé ni supprimé. |
| Le dossier de sauvegarde | 🔒 Seulement lu (monté `:ro`) : jamais écrit, jamais effacé. |
| Besoin | Windows PowerShell ; le dossier rempli par `mh push` ; `/journal` ; `/cache`. |
| Annuler | `mh pull --undo <passage>` (la même chose que `mh undo <passage>`) : retire les copies que vous n'avez pas modifiées depuis. |
| Avec `mh` | `mh pull` ; `--from <le dossier de mh push>` ; `--folder <un dossier de photos>` ; `--undo <passage>` ; `--try`. |

## Après une panne

Un disque neuf, Windows réinstallé : dans cet ordre, dans **Windows PowerShell**.

1. Installez Docker Desktop, puis [écrivez `mh`](../start/01-first-audit.md#écrire-mh-une-fois)
   avec le dossier où étaient vos photos (créez-le, vide).
2. L'index et les réglages, pour que les audits n'aient pas à tout recommencer :

    ```powershell
    mh restore --config --from \\NAS\backup_photos\.mh-backups
    ```

3. Les photos :

    ```powershell
    mh pull --from \\NAS\backup_photos
    ```

    `--from` est nécessaire cette fois : le PC ne connaît plus le dossier de `mh push`.
4. `mh audit` : un fichier dont la taille et la date sont celles de l'index remis n'est pas relu.

**Le disque a une autre lettre**, ou il n'y a plus de `D:` : `mh pull` nomme la lettre et affiche la
commande à taper, avec un lecteur qui existe :

```powershell
mh pull --from \\NAS\backup_photos --folder "D/Photos=E:\Photos"
```

Le dossier `D\Photos` de la sauvegarde revient dans `E:\Photos`. Un dossier que `mh` ne connaît pas
encore est dit à la fin, avec sa ligne `mh folders add`.

## Essayer une restauration

Une sauvegarde jamais essayée n'est qu'un espoir. Ceci vérifie la vôtre, sans aucun risque :

```powershell
mh pull --try
```

La commande tire 20 photos au hasard dans la sauvegarde, les copie avec `robocopy` dans un nouveau
dossier des fichiers temporaires de Windows, compare chacune octet par octet (SHA-256) au fichier de
la sauvegarde, et à la photo du PC si elle n'a pas été modifiée depuis, puis supprime ce dossier. Vos photos et la
sauvegarde sont montées en lecture seule : rien n'est remis en place, rien n'y est écrit.

Le résultat est la ligne *Une restauration essayée* de
[*Mes photos sont-elles en sécurité ?*](../reference-safety.md#mes-photos-sont-elles-en-sécurité-),
qui donne aussi la commande : verte quand chaque photo est revenue, rouge quand l'une ne l'est pas
(nommée dans la fenêtre). Seul un essai compte ici, pas un vrai `mh pull`. Après 180 jours, la
ligne devient orange.

## Ce que fait un passage

1. **Compare** la sauvegarde au PC (tailles et dates, puis l'index), et dit combien de fichiers sont :
    - **à recopier** : absents de leur place, et de tous vos dossiers de photos ;
    - **déjà à leur place** : même taille et même date ;
    - **déplacés sur le PC depuis** (par [`sort`](sort.md), ou par vous) : reconnus à leur contenu,
      pas copiés une seconde fois. La copie identique d'une photo encore là compte comme telle
      aussi ;
    - **dans une autre version sur le PC** : modifiés depuis le dernier `push` ; nommés, laissés
      tels quels ;
    - **mis de côté volontairement** (`.removed` de la sauvegarde) : comptés, jamais remis.
      Recopiez-en un à la main s'il vous manque.
2. **Demande une fois**, et écrit chaque copie dans le journal avant de la faire.
3. **Copie** avec `robocopy` dans un dossier d'attente, `.mh-pull`, à côté des photos. Interrompue
   (Ctrl+C, une coupure de courant), aucun fichier coupé ne traîne parmi vos photos : retapez
   `mh pull`, elle continue.
4. **Vérifie** le SHA-256 de chaque copie avec celui que l'index connaissait, sinon avec le fichier
   de la sauvegarde, relu.
5. **Renomme** chaque copie prouvée à sa place ; Windows refuse de renommer quand un fichier est
   arrivé là entre-temps. Une copie différente est effacée et nommée.

Les dates sont celles des originaux. Ce qui n'a pas pu être copié est nommé ; la même commande
reprend de là.

## Options

| Option | Ce qu'elle fait |
|---|---|
| `--from DOSSIER` | Le dossier rempli par `mh push` (`\\NAS\backup_photos`, ou un dossier d'un disque) ; par défaut celui que `mh push` a retenu. |
| `--folder DOSSIER` | Ce dossier de photos seulement : `C:\Photos`, ou `"D/Photos=E:\Photos"` pour le remettre ailleurs. Répétable. |
| `--undo PASSAGE` | Retirer les copies de ce passage (`mh` seulement). |
| `--try` | Copier 20 photos dans un dossier temporaire, les comparer, les supprimer (`mh` seulement) : [essayer une restauration](#essayer-une-restauration). |

Lancée à la main (`docker run … media-hygiene pull --from …`), la commande ne fait que montrer le
plan.

## Bon à savoir

- Une sauvegarde sur un disque FAT ou exFAT arrondit les heures : l'audit suivant peut relire ces
  photos.
- L'annulation laisse les dossiers qu'elle vide.
- Fichiers que robocopy copie à la fois : `[push] threads` (`8`).

## Aller plus loin

- [`push`](push.md) : copier vos photos sur le NAS
- [`restore`](restore.md#après-la-perte-du-disque) : l'index et les réglages
- [`import`](import.md) : copier depuis n'importe quel dossier ce qui manque à vos photos

## L'aide intégrée

<details>
<summary><code>pull --help</code></summary>

<!-- capture: help-pull.txt -->
```text
 Utilisation : media-hygiene pull [OPTIONS]

 Windows seulement, par mh pull : après une panne, remettre dans vos dossiers
 de photos les fichiers que mh push a copiés sur le NAS, chacun vérifié ;
 jamais par-dessus un fichier (journalisé, annulable). Lancée ici, elle montre
 le plan.

╭─ Options ────────────────────────────────────────────────────────────────────╮
│ *  --from            DOSSIER  The folder mh push filled, as Windows writes   │
│                               it (\\NAS\backup_photos).                      │
│                               [required]                                     │
│    --folder          DOSSIER  Only this photo folder (C:\Photos).            │
│                               D/Photos=E:\Photos puts the folder that was on │
│                               D: back on E:. Repeatable.                     │
│    --help    -h               Affiche ce message et quitte.                  │
╰──────────────────────────────────────────────────────────────────────────────╯
```

</details>

---

← [Toutes les commandes](../reference-commands.md) · [Documentation](../README.md)
