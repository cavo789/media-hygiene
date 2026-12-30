# 5. Choisir la copie gardée

[Documentation](../README.md) › Nettoyer, étape 5 sur 15 · 🇬🇧 [English](../../en/clean/05-choose-the-kept-copy.md)

Entre des copies identiques, l'outil en garde une et marque les autres comme en trop. Son choix
est sensé, mais vous connaissez mieux vos dossiers. Trois options permettent de l'orienter, une à
la fois.

## Comment l'outil choisit

Pour chaque groupe de fichiers identiques, la première règle qui fait une différence décide :

1. un dossier **protégé** (voir plus bas) ;
2. un dossier **préféré**, dans l'ordre où vous les avez donnés ;
3. la copie qui a un [fichier compagnon](../reference-sidecars.md) (`.xmp`, `.aae`, `.thm`) : elle garde ses retouches ;
4. un nom qui ne ressemble pas à une copie : `IMG_0101.jpg` plutôt que `IMG_0101 (1).jpg` ou `IMG_0101 - Copie.jpg` ;
5. un nom choisi par quelqu'un plutôt que généré par un appareil ou une application : `Marie et Paul.jpg` plutôt que `IMG_1234.jpg` ou un simple numéro comme `162.mp4` ;
6. un dossier nommé par quelqu'un plutôt qu'un dossier générique ou qui ne dit qu'une date : `Vacances 2019` ou `Saint-Cyprien` plutôt que `DCIM\100CANON` ou `Juillet 2018` ;
7. la date la plus ancienne, puis le chemin le plus court, puis l'ordre alphabétique.

Les mêmes dossiers donnent toujours le même choix. Le rapport indique, pour chaque paire et
chaque groupe, la règle qui a décidé (*pourquoi : la date la plus ancienne*).

Le fichier gardé conserve son nom et son dossier ; le nom d'une copie mise de côté est perdu une
fois la quarantaine vidée. Regardez donc les paires de dossiers de l'audit : le dossier gardé est-il celui que vous voulez ?

Sans modifier aucun fichier : dans [`library`](../commands/library.md), **📁 Mes dossiers**, puis
**⋯** à côté d'un dossier, *Rôle de ce dossier* : aucun, protégé, préféré, sauvegarde ou exclu,
chacun avec sa conséquence. Les sections ci-dessous disent ce que fait chaque rôle.

## Préférer un dossier

Dans la bibliothèque de démonstration, `C:\Photos\2019\Vacances à la mer` est gardé plutôt que
`C:\Photos\Ancien téléphone` (ses dates sont plus anciennes). Pour garder plutôt les copies de
`Ancien téléphone`, nommez-le avec `--prefer`, après `audit` :

```powershell
mh audit --prefer "C:\Photos\Ancien téléphone"
```

<details>
<summary>Sans <code>mh</code> : la commande complète</summary>

```powershell
docker run --rm -it --cap-drop ALL --security-opt no-new-privileges `
  -v "C:\Photos:/data/c/Photos:ro" `
  -v "D:\Ancien disque:/data/d/Ancien disque:ro" `
  -v media-hygiene-cache:/cache `
  cavo789/media-hygiene --locale fr audit --prefer "C:\Photos\Ancien téléphone"
```

</details>

Écrivez le dossier comme Windows l'affiche. Les paires s'inversent :

