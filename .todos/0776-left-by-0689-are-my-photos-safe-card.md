# 0776 — What 0689 left: *Are my photos safe?* — one card: copies, last push, last backup, journal, quarantine

- **Priority**: Medium
- **Batch**: safety-net
- **Depends**: 0436
- **Files**: `.todos/PARTIAL/PARTIAL_0689-are-my-photos-safe-card.md`, `src/media_hygiene/services/status.py`, `src/media_hygiene/services/status_parts.py`, `src/media_hygiene/review/home_app.py`, `src/media_hygiene/review/templates/home_draw.js.j2`, `src/media_hygiene/services/push_journal.py`, `documentation/en/reference-safety.md`
- **Maintainer check after**: a Windows measurement

Split from section 0689 of PARTIAL 0718 (`.todos/PARTIAL/PARTIAL_0718-code-left-in-partial-todos.md`), as decided by the maintainer in the review of 2026-11-12 (one TODO per remaining section). Source TODO: `.todos/PARTIAL/PARTIAL_0689-are-my-photos-safe-card.md`.

## Left (as listed in 0718; the source TODO has the full wording)

- **The restore drill (*Try now*)**: shown as "never tried", unknown, no button.
  → kept, built once `mh pull` (0436) is done (maintainer, inbox 2026-11-14).
- **The NAS's own listing**: "files newer than the push" counts the index's files whose
- **The backup's off-PC check** reads the archive's Windows path: `mh` mounts `/backups`
- The card with real values on the demo tree in each state (no target, old push,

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
