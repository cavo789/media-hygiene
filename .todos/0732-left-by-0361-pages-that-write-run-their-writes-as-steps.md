# 0732 — What 0361 left: Pages that change photos on the home server: their writes run as steps, followed live

- **Priority**: Low
- **Batch**: home
- **Depends**: —
- **Files**: `.todos/PARTIAL/PARTIAL_0361-pages-that-write-run-their-writes-as-steps.md`, `src/media_hygiene/review/shrink_views.py`, `src/media_hygiene/services/shrink.py`, `src/media_hygiene/review/home_step.py`, `src/media_hygiene/cli/safety.py`, `documentation/en/commands/shrink.md`, `documentation/fr/commands/shrink.md`
- **Maintainer check after**: a Windows run of the writing steps (item 5 needs the server's mounts)

Split from section 0361 of PARTIAL 0718 (`.todos/PARTIAL/PARTIAL_0718-code-left-in-partial-todos.md`), as decided by the maintainer in the review of 2026-11-12 (one TODO per remaining section). Source TODO: `.todos/PARTIAL/PARTIAL_0361-pages-that-write-run-their-writes-as-steps.md`.

## Left (as listed in 0718; the source TODO has the full wording)

- Items 1, 4: shrink's page (`--try`, its own container) moved to the home server under a prefix
- Item 5 (a write from the server fails on its read-only mounts): needs the server's mounts in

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
