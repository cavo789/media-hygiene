# 0735 — What 0430 left: HTTPS on the home network: a local CA, its download page, the `/lan` folder

- **Priority**: Medium
- **Batch**: phone
- **Depends**: —
- **Files**: `.todos/PARTIAL/PARTIAL_0430-phone-app-over-https.md`, `src/media_hygiene/review/lan.py`, `src/media_hygiene/review/lan_app.py`, `src/media_hygiene/review/listen.py`, `src/media_hygiene/review/doors.py`, `src/media_hygiene/services/launcher_lan.py`
- **Maintainer check after**: a check on a real iPhone (profile install)

Split from section 0430 of PARTIAL 0718 (`.todos/PARTIAL/PARTIAL_0718-code-left-in-partial-todos.md`), as decided by the maintainer in the review of 2026-11-12 (one TODO per remaining section). Source TODO: `.todos/PARTIAL/PARTIAL_0430-phone-app-over-https.md`.

## Left (as listed in 0718; the source TODO has the full wording)

- iOS `.mobileconfig` download (Safari installs the `.crt` as a profile already).
- `<pc>.local` (mDNS) as an alternative to the DHCP reservation.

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