<!-- capture: audit-prefer.txt|Dossiers partageant|<blank> -->
```text
Dossiers partageant des fichiers identiques
• 3 fichiers sont à la fois dans C:\Photos\Téléphone (gardés) et dans D:\Ancien
  disque\Téléphone (des copies que 'clean' déplace en quarantaine), 3,0 Mo à
  libérer avec 'purge'. D:\Ancien disque\Téléphone ne contient rien d'autre :
  c'est entièrement une copie de C:\Photos\Téléphone.
• 1 fichier est à la fois dans C:\Photos\Vidéos (gardé) et dans D:\Ancien
  disque\Vidéos (une copie que 'clean' déplace en quarantaine), 2,9 Mo à libérer
  avec 'purge'.
• 9 fichiers sont à la fois dans C:\Photos\Ancien téléphone (gardés) et dans
  C:\Photos\2019\Vacances à la mer (des copies que 'clean' déplace en
  quarantaine), 2,6 Mo à libérer avec 'purge'.
• 8 fichiers sont à la fois dans C:\Photos\Ancien téléphone (gardés) et dans
  D:\Ancien disque\Photos 2019 (des copies que 'clean' déplace en quarantaine),
  2,3 Mo à libérer avec 'purge'.
• 4 fichiers sont à la fois dans C:\Photos\2019\Vacances à la mer (gardés) et
  dans D:\Ancien disque\Photos 2019 (des copies que 'clean' déplace en
  quarantaine), 1,3 Mo à libérer avec 'purge'.
• 4 fichiers sont à la fois dans C:\Photos\2020\Noël (gardés) et dans D:\Ancien
  disque\Noël 2020 (des copies que 'clean' déplace en quarantaine), 1,2 Mo à
  libérer avec 'purge'. D:\Ancien disque\Noël 2020 ne contient rien d'autre :
  c'est entièrement une copie de C:\Photos\2020\Noël.
• 3 fichiers sont à la fois dans C:\Photos\Ancien téléphone (gardés) et dans
  C:\Photos\2019\Nouveau dossier (des copies que 'clean' déplace en
  quarantaine), 872,9 Ko à libérer avec 'purge'. C:\Photos\2019\Nouveau dossier
  ne contient rien d'autre : c'est entièrement une copie de C:\Photos\Ancien
  téléphone.
```

`--prefer` peut être répété : `--prefer "C:\Photos\Famille" --prefer "C:\Photos\Ancien téléphone"`.
Le premier l'emporte quand un fichier est dans les deux.

## Protéger un dossier

`--protect` va plus loin : le dossier n'est **jamais modifié**, et ses fichiers sont toujours les
copies gardées. Pensez à une bibliothèque de référence :

```powershell
mh audit --protect "C:\Photos\Famille"
```

(la partie `docker run … -v …` ne change pas ; seule la fin de la commande change)

Mesurez bien ce que cela veut dire : les fichiers identiques *ailleurs* sont mis de côté, puisque
la copie protégée est celle qui est gardée. Les fichiers cassés et les fichiers compagnons
orphelins d'un dossier protégé restent aussi en place.

## Exclure un dossier

