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
| fix/config-add-fields | — | f585e408, stocked 2026-12-18: `POST /config/add/` without a field add_camera() reads (proto, path, scheme/host/port, netcam username/password) gave 500; now `{"error": "missing host"}` like the remote id error; openapi 200 text; 886 passed, 5 of 6 new tests fail on dev |
| fix/missing-media-404 | — | 3dbc8c87, stocked 2026-12-18: movie playback/download of a missing file 500 (validate_absolute_path skipped StaticFileHandler's check), picture download empty 200; both 404 no such movie/picture; openapi 404 text; 883 passed, movie test fails on dev (picture part not re-run on dev; verified 2026-11-06 with a real server) |
| fix/test-missing-settings | — | b597d39c, stocked 2026-12-18: `/config/{id}/test/` without a setting: upload_service/network_share 500, email/telegram bare key name; now `missing <fields>` before the test (smtp_tls left out: #3607 makes it optional); openapi 200 text; 885 passed, 3 new tests fail on dev. Same function as #3606/#3607, merges clean |
| fix/delete-ungrouped | — | a87bb2d5, stocked 2026-12-18: a hub asks for `delete_all/ungrouped`; files were deleted but the answer was an error (folder `ungrouped` looked for); del_media_group now maps `ungrouped` like _list_media_files; 884 passed, 3 new tests fail on dev |
| fix/movie-head | — | 352ce198, stocked 2026-12-18: HEAD on `/movie/{id}/playback|download/` gave 500 for any file (StaticFileHandler.head() takes one path, routes pass camera_id and filename); head() now calls get() without the body, same login check; 884 passed, 4 new tests fail on dev. Merges clean with the four stocked branches |
| fix/action-answer | — | de02de1a, stocked 2026-12-18: a custom action answered an empty body, and check_command()'s later `finish_json({'status': ...})` only raised 'finish() called twice'; now `{}` at once, exit status only logged (user picked answering at once over waiting for the command); openapi 200 text; 882 passed, 2 new tests fail on dev |
| fix/timelapse-error | — | 90e929e4, stocked 2026-12-18: a timelapse that made no movie answered `check=true` like one never started; the reason (no pictures, listing timeout, ffmpeg start/exit, unreadable movie) is now kept until the next start and given as `error`, only to its camera; UI already shows `data.error`; openapi text; 884 passed, 4 behaviour tests fail on dev (checked without the new `_timelapse_error` patch, which alone fails every setUp on dev) |
| fix/mjpeg-not-available | — | 2677d18e, stocked 2026-12-18: the 16 media answers of a simple MJPEG camera said 400 'unknown operation'; now 'not available on this type of camera' (`NOT_FOR_THIS_CAMERA` in handlers/base.py), real unknown ops unchanged; 881 passed, new test fails on dev |
| fix/zipped-missing-group | — | 58a4ed63, stocked 2026-12-18: zipping a group that does not exist gave the key of an empty zip; now `{"error": "no such group"}` (shown by the UI), `ungrouped` from a hub still zips the top folder; new `mediafiles.group_exists()`; test_prepared_files and test_picture_prepare now create their group folder; 883 passed, new test fails on dev |
| feat/movie-zip | #3323, #279 | 62dbc978, stocked 2026-12-18: Zipped button in the movie browser; `/movie/<id>/zipped/<group>/` routed to PictureHandler with `media_type='movie'` (in memory like pictures, user's choice over streaming from disk); hub asks the remote's movie zip; openapi path; 885 passed, 3 new tests fail on dev's server.py; checked in the browser against a Docker motionEye (movie zip held only the 2 mp4, picture browser unchanged). Merges clean with all stocked branches (926 passed). Needs screenshots for the PR |
| feat/snapshots-schedule | #883 | 453e10e1, stocked 2026-12-18: with a working schedule and motion detection on, the interval goes to `@snapshot_interval` (motion's 0) and wsswitch asks `action/snapshot` at each multiple during the schedule (user's choice; MichaIng's #3093 direction). `config/set` was not possible: Motion 4.7.1 ignores params above `webcontrol_parms` (`webu.c:707`), `snapshot_interval` is LIMITED (`conf.c:897`), motionEye sets 0 (#3474). 891 passed; real Motion 4.7.0 in Docker: snapshots every 10 s during 01:00-01:04, none after 01:05:01 (end lags up to the 10 s check). Old configs keep motion's interval until saved again. Merges clean with all stocked branches (937 passed) |
| feat/event-snapshots | #3093 | 313c7b1c, stocked 2026-12-18: new capture mode `motion-triggered-interval` (Motion Triggered (Interval), milliseconds, 100-86400000, stored as `@event_snapshot_interval`); the relayed start event starts a timer that asks `action/snapshot`, the stop event, motion stop and pausing detection stop it; one request at a time, a failing one ends it. MichaIng's preferred way on the issue. 3.9 CI clean (896); the 2 behaviour tests fail with dev's relay_event.py. Real Motion 4.7.0 in Docker, 500 ms: 2 pictures a second during both events (05:54:52-05:55:07, 05:55:33-05:55:48), none between. Conflicts only with feat/snapshots-schedule in config.py (adjacent `@snapshot_interval` lines; keep both keys, 907 passed): rebase whichever goes second. A 0.44 hub cannot choose the mode (unknown option) |
| fix/disk-by-id-names | — (promised in #3565) | **held by the user ("まだ出さない")**; rebased 2026-12-17 onto 388a7c34 (907dd914; dev change was translations + version only, not tested locally) |

## Ideas, not started

- MichaIng on #3592 approval (2026-12-17): not a fan of the hand-kept OPTIONS list in handlers/settings.py, accepts it for security ("fine for now"). Not requested; user decides.
- Run the email/Telegram senders from the server instead of `on_event_start` (#2543 rest, MichaIng on #3544).
- Restrict "Run a Command" to one executable with literal arguments (MichaIng on #3544).
- API error answers found on #3524/#3525 reviews (2026-11-06; details in `archive/README-2026-11.md`, Follow-up ideas). Submitted 2026-12-17: timelapse args (#3605), unknown camera rem/test (#3606), Test Email smtp_tls (#3607). Stocked 2026-12-18 (not submitted): config/add fields, missing media 404, test missing settings, delete_all/ungrouped. Stocked later the same day: HEAD on movies, custom action answer, timelapse failure reason, mjpeg message. Then zipped of a missing group. All API error ideas from the #3524/#3525 reviews are now stocked.
- Legacy-hash login: #3608.
- Directions MichaIng gave on feature issues (2026-12-17), none started: #2400 camera-lost notifications aligned with motion start/end (command, webhook, Telegram, email); #3093 snapshot timer via Motion action API during an event (stocked as feat/event-snapshots 2026-12-18); #2775 source strings from Esperanto to English; #2976 dummy camera as a local FFmpeg RTSP stream; #3323 zipped download button (stocked as feat/movie-zip 2026-12-18; streaming from disk was our own idea, not MichaIng's). #2826 `?token=` is not wanted (no credentials in URLs).
- Pi 5 + libcamerify: 320x240 gives a green band (cause not looked into).

