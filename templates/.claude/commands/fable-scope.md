---
description: Run the scope half of a Fable pass - interview the owner, send Fable agents to review, scope and design, and merge their work into a proposal the owner strikes.
argument-hint: "<subject, e.g. the atlas rework> [--no-design]"
disable-model-invocation: true
---

**You run this pass yourself, in this session.** The method is
`{{DOC_REPO}}/FABLE-PASS.md`: read §1–§4, §6, §7 and §10 now, before anything
else. Unlike `/suite-review`, nothing here is delegated whole, because the
interview needs the owner and the merge needs this session's pen.

Subject: `$ARGUMENTS`. `--no-design` means no designer agent unless the
interview finds a design question anyway.

## Sequence

1. **Preflight** (§4 step 1). If `{{STATE_DIR}}/pump` exists and
   `{{STATE_DIR}}/tick` is under about 25 minutes old, stop and say why in one
   line. Otherwise record each repo's `main` SHA and any dirty repo.
2. **Make the pass folder**:
   `{{FLEET_ROOT}}/.passes/<yyyy-mm-dd>-<slug>/`, mode 700.
3. **Read, then interview** (§4 steps 2–3). Ask only what the docs leave
   open. Each question is self-contained, up to four per AskUserQuestion call,
   with your recommendation first.
4. **Write `brief.md`** in the pass folder (§4 step 4).
5. **Spawn in the background:** `embarch-fable-scoper` always, and
   `embarch-fable-designer` when there is a design question. Hand each the
   brief's path and its output file's path. Arm the monitor and the until-loop
   (§7).
5a. **Critic, then red team**, for a design (§4 steps 5a–5b): spawn
   `embarch-fable-critic`, answer any rework through the designer in its own
   context, then spawn `embarch-fable-redteam` on the champion and have the
   designer answer its blockers in an amendment. Owner questions from every
   agent go to `questions.md`, never straight to the chat.
6. **On a 429:** read the stopped agent's files first. If its output is
   complete, carry on. If not, wait in the background until the reset time the
   notification names, then resume it with SendMessage (§8).
7. **Merge** on a branch in a worktree (§4 step 6). Check the client denylist
   on every body before it leaves the pass folder. `scripts/check-docs.py`
   must be green, and the proposal must sit under 90 % of its cap. Push the
   branch, and say so with a timestamp.
8. **Put the questions in the chat** (§4 step 7) and stop. That is the gate.
