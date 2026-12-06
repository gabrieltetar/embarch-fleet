---
description: Run the build half of a Fable pass - take a proposal the owner has struck, fix its shared formats with a Fable contract agent, build with Opus agents in parallel, integrate on real data, review, and push the branches.
argument-hint: "<proposal file> [unit IDs to build, default every unit kept]"
disable-model-invocation: true
---

**You run this pass yourself, in this session.** The method is
`{{DOC_REPO}}/FABLE-PASS.md`: read §5–§10 now, before anything else.

Proposal and units: `$ARGUMENTS`. **Only a proposal the owner has answered
is built.** If its questions are still open, stop and put them in the chat.

## Sequence

1. **Record the answers** in the proposal and its notes README, on the
   proposal's branch (§5 step 1).
2. **Write `build/brief.md`** in the pass folder (§5 step 2): what "done"
   looks like for the owner, the units, the decided answers, the agents and
   their models, worktrees and branches, and the hard rules (§6).
3. **Make the worktrees** (§5 step 3). Use one branch name across repos, and
   give a second writer in a repo its own sub-branch worktree. Install any
   declared dev dependency the shared environment lacks before a builder
   starts.
4. **Spawn `embarch-fable-contract`.** Builders whose work needs no shared
   format may start beside it on algorithms only.
5. **When `contract.done` exists**, spawn `embarch-pass-builder` agents in
   parallel, one writer per worktree. Arm the monitor and the until-loop (§7).
6. **Merge the sub-branches** as builders finish, and run every suite.
   Leak-check each builder's commits.
7. **Spawn `embarch-pass-integrator`** once the backend it needs is merged.
   It may start on the data while a UI builder finishes.
8. **Spawn `embarch-pass-reviewer`** on the merged branches, with the diff
   ranges and nothing of the builders' conclusions.
9. **Finish** (§5 step 9): run the leak checks, fold the doc notes into the
   living docs, fold the built pieces out of the proposal, run
   `scripts/check-docs.py` green, then push every branch, saying so with a
   timestamp. Give the owner the scratch URL, the owner guide's path and what
   is weak. Landing waits for the owner's ask.

**On a 429** (§8): read the stopped agent's files, wait in the background
until the reset time the notification names, then resume it with SendMessage.
Opus agents keep working meanwhile.
