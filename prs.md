# PRs and branches (2026-12-17)

92 of our PRs merged so far; the full history is in GitHub (`gh pr list --author JamBalaya56562 --state all`) and `archive/pr-drafts.md`.

## Open PRs

#3591, #3592, #3593, #3596 and #3598 merged 2026-12-17 (MichaIng); their branches are deleted.

| PR | branch | fixes | state | note |
|---|---|---|---|---|
| #3604 | refactor/webhook-method | - (follow-up to #3591) | open, CI green | MichaIng's #3591 remark: method read as verb (POST/PUT) + body letter via re.fullmatch, no POST renaming; new test_every_method (9 methods) passes on old and new webhook.py; 881 passed; enhancement, Python, v0.45.0 |
| #3605 | fix/timelapse-args | - | open | timelapse interval/framerate must be whole numbers >= 1, else 400 (was 500; interval 0 took 200 and failed later dividing by it); openapi minimum 1 + 400; 882 passed, new test fails on dev; bug, HTML/HTTP, Python |
| #3606 | fix/unknown-camera-404 | - | open | POST /config/{id}/rem/ and /test/ for an unknown camera: 404 like get/set (was 500, checked with a real empty conf dir on dev and branch); openapi 404; 883 passed; bug, HTML/HTTP, Python |
| #3607 | fix/test-email-tls | - | open | Test Email reads smtp_tls like sendmail.main() ('implicit' or .lower()=='true'); text "false"/"off" asked for STARTTLS before; 881 passed; bug, Python |
| #3608 | fix/legacy-hash-login | - | open | security, public PR by the user's choice: legacy value checked only as SHA1 when it is 40 lowercase hex, else plain compare_digest (0.44 normal password was plain text, must keep migrating); hash itself gave 200 on dev (new test fails there); backup() comment corrected, api_key=False kept; 882 passed; bug, security, Python |

## Prepared, not submitted

| branch | fixes | note |
|---|---|---|
| fix/disk-by-id-names | — (promised in #3565) | **held by the user ("まだ出さない")**; rebased 2026-12-17 onto 388a7c34 (907dd914; dev change was translations + version only, not tested locally) |

## Ideas, not started

- MichaIng on #3592 approval (2026-12-17): not a fan of the hand-kept OPTIONS list in handlers/settings.py, accepts it for security ("fine for now"). Not requested; user decides.
- #883 still images outside the working schedule: set `snapshot_interval` at runtime via Motion `config/set` from wsswitch (Motion 4.7.1 snaps while paused, checked in `mlp_snapshot`); after #3584 (same file).
- Run the email/Telegram senders from the server instead of `on_event_start` (#2543 rest, MichaIng on #3544).
- Restrict "Run a Command" to one executable with literal arguments (MichaIng on #3544).
- API error answers found on #3524/#3525 reviews (2026-11-06; details in `archive/README-2026-11.md`, Follow-up ideas). Submitted 2026-12-17: timelapse args (#3605), unknown camera rem/test (#3606), Test Email smtp_tls (#3607). Still open: `config/add` without required fields (500), missing media file (500 / empty 200), `test` with missing upload/network-share settings (500), custom action answer, `delete_all/ungrouped` error, timelapse failure not reported, mjpeg "unknown operation". Legacy-hash login: #3608.
- Directions MichaIng gave on feature issues (2026-12-17), none started: #2400 camera-lost notifications aligned with motion start/end (command, webhook, Telegram, email); #3093 snapshot timer via Motion action API during an event; #2775 source strings from Esperanto to English; #2976 dummy camera as a local FFmpeg RTSP stream; #3323 zipped download button. #2826 `?token=` is not wanted (no credentials in URLs).
- Pi 5 + libcamerify: 320x240 gives a green band (cause not looked into).

