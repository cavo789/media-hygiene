# 0853 — The pictures come back by themselves when a worker process dies

- **Priority**: Medium
- **Batch**: page-speed
- **Depends**: —
- **Files**: `src/media_hygiene/review/local_app.py`, `src/media_hygiene/review/preview_failure.py`, `src/media_hygiene/report/preview_cache.py`, `src/media_hygiene/search/pictures.py`, `tests/unit/test_preview_failure.py`

## Context

Left by 0313 (2026-12-25). Previews are rendered in a `ProcessPoolExecutor`. When one worker dies
(killed for lack of memory, a crash in a decoder), the whole pool is broken: every later picture
fails until `mh` starts again. *Measured* 2026-12-25: one worker killed after 4 good previews, and
the later ones fail with `BrokenProcessPool`. Since 0313 they answer 503 and one line is logged.

## What

- A served page replaces a broken pool by a new one, once for all the requests that saw it break.
- A photo that kills its worker must not loop: a limit on restarts, and the photo that was being
  rendered is not tried again in this run.
- The pool is shared with other commands: check who else holds it before replacing it.

## Tests

- A worker killed: the next previews answer 200.
- A picture that kills its worker each time: the restarts stop at the limit, the others show.
