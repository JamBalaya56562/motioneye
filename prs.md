# PRs and branches (2026-12-06)

85 of our PRs merged so far; the full history is in GitHub (`gh pr list --author JamBalaya56562 --state all`) and `archive/pr-drafts.md`.

## Open PRs

| PR | branch | fixes | state | note |
|---|---|---|---|---|
| #3591 | enh/webhook-put | #852 | review required | PUT/PUTf/PUTj + POSTt/PUTt (query percent-decoded as text/plain body; added 2026-12-10 on MichaIng's suggestion); config.py method check extended; 790 passed |
| #3592 | enh/login-enable-reboot | #1290 | review required | reworked 2026-12-10 on MichaIng's comment: new admin-only GET /settings/ (all motioneye.conf options, listed explicitly, motion_control_authentication masked); GET /login/ unchanged; 794 passed; branch name kept (the PR head) |
| #3593 | enh/rtsps | #2914 | review required | rtsps:// test over TLS, port 322, Verify certificate switch as #3590; 791 passed; real server + fake RTSPS camera |
| #3594 | fix/rtsp-camera-name | — | review required | RTSP camera name "Cam RTSP/TCP Camera" again (space went in front since a283e958, 2015); 787 passed; conflicts with #3593 in handle_success: rebase whichever is left, keep the prefix form for RTSPS too |

All four: milestone v0.45.0, assignee set.

## Prepared, not submitted

| branch | fixes | note |
|---|---|---|
| enh/invert-mask | #926 | "Invert Mask" button; new English string |
| enh/remote-ui-link | #1358 | "Remote motionEye UI" link for remote cameras |
| fix/disk-by-id-names | — (promised in #3565) | **held by the user ("まだ出さない")** |

## Ideas, not started

- #883 still images outside the working schedule: set `snapshot_interval` at runtime via Motion `config/set` from wsswitch (Motion 4.7.1 snaps while paused, checked in `mlp_snapshot`); after #3584 (same file).
- Run the email/Telegram senders from the server instead of `on_event_start` (#2543 rest, MichaIng on #3544).
- Restrict "Run a Command" to one executable with literal arguments (MichaIng on #3544).
- API error answers found on #3524/#3525 reviews (2026-11-06): 500s on unknown camera, missing fields, missing media, timelapse args; check against current dev before work (details in `archive/README-2026-11.md`, Follow-up ideas).
- Pi 5 + libcamerify: 320x240 gives a green band (cause not looked into).

