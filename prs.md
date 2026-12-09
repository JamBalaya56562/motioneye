# PRs and branches (2026-12-06)

84 of our PRs merged so far; the full history is in GitHub (`gh pr list --author JamBalaya56562 --state all`) and `archive/pr-drafts.md`.

## Open PRs

| PR | branch | fixes | state | note |
|---|---|---|---|---|
| #3585 | fix/slider-touch | #771 | approved | pointer events + `touch-action: pan-y`; Playwright only, not on a real phone; vivarium preview offered, no answer |
| #3591 | enh/webhook-put | #852 | review required | PUT/PUTf/PUTj; config.py method check extended (dev added it after the branch); 781 passed |
| #3592 | enh/login-enable-reboot | #1290 | review required | GET /login/ returns enable_reboot; openapi.json updated; 780 passed |

All three: milestone v0.45.0, assignee set; #3585 CodeFactor re-run by re-push on 2026-12-02 (missed webhook during GitHub's 2026-12-01 incident).

## Prepared, not submitted

| branch | fixes | note |
|---|---|---|
| enh/invert-mask | #926 | "Invert Mask" button; new English string |
| enh/remote-ui-link | #1358 | "Remote motionEye UI" link for remote cameras |
| enh/rtsps | #2914 | rtsps:// cameras; certificate checked unless the "Verify certificate" switch of #3590 is off (done 2026-12-10, 5203670d); openapi.json scheme lists + verify description updated; #2913 is its duplicate; dialog not clicked through yet |
| fix/disk-by-id-names | — (promised in #3565) | **held by the user ("まだ出さない")** |

## Ideas, not started

- #883 still images outside the working schedule: set `snapshot_interval` at runtime via Motion `config/set` from wsswitch (Motion 4.7.1 snaps while paused, checked in `mlp_snapshot`); after #3584 (same file).
- Run the email/Telegram senders from the server instead of `on_event_start` (#2543 rest, MichaIng on #3544).
- Restrict "Run a Command" to one executable with literal arguments (MichaIng on #3544).
- API error answers found on #3524/#3525 reviews (2026-11-06): 500s on unknown camera, missing fields, missing media, timelapse args; check against current dev before work (details in `archive/README-2026-11.md`, Follow-up ideas).
- Pi 5 + libcamerify: 320x240 gives a green band (cause not looked into).