`--exclude` retire un dossier de l'analyse : ses fichiers ne sont ni lus ni comparés. Utilisez-le
pour un dossier que l'outil ne doit même pas lire (une sauvegarde à vérifier est plutôt
[comparée](#comparer-une-sauvegarde-ou-un-ancien-disque)) :

```powershell
mh audit --exclude "D:\Ancien disque"
```

Il ne reste que les doublons de `C:\Photos` :

<!-- capture: audit-exclude.txt|Dossiers partageant|<blank> -->
```text
Dossiers partageant des fichiers identiques
• 8 fichiers sont à la fois dans C:\Photos\2019\Vacances à la mer (gardés) et
  dans C:\Photos\Ancien téléphone (des copies que 'clean' déplace en
  quarantaine), 2,3 Mo à libérer avec 'purge'. C:\Photos\Ancien téléphone ne
  contient rien d'autre : c'est entièrement une copie de C:\Photos\2019\Vacances
  à la mer.
• 3 fichiers sont à la fois dans C:\Photos\2019\Vacances à la mer (gardés) et
  dans C:\Photos\2019\Nouveau dossier (des copies que 'clean' déplace en
  quarantaine), 872,9 Ko à libérer avec 'purge'. C:\Photos\2019\Nouveau dossier
  ne contient rien d'autre : c'est entièrement une copie de
  C:\Photos\2019\Vacances à la mer.
• 1 fichier est présent plusieurs fois dans C:\Photos\2019\Vacances à la mer :
  un exemplaire est gardé (292,0 Ko à libérer).
```

## Comparer une sauvegarde ou un ancien disque

`--backup` (ou `backups` dans `[folders]` de `config.toml`) marque un dossier comme sauvegarde : il
est lu et comparé par contenu, **jamais modifié**, et ses copies ne sont jamais la raison du départ
d'un fichier de vos photos. Au contraire d'un dossier protégé, il ne garde rien : il est seulement
comparé, par taille puis par ses 64 premiers et 64 derniers Ko, jamais lu en entier
([vitesse](../commands/import.md#vitesse)).

```powershell
mh folders add --backup "D:\sauvegarde"
mh audit
```

`mh folders add --backup` la monte en lecture seule pour chaque commande, `clean` compris, et la
donne en `--backup` à `audit`, `review`, `clean` et `crosscheck`
([`launcher`](../commands/launcher.md#changer-vos-dossiers--mh-folders)).

Pour chaque dossier de sauvegarde, l'audit dit deux choses, le rapport les liste, et deux fichiers
à côté de `plan.csv` listent chaque fichier (chemins Windows, lisibles par Excel) :

- **Absents de la sauvegarde** (`backup-missing.csv`) : les fichiers de vos photos sans copie
  identique dans celle-ci. Ma sauvegarde est-elle complète ?
- **Seulement dans la sauvegarde** (`backup-only.csv`) : ses fichiers sans copie identique dans
  vos photos : supprimés de vos photos depuis, ou, sur un ancien disque, les fichiers à copier
  avant de l'effacer.

Bon à savoir :

- **Identique veut dire octet pour octet** (la même empreinte) : une copie redimensionnée ou
  recompressée ne compte pas comme sauvegardée.
- **`clean`, `review` et `crosscheck`** acceptent aussi `--backup` : ses fichiers restent hors des
  groupes de doublons, des quasi-doublons, des rafales et de l'analyse de Czkawka. `sort`, `album`
  et `xmp` n'y écrivent jamais non plus.
- **Un rôle par dossier** : un dossier de sauvegarde ne peut pas être aussi préféré, protégé ou
  exclu, ni se trouver dans un tel dossier ni en contenir un. L'outil le refuse et nomme les deux
  dossiers.
- **Durée** : le premier audit lit une sauvegarde comme n'importe quel dossier, ses fichiers
  comparés par empreinte quand un autre fichier a la même taille. Comptez environ 465 Mo par
  seconde (mesuré sur le PC du mainteneur, premier audit d'une photothèque) ; un vieux disque dur
  USB est plus lent. Les audits suivants la reprennent [du cache](../start/02-keep-the-cache.md).
- **Rien n'est copié** : l'outil dit quoi copier ; vous copiez.

## Ignorer un nom de dossier sur tous les disques

Certains dossiers reviennent partout : les `Thumbnails` d'un appareil, les aperçus `*.lrdata` de
Lightroom, la corbeille propre d'un NAS. Plutôt qu'un `--exclude` par chemin, `--exclude-name`
ignore un dossier **par son nom**, où qu'il soit :

```powershell
mh audit --exclude-name "Thumbnails,*.lrdata"
```

- Le nom couvre le nom **entier** du dossier, sans tenir compte de la casse : `Thumbnails`
  ignore `thumbnails` mais pas `Anciens Thumbnails`. `*` remplace n'importe quels caractères et
  `?` un seul : `.Trash-*`, `*.lrdata`.
- Répétez-le, ou séparez les noms par des virgules (un nom contenant une virgule : écrivez `?` à
  sa place). Un chemin (`D:\sauvegarde`) est refusé : un dossier précis, c'est `--exclude`.
- Même sens que `--exclude` : pas analysé, donc ni supprimé ni utilisé comme copie gardée.
  L'audit nomme les noms de dossiers qu'il ignore.

Ces noms s'ajoutent aux dossiers toujours ignorés, parce qu'ils ne contiennent jamais vos
photos : la corbeille de Windows (`$RECYCLE.BIN`, `System Volume Information`), Synology
(`@eaDir`, `#recycle`), QNAP (`@Recycle`, `.@__thumb`), les corbeilles Linux et macOS des disques
externes (`.Trash`, `.Trash-1000`, `.Trashes`), les caches de vignettes (`.thumbnails`) et le
dossier de l'outil lui-même (`media-hygiene` : quarantaine, rapports, cache). Une
corbeille n'est pas qu'un bruit : si sa copie était celle gardée, vider la corbeille perdrait la
photo. `media-hygiene config` les liste.

## Les options viennent après la commande

`--prefer`, `--protect`, `--exclude` et `--exclude-name` se placent **après** `audit` (et plus
tard après `clean` ou `review`). `--locale` est différent : il concerne tout l'outil, il se
place donc **avant** la commande :
`cavo789/media-hygiene --locale fr audit --prefer "C:\Photos\Ancien téléphone"`.

Vous tapez les mêmes options à chaque fois ? L'[étape 7](07-configuration-file.md) les écrit une
fois pour toutes dans un fichier.

---

← [4. Le rapport HTML](04-html-report.md) · [Documentation](../README.md) · Suivant : **[6. Seulement certains types de fichiers](06-file-types.md)** →
