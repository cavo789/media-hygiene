# 0854 — `mh --lan`: the page's certificate is issued again before it ends

- **Priority**: Medium
- **Batch**: lan-security
- **Depends**: —
- **Files**: `src/media_hygiene/review/lan_tls.py`, `src/media_hygiene/review/lan_server_cert.py`, `src/media_hygiene/review/lan_authority.py`, `tests/unit/test_lan_https.py`

## Context

Seen while doing 0680 (2026-12-25), read in the code: the server certificate lasts 825 days
(`SERVER_DAYS`) and `certificates()` issues it again only when the PC's address changes. With a
fixed address, HTTPS breaks on every phone after about 27 months, with no message on the PC.

## What

- At start, issue the server certificate again when it ends within 60 days (a constant), whatever
  the address: the phones keep trusting the authority, nothing to install.
- The server certificate never outlives its authority; the PC's card warns some weeks before the
  authority itself ends (5 years), as each phone must then install a new one.

## Tests

- A certificate about to end is issued again, the authority unchanged; a fresh one is kept.
