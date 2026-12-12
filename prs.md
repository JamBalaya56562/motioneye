# PRs and branches (2026-12-12)

86 of our PRs merged so far; the full history is in GitHub (`gh pr list --author JamBalaya56562 --state all`) and `archive/pr-drafts.md`.

## Open PRs

| PR | branch | fixes | state | note |
|---|---|---|---|---|
| #3591 | enh/webhook-put | #852 | review required | PUT/PUTf/PUTj + POSTt/PUTt (query percent-decoded as text/plain body; added 2026-12-10 on MichaIng's suggestion); config.py method check extended; 790 passed; review by free-cup-holder-exe 2026-12-11 (space saved as + reached text body as +) fixed in 811b865 (unquote_plus) |
| #3592 | enh/login-enable-reboot | #1290 | review required | reworked 2026-12-10 on MichaIng's comment: new admin-only GET /settings/ (all motioneye.conf options, listed explicitly, motion_control_authentication masked); GET /login/ unchanged; branch name kept (the PR head); review by free-cup-holder-exe 2026-12-11 fixed in 506e1d1 (libcamera_v4l2 listed, switches as booleans); 796 passed |
| #3593 | enh/rtsps | #2914 | review required | rtsps:// test over TLS, port 322, Verify certificate switch as #3590; 791 passed; real server + fake RTSPS camera; rebased 2026-12-12 onto #3594 (name "Cam RTSPS Camera", prefix form); Pi 5 + CM3 over real RTSPS 2026-12-12 (PR body table); review by free-cup-holder-exe 2026-12-11 (dialog checked; asked for the TLS reason in the dialog) fixed in 24589f8 |
| #3596 | enh/invert-mask | #926 | review required | Invert Mask button on its own row below Clear Mask with own help (Marijn0 review 2026-12-12; was side by side), privacy Clear Mask now uses the motion mask msgids (translated); new English string; Playwright in Docker (motion 4.7.0): shown only while editing, every cell flipped, twice = same, Apply writes inverted mask_1.pgm; screenshot as GitHub attachment; 787 passed |
| #3597 | enh/remote-ui-link | #1358 | review required | "Remote motionEye UI" link in Useful URLs for proto motioneye cameras (device_url minus /config/N, no secret); two Docker motionEyes + Playwright: shown only for the remote camera, click opens the other motionEye login in a new tab; remote cameras now need remote_secret (= the other one's @client_secret), not a password; 787 passed; review by free-cup-holder-exe 2026-12-11 (works; port 80/443 dropped whatever the scheme, older) answered with #3598 |
| #3598 | fix/remote-default-port | - | review required | pretty_camera_url leaves out only the scheme's default port (http://nas:443 kept); found in #3597 review; Edit credentials prefill would save no port; 2 tests fail with dev's remote.py; 789 passed; labels bug, Python |

All six: milestone v0.45.0, assignee set.

## Prepared, not submitted

| branch | fixes | note |
|---|---|---|
| fix/disk-by-id-names | — (promised in #3565) | **held by the user ("まだ出さない")** |

## Ideas, not started

- #883 still images outside the working schedule: set `snapshot_interval` at runtime via Motion `config/set` from wsswitch (Motion 4.7.1 snaps while paused, checked in `mlp_snapshot`); after #3584 (same file).
- Run the email/Telegram senders from the server instead of `on_event_start` (#2543 rest, MichaIng on #3544).
- Restrict "Run a Command" to one executable with literal arguments (MichaIng on #3544).
- API error answers found on #3524/#3525 reviews (2026-11-06): 500s on unknown camera, missing fields, missing media, timelapse args; check against current dev before work (details in `archive/README-2026-11.md`, Follow-up ideas).
- Pi 5 + libcamerify: 320x240 gives a green band (cause not looked into).

