# 0736 — What 0432 left: The home page installs as an app: manifest, service worker, offline meerkat, shared splash

- **Priority**: Medium
- **Batch**: phone
- **Depends**: —
- **Files**: `.todos/PARTIAL/PARTIAL_0432-phone-installable-app.md`, `src/media_hygiene/review/lan_paths.py`, `src/media_hygiene/review/home_assets.py`, `src/media_hygiene/assets/images/meerkat-asleep.webp`, `src/media_hygiene/assets/images/meerkat-splash.webp`
- **Maintainer check after**: a check on a real iPhone (startup images)

Split from section 0432 of PARTIAL 0718 (`.todos/PARTIAL/PARTIAL_0718-code-left-in-partial-todos.md`), as decided by the maintainer in the review of 2026-11-12 (one TODO per remaining section). Source TODO: `.todos/PARTIAL/PARTIAL_0432-phone-installable-app.md`.

## Left (as listed in 0718; the source TODO has the full wording)

- iOS startup images per screen size (`apple-touch-startup-image` with `media` queries):

## How to proceed

- Check each item against the code first: some may be done already and only unticked (then say so and close them).
- File follow-ups for what is really left; every figure says *measured* or *estimated*; a new limit: say whether it should be a setting.
- Documentation EN + FR and French strings when something user-facing changes.
- Part of this needs the maintainer (see *Needs maintainer*): do the code part, leave the rest said in the report, never guess it.

## Decided (2026-12-30)

By the maintainer, before an unattended run:

- The code, its tests and its docs do not wait for the check of the header: it comes after,
  before the merge. Put it in the feedback file and the pull request with the exact command,
  and say plainly that it was not run.
