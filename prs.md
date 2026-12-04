# PRs and branches (2026-12-03)

81 of our PRs merged so far; the full history is in GitHub (`gh pr list --author JamBalaya56562 --state all`) and `archive/pr-drafts.md`.

## Open PRs

| PR | branch | fixes | state | note |
|---|---|---|---|---|
| #3584 | fix/schedule-continuous | #1630 | review required | wsswitch eventstart/eventend while the schedule runs; Docker run 2026-11-15 only |
| #3585 | fix/slider-touch | #771 | approved | pointer events + `touch-action: pan-y`; Playwright only, not on a real phone; vivarium preview offered, no answer |
| #3587 | docs/docker-camera-devices | #2824 | review required | `--device` loop + restart after adding a camera; cgroup rule and `/dev` bind dropped on MichaIng's review (2026-12-04, ac51637b) |
| #3588 | fix/overnight-schedule | refers #1712 | review required | 22:00-06:00 days; merges with #3584 without conflict (779 passed) |

All four: milestone v0.45.0, assignee set, CodeFactor re-run by re-push on 2026-12-02 (missed webhook during GitHub's 2026-12-01 incident).

## Prepared, not submitted

| branch | fixes | note |
|---|---|---|
| enh/invert-mask | #926 | "Invert Mask" button; new English string |
| enh/login-enable-reboot | #1290 | `GET /login` returns `enable_reboot`; also update `motioneye/openapi.json` (GET /login/ schema) |
| enh/remote-ui-link | #1358 | "Remote motionEye UI" link for remote cameras |
| enh/rtsps | #2914 | rtsps:// cameras; also update `openapi.json` (scheme list); align the TLS check with the "Verify certificate" switch of #3590; #2913 is its duplicate |
| enh/webhook-put | #852 | PUT/PUTf/PUTj web hooks |
| fix/disk-by-id-names | — (promised in #3565) | **held by the user ("まだ出さない")** |

## Ideas, not started

- #883 still images outside the working schedule: set `snapshot_interval` at runtime via Motion `config/set` from wsswitch (Motion 4.7.1 snaps while paused, checked in `mlp_snapshot`); after #3584 (same file).
- Run the email/Telegram senders from the server instead of `on_event_start` (#2543 rest, MichaIng on #3544).
- Restrict "Run a Command" to one executable with literal arguments (MichaIng on #3544).
- API error answers found on #3524/#3525 reviews (2026-11-06): 500s on unknown camera, missing fields, missing media, timelapse args; check against current dev before work (details in `archive/README-2026-11.md`, Follow-up ideas).
- Pi 5 + libcamerify: 320x240 gives a green band (cause not looked into).
