# motionEye triage (orphan branch `triage` on JamBalaya56562/motioneye)

Working notes for motioneye-project/motioneye. Never submitted upstream.
Kept compact on purpose: one place per kind of fact, one line per issue.

## Read before any larger task

Do this before closing, relabelling, reclassifying or commenting on more than one issue, and before any PR work:

1. Read this README (rules and current state below).
2. For every issue number involved, read its row in `issues.tsv`:
   `jj file show -r triage issues.tsv | grep -P '^1808\t'`
   It holds what was decided, the close reason and status, and our last comment.
   If the row's decision is about to be changed, say what was decided then and why it should change, per issue.
3. For PR or branch work, read `prs.md`.
4. Skim the last entries of `log.md`.
5. Older detail (batch proposals, review Q&A) is in `archive/`; grep it by issue number only when the row is not enough.

Never reclassify issues in bulk from keyword or subagent judgement (2026-12-03: 104 deliberate not-planned closes were set to Done that way and had to be reverted).

## Editing this branch

`jj new triage` → edit → `jj describe -m "triage: ..."` → `jj bookmark set triage -r '@'` → `jj git push --remote origin -b triage` → `jj new dev@upstream`.
Update `issues.tsv` (one row per issue, see its header) and add one line to `log.md` for every action upstream. Keep rows short; put long reasoning in the issue comment itself, not here.
Refresh the GitHub columns with `python tools/build-issues-index.py issues.tsv` (keeps `record_note`, the hand-written column; adds issues we got involved in since).

## Rules

Evidence: every claim carries 検証済み / ドキュメント根拠 / 推測 / 未検証.

Issues
- Close only with the user's OK on each comment; a comment written for that issue (no templates); about five closes or PR actions a day, not strict.
- Close stale issues only (no recent human activity); bugs only after a repro shows they are gone.
- Close reason / status:
  - Done (completed): fixed or implemented (link the PR under Development via `addCloseIssueReferences`, milestone of the release), or answered and the reporter confirmed it works.
  - Not planned: answered without confirmation, no reply, outside motionEye (Motion, motionEyeOS, add-on, OS, hardware), won't do, obsolete version.
  - Duplicate: `status=Duplicate` + `duplicate_issue_id` (REST id of the original; other repositories work, PRs do not) + `duplicate` label.
  - Set the reason/status only when closing. **Never change the reason or status of an already closed issue, not even to correct one** (MichaIng, 2026-12-03): every change emails all subscribers and repo followers; ~240 changes on 2026-12-03 made him remove our access overnight.
- Labels on close: type label if missing (`bug`, `feature`, `enhancement`, `documentation`, `question`), keep maintainers' labels, drop wrong ones, never leave zero labels; no area labels on issues unless asked.
- Recent threads: answer what the reporter is stuck on and wait; close at once only when implemented.
- A wrong comment of ours is edited in place, no correction comment.

PRs
- Up to three open PRs; easy-to-review ones may go regardless; bugs first.
- After submitting: assignee JamBalaya56562, milestone v0.45.0 (`-F milestone=3`), type + area labels; never overwrite maintainers'.
- Translations: only new English gettext strings in source; never pot/po/mo/json.
- Review replies: agreeing + fix may be posted; disagreeing needs the user's OK first. Ask approve / comment / request changes before a review.
- After a merge ("いつもの"): delete merged branches (local + fork), rebase all onto dev@upstream, test all (Docker, Python 3.9), push incl. fork dev.
- Stale-for-years PRs may be taken over (credit + Supersedes); month-old ones not.


## Current state (2026-12-18)

- Upstream access: push + triage (removed overnight on 2026-12-03 after the notification flood, restored by MichaIng after the user's email).
- 42 issues were set to Done by mistake on 2026-12-03 and stay so, as MichaIng asked (rows marked MISTAKE in `issues.tsv`).
- MichaIng went through old feature/support issues on 2026-12-17 (closes and questions); rows updated, directions under Ideas in `prs.md`.
- Open PRs, held branches, follow-ups: `prs.md`.
- `tools/build-issues-index.py` drops our duplicate closes that `involves:` does not find; keep those rows from the previous file when refreshing.

## Files

| file | what |
|---|---|
| `issues.tsv` | one row per issue we acted on: state, reason, status, closer, duplicate of, labels, our last comment, decision note |
| `prs.md` | open PRs, prepared and held branches, follow-up ideas |
| `log.md` | one line per day of actions upstream |
| `tools/build-issues-index.py` | regenerates the GitHub columns of `issues.tsv` |
| `notes/` | topic notes still in use (FreeBSD review Q&A, tool surveys, label scheme, milestone) |
| `archive/` | the old long-form records (batch proposals, one-pass tables, PR drafts), unchanged |
