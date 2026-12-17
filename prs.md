# PRs and branches (2026-12-17)

92 of our PRs merged so far; the full history is in GitHub (`gh pr list --author JamBalaya56562 --state all`) and `archive/pr-drafts.md`.

## Open PRs

#3591, #3592, #3593, #3596 and #3598 merged 2026-12-17 (MichaIng); their branches are deleted.

| PR | branch | fixes | state | note |
|---|---|---|---|---|
| #3604 | refactor/webhook-method | - (follow-up to #3591) | open | MichaIng's #3591 remark: method read as verb (POST/PUT) + body letter via re.fullmatch, no POST renaming; new test_every_method (9 methods) passes on old and new webhook.py; 881 passed; enhancement, Python, v0.45.0 |

## Prepared, not submitted

| branch | fixes | note |
|---|---|---|
| fix/disk-by-id-names | — (promised in #3565) | **held by the user ("まだ出さない")**; rebased 2026-12-17 onto 7aed373d (fb1f2e33), 883 passed |

## Ideas, not started

- MichaIng on #3592 approval (2026-12-17): not a fan of the hand-kept OPTIONS list in handlers/settings.py, accepts it for security ("fine for now"). Not requested; user decides.
- #883 still images outside the working schedule: set `snapshot_interval` at runtime via Motion `config/set` from wsswitch (Motion 4.7.1 snaps while paused, checked in `mlp_snapshot`); after #3584 (same file).
- Run the email/Telegram senders from the server instead of `on_event_start` (#2543 rest, MichaIng on #3544).
- Restrict "Run a Command" to one executable with literal arguments (MichaIng on #3544).
- API error answers found on #3524/#3525 reviews (2026-11-06): 500s on unknown camera, missing fields, missing media, timelapse args; check against current dev before work (details in `archive/README-2026-11.md`, Follow-up ideas).
- Pi 5 + libcamerify: 320x240 gives a green band (cause not looked into).

