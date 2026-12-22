# Running an Astra (Codex) job

Claude orchestrates: it writes the brief, starts the job, checks the result, gets the review and ships. Which work goes to
Astra, the model and the 90% rules are in [AGENTS.md](../../AGENTS.md). A review is a job too: report only, no edits, new session.

## 1. Before you start

- `bash roxy3d/tools/codex-usage.sh`. At 90% or more, don't start: tell the owner,
  who may use a reset. Without one, Claude does the job.
- If it prints `CODEX_RESET`, tell the owner when the limit reset, how early, and the new stated date, then run
  `codex-usage.sh --told`. The limit has often reset 2-5 days early, so treat the stated date as the latest one.
- Give the job its own branch and worktree. Note them, the ports and the Codex session id in
  `WORKING-ON.md`, so another agent can resume the job.
- Two jobs at once must not edit the same files, and only one of them may use the GPU for timing.

## 2. The brief (`roxy3d/ASTRA-NN-<topic>.md`)

Keep it to about one page. Don't repeat AGENTS.md. Link the workflow instead.

```markdown
# Astra job NN: <what>, queue <n> (owner, <date>)
Read AGENTS.md, docs/workflows/<design|performance|review-and-qa>.md and <the files or notes that matter>.
Worktree ../standby-<x>, branch <y>, ports <from 18780-18789>.

Goal: <one or two sentences>
Owner's words: "<exact quote>" (screenshot: <path>)
Change: <what, and where it lives if you know>
Must stay the same: <what is approved, which files another job is using>
Write only in: <folders and files>
Done when: <3-6 yes/no checks>
Deliver: <the exact pictures or files>, notes in roxy3d/NOTES-NN-<topic>.md
Limits: <no timing / one GPU test / no RunPod>, no commits, stop at a clean point at 90% weekly usage, end with a STATUS line.
```

Say what the result must be and leave the how to Astra, unless the owner decided it. Ask for numbered progress pictures
on a long job.

## 3. Start it

Always through the runner, as a background task, so the agent that started it is woken when it ends:

```bash
bash roxy3d/tools/astra-job.sh <worktree> <log file> <new|session id> "Read roxy3d/ASTRA-NN-<topic>.md and do it."
```

- It sets the model, effort, service tier and sandbox, so the owner's Codex config doesn't matter. `ASTRA_ADD_DIRS="--add-dir
  <dir>"` adds a writable folder. Don't start Codex with a bare `&`, and don't start a separate log or usage watcher.
- **Service tier:** Fast until 31 Dec 2026, while it is billed at the Standard rate (owner, 16 Dec 2026). From 1 Jan 2027
  the runner uses the default tier, because Fast then counts double.
- It wakes you with `ASTRA_DONE` (exit code, session id, STATUS) or `WARN90`. On `WARN90` tell the owner. The job is still
  running and stops itself at a clean point, because the brief says so. Run the `wait` command it prints as a new
  background task to be woken when it ends.
- `bash roxy3d/tools/codex-watch.sh <full path to the log>` shows a running job in readable form.
- The Codex CLI must be 0.172 or newer. Update it with `codex update` from PowerShell, not Git Bash.

## 4. Follow up

- **One session per job.** Send fixes with the job's session id, so Astra keeps its context. A new job gets a new
  session. So does a QA pass.
- Check the result yourself first (does it open, console clean, nothing else changed), then get the review
  ([review-and-qa.md](review-and-qa.md)). Send all points in one message, not one at a time.
- If two rounds of fixes don't get closer, the brief is the problem. Rewrite it, with a new session if needed.
- Send the owner the newest picture when a step finishes.
- Astra writes `NOTES-NN` with what changed, what was checked, what is open and the research links. Claude writes the
  PROGRESS entry with the session id when it ships.

## Overnight goals

The owner sometimes leaves a goal with a usage limit. Work alone, log as you go, stay on branches, send nothing until
morning, and stop at the limit. A small, measurable goal with a "Done when" list works better than "keep improving".
