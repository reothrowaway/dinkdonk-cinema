# Shipping a finished change

Finished and checked means it goes to **all four copies in the same turn** (owner, 13 Nov 2026). Skip a copy only when
the change can't reach it, and say so. Experimental ideas wait on their branch until the owner says to promote them.

## Before

1. Look at it on a test port with real chat: both rooms, the changed thing, wide and close. No console errors. The rest
   of the picture is unchanged.
2. When two branches are combined, check the combination again. On 21 Dec 2026 two good jobs made a slow first zoom
   together that neither had alone.
3. Back up the live files you are about to replace in `backups/<topic>-<date>/`.

## The four copies

| Copy | How | Check |
|---|---|---|
| Local live files | merge or swap in, `node --check` first | page loads (on a test port if 18770 is off) |
| GitHub | commit your own files, push main | `git status` clean for your files |
| Hosted | `bash web/deploy/deploy.sh` | every server file matches the local build by SHA-256 |
| Zip | `node package/build.js --base-package ../dist/pkg-trim/DinkDonk-Cinema` | from a fresh extraction on a free test port: both rooms open, the auditorium **reaches its seats**, no errors |

## After

- One PROGRESS entry: what changed, why, what was checked, what is open, commit, zip hash, Codex session id.
- Mark the queue item **DONE** or **SCRAPPED** with the date. Update the docs the change touches, and `WORKING-ON.md`.
- Stop your test processes. When a job's branch is merged, list its worktree for clean-up. With the owner's
  OK it is archived as one tar on `Y:\Angelthump-archive\` (its README says how to bring one back) and stays locked in
  git, so `git worktree list` still shows it. Move, don't delete.
