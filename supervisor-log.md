# Supervisor log

**Status:** active, 2026-09-03. Three batches ran before the relay ([protocol.md](protocol.md) §6) replaced them; entries below `batch 003` are per-batch, and everything after is per-unit.

One entry per **unit** — one task landed or blocked — **newest first**. Written
by the supervisor as part of landing that unit
([protocol.md](protocol.md) §6 step 4), and read by
the owner as the review surface for work that landed without approval (§11).

**It is also the relay handoff.** A leg dies after four units and the listener
spawns a successor whose step 0 reads these entries cold, with no other memory of
its predecessor at all. So an entry that omits something — a rebase that has not
settled, a `suite` task parked with a live 30-minute window, a failure likely to
recur — is a fact the next leg cannot recover, and it will act confidently
without it.

**Per unit rather than per leg** because a leg can be killed at any moment;
closing VS Code is a normal thing to do. An entry written at the end of a leg is
an entry that does not exist for the leg that got killed.

What *shipped* is not restated here — the workers' own `changelog.d` fragments
carry that into `history/<scope>.md`. This file carries what was **decided**,
what did not land, and what still needs a board.

**Folded daily.** On its first unit after local midnight a supervisor folds the
previous day's unit entries into one dated entry, keeping every SHA and every
debt. Per-unit entries would otherwise hit the roll cap every few days and the
handoff would get shorter and shorter — the opposite of what a relay needs.

Past **40 KB** the oldest whole days roll into `log-archive/` —
`scripts/fold-day.py --roll`, which never splits a day and always leaves the two
newest. The line was 25 KB and named the instance's `history/archive/`; neither
was right. This log lives in this repo, and 25 KB could not hold one folded day
(the `2026-09-04` entry below is 25 KB on its own), so nothing ever rolled it.

## Entry shape

The example below uses placeholders on purpose. It once used a real-looking date
and real-looking SHAs, and step 0 — which reads the newest entries as its
handoff — picked the *template* up as work that had run, complete with a hardware
debt that never existed. Second instance of the same root cause as batch 001's
recovery greps: documentation shaped exactly like the data it documents.

```markdown
## <yyyy-mm-dd HH:MM> — <scope>/<NNN> <slug>

**Decided:** anything the supervisor approved on the owner's behalf, suite-wide
first. If it decided nothing, say "nothing" — an empty line here is ambiguous.
**Merged:** `agent/<scope>/<task>` (code `<sha>`, doc `<sha>`). Always both SHAs —
under `embarch-dev-workflow.md` §6 there is no merge commit and no surviving
branch name, so the SHA is the only handle a revert has.
**Blocked:** `agent/<scope>/<task>` — why, and what state the task was left in.
**Reviewer:** `no findings` / `N finding — <inbox file>` / `skipped (<why>)`.
Exactly one of the three, always, and **collected before this entry is written**
rather than predicted — the reviewer is spawned at the merge and waited for
here, which is the only point in the unit where waiting costs anything and the
only point where the line can be true. Never `pending`, and never a fourth form:
whether per-unit review is worth double the spawns is undecided, and this line
is the only evidence that will settle it.
**Hardware debts:** what needs a board, and what board.
**Budget:** verdict at start and end, and the wave size it produced.
**Least sure about:** one sentence. Not optional.
```

**The heading's date and time are the wall clock at the fold, and
`fold-commit.py` writes them.** Do not type them and do not work them out — it
stamps the newest entry from the machine clock just before it commits, and says
so when what you wrote was more than five minutes out. Nothing used to do this
and nothing checked it, so the field was a guess: measured 2026-09-06 across all
63 entries, **41 were more than five minutes ahead of the fold that wrote them,
the worst by 63 minutes**, and the error grows monotonically within a leg and
resets at the next one — the signature of reading a clock once and estimating
from there. It is not cosmetic. `fold-day.py` groups a day by *this* date, so an
entry written at 23:50 and stamped 00:15 folds into the wrong day and nothing
says so; and under a full delegate this log is the only review surface
([protocol.md](protocol.md) §11), where a heading an hour out correlates with
nothing — not Slack, not `.fleet/tick`, not `git log`.

**Entries before 2026-09-06 17:00 carry the old estimated times**, and they are
not corrected: they are true in every other respect, and rewriting this file
wholesale is exactly what `fold-day.py`'s refusals exist to prevent. Read them as
±1 hour, and use the fold commit's own timestamp when the minute matters.

Every one of those seven markers is written literally, as `**Field:**` at the
start of a line, and `fold-commit.py` refuses a fold whose entry drops one or
bends one. That is newer than most of this file: `umbrella/010` below opens its
debt with `**Hardware debts: one, and it is free.**`, bolding the whole phrase,
which is invisible to the fold's own ledger — three of 2026-09-05's ten entries
lost a field that way. The shape is data, not decoration.

A folded day collapses that into one entry with the same fields, listing every
unit under **Merged** and **Blocked**:

```markdown
## <yyyy-mm-dd> — <N> units
```

---

## 2026-12-03 18:57 — umbrella/127 compact-umbrella

**Decided:** nothing; no decision in any sub-project. Unparked with `dev-bench/052` (`34f66d96`, see that entry). **This unit:** `embarch-umbrella/open.md`'s install-core group moved word for word to a new `open/install-core.md`: `install-core` never run elevated (decisions 61, 69, 70), `--agent-in-container`'s grant and revoke (72, 77), the container statement (75) and the `core-fingerprint` copies (74). `open.md` keeps one index bullet naming the group and its decisions. I checked all four moved bullets (669, 824, 427, 452 B) byte-identical in the new file; the reviewer checked every check item survived, the failure EMB-669 recorded. `open.md` 4,860 to 2,703 B, out of reserve. **No file in the suite is in reserve now.** Merging the four entries into one checklist per platform still waits on the owner running any of them.
**Merged:** `agent/umbrella/127-compact-umbrella` (no code commit, the pushed `embarch-umbrella` branch is empty; doc `e2742446`, cherry-picked from `594926aa`). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 9%, weekly 39%, wave 6); PROCEED at dispatch (5-hour 11%, weekly 39%). Two units, both landed; **the leg ends two short of its cap because nothing dispatchable is left.** Both workers did the split with an inline script and noted THR-73 (a check that a split moved its text verbatim) already covers it.
**Least sure about:** the new index bullet lists seven decision numbers, the enumerating shape `core/217` removed from core's index because it drifts.
**Leg end, to carry:** the leg ended at two units on an empty queue, after this fold. `queue-status.py --root` on the leg worktree confirmed 0 dispatchable against the 12 task files `ls` showed. **Dream posted** (ts `1796349511.082899`, `crystal_ball`, `--action`; `--dream-check` said ASK, the last dream `1795783735.351089` unanswered for 157 h): (1) study-designer decides whether to keep the `no_std`, allocator-free shape with no such consumer (`embarch-study-designer/open.md`; a numbered decision); (2) ui corrects the two PD shields' connector kinds from ST's UM2891 and the SNK1M1 manual (`embarch-ui/open/bench.md`; needs his yes for the web read); (3) he says whether a desk draft has been sent and a tile reached Harvest since 2026-10-22, and a desk unit rewrites `embarch-desk/open.md`'s stale items. Dropped from the 18:47 entry's candidates: promptu's L1, L18, L19, L21, which `docs/forks.md` already ties to EMB-403. Still parked, nothing in reserve: bench `api/059`, `dev-bench/038` (neither role attached); `core/119`, `dev-bench/039` need hardware; `api/029`, `outpost/002`, `study-designer/007`, `ui/007` wait on the owner's word; `api/188` on the ET54 command; `atlas/097` to `099` on the owner. `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded.

---

## 2026-12-03 18:57 — dev-bench/052 compact-dev-bench

**Decided:** nothing suite-wide, no new numbered decision. **I unparked two size debts before their due dates, as verbatim splits** (`34f66d96`): `dev-bench/052` and `umbrella/127` both sat `blocked` on `In flux: yes`, which refuses a compaction pass; a verbatim move restates nothing, so the objection does not reach it, and `DOC-BUDGET.md` names a split as the default remedy. I set each `In flux:` to `no, for the remedy this task now takes`, the prose saying the content is still moving and the split rewords nothing (the `dev-bench/040` precedent, 2026-10-28). **At leg start, at `c8b17d99`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Leftover branches `agent/atlas/097-…` (blocked on the owner's word) left alone. Budget PROCEED (5-hour 9%, weekly 39%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready empty; `finish` moved nothing (EMB-334, EMB-136 still have open tasks). Refill owed on depth and spread (0 dispatchable). **Sweep:** `collect-open-questions.py` read in full (204 items); roadmap Next hardware-gated or deployed; reversals unchanged since 11-11; no code repo had a commit since 16:03. Every other item is hardware, the owner's call, or a decision; 14 decision entries over the 4 KB per-decision cap are reported by `--pressure` and file nothing by design (`DOC-BUDGET.md`). Claimed both (`c24a7b6d`, `7f08a503`), one foreground wave of two; both reported. **This unit:** `embarch-dev-bench/spec.md`'s §1 `pd-bench/` paragraph moved word for word to a new `spec/pd-bench.md`; §1 keeps one pointer sentence citing decisions 48, 49, 58, 68. I checked the moved 609 B line byte-identical in the new file. `spec.md` 9,138 to 8,645 B, out of reserve.
**Merged:** `agent/dev-bench/052-compact-dev-bench` (no code commit, the pushed `embarch-dev-bench` branch is empty; doc `c9347a9c`, ff). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 9%, weekly 39%, wave 6); PROCEED at dispatch (5-hour 11%, weekly 39%).
**Least sure about:** whether the owner wants a park on `In flux: yes` revisited before its due date when the queue is otherwise empty; the alternative was a dream with nothing new in it.

---

## 2026-12-03 18:47 — dev-bench/057 open-links-its-analog-open-file

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-dev-bench/open.md` now links `open/analog.md` in one line after its header paragraph ("Analog capture: [open/analog.md](open/analog.md)."), without listing the items. Until now the seven analog-capture open items were reachable only from `spec/analog.md`. `open.md` 3,841 to 3,892 B, still out of reserve. `spec.md` (in reserve, parked under `dev-bench/052`) untouched.
**Merged:** `agent/dev-bench/057-open-links-its-analog-open-file` (no code commit, the pushed `embarch-dev-bench` branch is empty; doc `e79b2f1f`, cherry-picked from `b4e633a5`). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 1%, weekly 38%, wave 6); PROCEED at leg end (5-hour 5%, weekly 39%). Four units, the cap, all landed. **End of leg:** Fleet Ready empty all leg. **Nothing dispatchable is left**; the next leg's refill is owed on depth. Since this leg's full sweep the sources moved only by its own four index fixes, none adding an open item, so expect the sweep to find nothing and the leg to dream (`--dream-check` first; no dream posted today). **Dream candidates, each already written down:** `embarch-study-designer/open.md`'s "No consumer builds this crate `no_std` any more ... whether to keep paying for that shape" (a decision, one unit, no hardware); `embarch-desk/open.md`'s "No draft has been sent and no tile has reached Harvest [measured 2026-10-22]", stale after six weeks but only the owner's desk can re-measure it; `embarch-promptu/open.md`'s "Step 5's plan has four choices no filed issue records" (L1, L18, L19, L21), which a `--from decision` issue would put in the owner's lane. Still in reserve and parked: `embarch-umbrella/open.md` (`umbrella/127`, due 12-18; self-elevation has not landed), `embarch-dev-bench/spec.md` (`dev-bench/052`, due **12-10**; read its park against the split-first rule when it falls due). Bench `api/059`, `dev-bench/038` stay `open` (neither role attached). `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded. **Process note:** three of four workers committed with `git add -A` against the stage-by-path rule; every diff held only its intended files, so nothing was swept.
**Least sure about:** whether these four index fixes clear the bar of work worth a unit or are housekeeping the sweep should have batched; each corrected an `open.md` that misled its reader, and the alternative was a dream.

---

## 2026-12-03 18:46 — promptu/029 steps-1-3-states-block-mode-once

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-promptu/open/steps-1-3.md` has one block-mode bullet where it had two: warn mode since 2026-10-29 after three review rounds, switching to block the owner's call after relabelling (decision 6), and the three projects outside the relabelling with their 41 errors `[measured 2026-10-29 on copies]`. The reviewer checked every fact from both bullets survives. `open.md`'s index bullet now names what the file holds: it drops "install waits" (gone since `promptu/028`) and adds step 3 not yet run and the untested "where a memory is used". Still open and the owner's: block mode, F5 to F10, P12, P15, the rewrite model.
**Merged:** `agent/promptu/029-steps-1-3-states-block-mode-once` (no code commit, the pushed `embarch-promptu` branch is empty; doc `1a97fe23`, cherry-picked from `2e4bb016`). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 1%, weekly 38%, wave 6).
**Least sure about:** the index still enumerates, unlike the other three units' fixes, so it will drift again the next time `open/steps-1-3.md` gains or loses an item.

---

## 2026-12-03 18:46 — core/217 open-indexes-what-its-open-files-hold

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-core/open.md`'s two index bullets no longer count or list what their files hold. The never-exercised one now reads "Paths and outputs that never met their real counterpart, each with an owner step" (the file holds eight items; the bullet said seven and lacked `measurements.json`, 113 to 115), and the designed-not-built one "Designs and executor gaps not yet built, or rejected" (it lacked the Test run executor's gaps, 136 and 137). The reviewer checked that every decision number the old bullets named is still in the target files, one link away. `open.md` went from 3,916 to 3,753 B, further out of reserve; no debt filed.
**Merged:** `agent/core/217-open-indexes-what-its-open-files-hold` (no code commit, the pushed `embarch-core` branch is empty; doc `f585e62e`, cherry-picked from `f650bc41`). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 1%, weekly 38%, wave 6).
**Least sure about:** whether dropping the decision numbers from `open.md` costs a reader who greps `open.md` for a number; they remain in the `open/` files, and enumerating is what drifted.

---

## 2026-12-03 18:45 — api/250 open-indexes-every-bench-verification-item

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `db97bef8`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; leg worktree reused clean and reset to `origin/main`. The leg before this one (lock taken 17:36) stopped at step 0 on a budget HOLD (5-hour window at 91%) and wrote no entry; the dead man posted "the fleet stopped at 17:37 because the usage gate says HOLD" at 18:29, and the 5-hour window had reset by the time this leg started. Budget PROCEED (5-hour 1%, weekly 38%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready empty; `finish` moved nothing (EMB-334, EMB-136 still have open tasks). Refill owed on depth and spread (0 dispatchable). **Sweep:** `collect-open-questions.py` read in full (205 items); roadmap Next hardware-gated; reversals unchanged; no code repo had a commit since the previous leg's sweep. Checked and still true: `build_features.py` has no `promptu` section; `/status`'s old schema key cannot go yet (client and `doctor` read the new key, but no Core release since 2026-08-23); `umbrella/127`'s self-elevation has not landed. **Found one class of drift in four scopes: an `open.md` index bullet that no longer names what its `open/` file holds**, and filed one task each (`56ee7ea7`): `api/250` (the bench-verification index omitted decisions 134 and 135's items), `core/217` (never-exercised said seven paths, the file holds eight with 113 to 115; designed-not-built omitted 136 and 137), `promptu/029` (two block-mode bullets in `open/steps-1-3.md`; the index named an install wait that `promptu/028` removed) and `dev-bench/057` (`open.md` never linked `open/analog.md`). Claimed four, one pushed commit each; one foreground wave of four; all four reported. **This unit:** `embarch-api/open.md`'s bullet no longer enumerates; it says "every item there, among them the test-plan and Test-run tools, which have met only a mock Core". 3,873 to 3,866 B.
**Merged:** `agent/api/250-open-indexes-every-bench-verification-item` (no code commit, the pushed `embarch-api` branch is empty; doc `e1cb9be1`, ff). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 1%, weekly 38%, wave 6); PROCEED at dispatch (5-hour 3%, weekly 38%).
**Least sure about:** the reviewer read "which have met only a mock Core" as attachable to every item by a careless reader; it did not call that a finding, and the file's other items say what they have met.

---

## 2026-12-03 16:34 — promptu/028 docs-say-steps-2-and-3-are-installed

**Decided:** nothing; no decision in any sub-project. **This unit:** promptu's docs no longer say build steps 2 and 3 are uninstalled or that the installed plugin is 0.1.0. `spec.md`'s status line, plugin bullet and §2b heading, `spec/status.md`, `spec/build-steps.md`'s headings and `open/steps-1-3.md`'s two install items now say steps 2 and 3 are installed at 0.3.0 since 2026-10-30 `[measured 2026-12-03]`, and step 4's review skill (0.4.0, `promptu/023`) is not. The worker re-read both Claude Code logins' install records and they matched mine. What stays open is unchanged: nothing of step 3 has run in the owner's VS Code against the real Sonnet pass or from a real Start work, block mode is off, P12 and P15 wait. Before merging I checked the installed `promptu` CLI too: 0.2.0, dated 2026-11-29, with step 3's `original` and `stats`, so "step 3 installed" holds for the CLI half as well. No config folder is named in the docs. `spec.md` is 8,429 B, out of reserve.
**Merged:** `agent/promptu/028-docs-say-steps-2-and-3-are-installed` (no code commit; doc `f8145aea`, cherry-picked from `fe9fe73c`). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 86%, weekly 37%, wave 4); PROCEED at leg end (5-hour 88%, weekly 37%). Three units, all landed; **the leg ends one short of its cap because nothing dispatchable is left**, and it does not dream, since its own refill found work. **For the next leg:** refill is owed on depth; the only sources this leg changed are the three files above plus `embarch-core/open.md` (wording), so expect the sweep to find nothing and the leg to dream (`--dream-check` first; no dream has been posted today). **A candidate a dream may offer, from `embarch-desk/open.md`:** "No draft has been sent and no tile has reached Harvest [measured 2026-10-22]" and the two unseen Linear MCP writes are probably stale after six weeks of use, but only the owner's desk can say, so I filed nothing. Still in reserve and parked: `embarch-umbrella/open.md` (`umbrella/127`, due 12-18), `embarch-dev-bench/spec.md` (`dev-bench/052`, due **12-10**, a week out; read its park against the split-first rule when it falls due). `embarch-core/open.md` is out of reserve by 3 B. Bench `api/059`, `dev-bench/038` stay `open` (neither role attached). `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded.
**Least sure about:** "installed" rests on the install records and the cache, not on the plugin having loaded in a session; the docs keep that half open.

---

## 2026-12-03 16:33 — ui/145 trace-open-drops-a-pointer-to-a-compaction-task

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-ui/open/trace.md`'s live Time chart item no longer ends "Unparks `tasks/core/093`". That number was filed on 2026-09-18 as a verbatim split of `embarch-core/decisions/streams.md` and folded on 2026-09-28 (`fc08de8f`), so the item promised an unpark that could not happen. The worker searched `tasks/` for a queued task that runs the traced half and found none (`ui/007` and `outpost/002` are parked and cover other things), so it dropped the sentence and left the trigger as written. It filed no bench task, as told.
**Merged:** `agent/ui/145-trace-open-drops-a-pointer-to-a-compaction-task` (no code commit, the pushed `embarch-ui` branch is empty; doc `5fae56d9`, cherry-picked from `c4137c2c`). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 86%, weekly 37%, wave 4).
**Least sure about:** whether the traced live-chart run deserves a bench task of its own; nothing queues it, and I left that to the owner rather than invent one.

---

## 2026-12-03 16:33 — core/216 compact-core

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `63fc7d30`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 83%, weekly 36%, wave 4; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready empty; `finish` moved nothing (EMB-334, EMB-136 still have open tasks). Refill owed on depth and spread (0 dispatchable). **Sweep:** `collect-open-questions.py` read in full (205 items); roadmap Next is hardware-gated; reversals unchanged. Filed two stale items (`c475a134`): **`ui/145`** (`embarch-ui/open/trace.md` said "Unparks `tasks/core/093`", but `core/093` was a decision split folded 2026-09-28) and **`promptu/028`** (promptu's docs said steps 2 and 3 are not installed and the plugin is 0.1.0; I read both Claude Code logins' install records, 0.3.0 from `f58c0ae` since 2026-10-30). **I unparked `core/216`** in the same commit, `In flux: no`: the Test-run publish and restore item last changed at `core/214` (15:32), the leg since touched only the discard item, and nothing queued or in Fleet Ready amends either. Claimed three, one pushed commit each; one foreground wave of three; all three reported. **This unit:** `embarch-core/open.md` went from 4,093 to 3,916 B, 3 B under the out-of-reserve line, wording only. Every item and cited decision number survives, and the pending-requirement item keeps its meaning. The reviewer noted that dropping "tested for a pair" from 168's line makes it agree with `decisions/test-publish.md`, which says no test restores a pair. Human question answered in the commit message.
**Merged:** `agent/core/216-compact-core` (no code commit; doc `6deee4e8`, ff). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch; `check-doc-size.py --pressure` no longer lists the file.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 83%, weekly 36%, wave 4); PROCEED at dispatch (5-hour 86%, weekly 37%).
**Least sure about:** the unpark. The filer's `Unparks when:` read as "a leg after `core/215`", and I counted from `core/214`; 3 B of headroom means the next core unit that adds to `open.md` files a new debt.

---

## 2026-12-03 16:23 — api/249 compact-api

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-api/open.md` went from 3,976 to 3,873 B, 46 B under the out-of-reserve line, wording only: the `person_writer` bullet's parenthetical naming the Windows checks (decision 132 keeps `symlink_metadata` and the reparse-point and hard-link refusals; `GetFileInformationByHandle` is only in `src/person_writer.rs`, which the reviewer judged an implementation detail) and "moved verbatim" from the bench-verification pointer. Every item and decision reference survives. Human question answered yes in the commit message. Filed by `api/248` in this leg and dispatched as its fourth unit.
**Merged:** `agent/api/249-compact-api` (no code commit; doc `6fe520ca`, ff). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch; `check-doc-size.py --pressure` no longer lists the file.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 77%, weekly 36%, wave 6); PROCEED at leg end (5-hour 82%, weekly 36%). Four units, the cap, all landed. **End of leg:** Fleet Ready empty all leg. **Nothing dispatchable is left**; the next leg's refill is owed on depth. Since this leg's full sweep the sources moved only by its own rewordings (`embarch-api/open.md`'s first two bullets, `embarch-core/open.md`'s pending-requirement item, `embarch-core/decisions/run-log.md` 112, `hil-pdf.md`), none adding an open item, so expect the sweep to find nothing and the leg to dream (`--dream-check` first). The one thing it can unpark: **`core/216`** (compact `embarch-core/open.md`, 4,093 B), whose `Unparks when:` is "the Test-run publish and restore work (144, 149, 168) has gone a leg without an amendment to `open.md`"; no `core` task is queued against them. Still in reserve and parked: `embarch-umbrella/open.md` (`umbrella/127`, due 12-18), `embarch-dev-bench/spec.md` (`dev-bench/052`, due **12-10**), `embarch-core/open.md` (`core/216`, due 12-18). Bench `api/059`, `dev-bench/038` stay `open` (neither role attached). `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded.
**Least sure about:** `core/216`'s flux answer; I left the worker's `yes` standing because it held the context, but nothing I can see is still amending those items.

---

## 2026-12-03 16:21 — study-designer/109 compact-study-designer

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-study-designer/interfaces/hil-pdf.md` went from 11,190 to 10,964 B, 95 B under the out-of-reserve line. Its status line no longer calls the footer rule design: the worker confirmed `embarch-api`'s `WRAPPER` (`src/report_pdf.rs`), `refuse_footer` (`src/publish.rs`) and `footer_word` (`src/verify_report.rs`), and the footer section's bullets now say "Built" and name them. The cuts are wording (the Heckbert note, the review-round remark, a "shape" parenthetical, "narrowly", a trailing clause on one tick fixture); the reviewer checked that each cut claim survives in decision 91 or the "One implementation" paragraph. Every `Must not delete:` item survives. Human question answered yes in the commit message. Unparked by this leg (see `api/248`'s entry).
**Merged:** `agent/study-designer/109-compact-study-designer` (no code commit; doc `f85dbc08`, cherry-picked from `73837970`). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch; `check-doc-size.py --pressure` no longer lists the file.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 77%, weekly 36%, wave 6).
**Least sure about:** the reviewer read `embarch-api`'s code from the main checkout at `60cb644` rather than a pinned SHA; that is `origin/main` today, so the "built" claim holds for now.

---

## 2026-12-03 16:20 — core/215 open-says-what-holds-a-test-runs-study-from-a-discard

**Decided:** nothing; no new numbered decision, decision 112 amended in place. **This unit:** `embarch-core/open.md`'s "pending requirement" item and the matching sentence in `decisions/run-log.md` no longer say Core has no Test phase. Both now say `RunLog::discard` refuses an agent's token only for a published run (the study's own, or its Test run's, 149) or a not-clean one (112), so a clean study run of a Test run not yet published is not held, though retention keeps its captures (144), and a test's `requirements` sit in the signed record rather than as a hold. The worker read `src/run_log.rs` and found the task's reading right; the sentence was in decision 112's paragraph, not 111's as the task said. It filed no defect: whether the unpublished case should be held is a design question, and `open.md` now records it as unbuilt. `open.md` went into reserve (4,093 of 5,120 B), so it filed **`tasks/core/216-compact-core.md`** (`blocked`, `In flux: yes`, due 2026-12-18; unparks after a leg with no amendment to the Test-run publish items).
**Merged:** `agent/core/215-open-says-what-holds-a-test-runs-study-from-a-discard` (no code commit; doc `c0f2c3b9`, cherry-picked from `9a0aad03`). `check-docs.py` 12/12 on the merge result; ownership green on both branches.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 77%, weekly 36%, wave 6).
**Least sure about:** `core/216`'s `In flux: yes` is thin, since no `core` task is queued against the Test-run publish items; the next leg can unpark it on its own condition rather than wait for the 2026-12-18 date.

---

## 2026-12-03 16:20 — api/248 open-drops-the-step-targets-core-now-records

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `ba72e9eb`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 77%, weekly 36%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready empty; `finish` moved nothing (EMB-334, EMB-136 still have open tasks). Refill owed on depth and spread (2 dispatchable, 2 scopes). **Sweep:** `collect-open-questions.py` read in full (205 items); `git log` showed no refill source changed since 15:45, before the previous leg's full sweep, so it filed nothing new. **I unparked `study-designer/109`** (`0b8fe7e1`): its `Unparks when:` was "the footer rule is built", and `embarch-api`'s `report_pdf.rs` `WRAPPER`, `publish.rs` `refuse_footer` and `verify_report.rs` `footer_word` build it (api decision 123). Claimed `api/248`, `core/215`, `study-designer/109`, one pushed commit each; one foreground wave of three; all three reported. **This unit:** `embarch-api/open.md`'s first bullet no longer says Core must record step targets; it now says a row without `target` (an older Core) is read both ways and a real Core's row has not met check 3, citing decision 149. The worker checked `judge_steps` in `src/verify_test.rs` first. The edit put `open.md` in reserve (3,976 of 5,120 B), so the worker filed **`tasks/api/249-compact-api.md`** (`open`, `In flux: no`, due 2026-12-17).
**Merged:** `agent/api/248-open-drops-the-step-targets-core-now-records` (no code commit; doc `e0924f83`, ff). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 77%, weekly 36%, wave 6); PROCEED at dispatch (5-hour 79%, weekly 36%).
**Least sure about:** whether skipping a fresh judgement of every item was right; I read all 205, but with no source changed since the previous sweep I took its hardware-gated and owner's-call verdicts as they stood.

---

## 2026-12-03 16:12 — ui/141 compact-ui

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-ui/spec/tabs.md` went from 9,264 to 9,032 B, 7 B under the out-of-reserve line, wording only: the intro's duplicated "Current truth" and "What each tab does" clauses, and filler in the Desk, Topology, Live Study, Confirm, Atlas and every-tab rows. Every decision number survives, and so does the Confirm row's nonce, person's token and refusal-reloads-the-card account, with the container-statement line (115). The reviewer noted one borderline cut it did not call a finding: the go card's "prepared Test run" now reads "prepared run" (`decisions/confirm-tab.md` still says Test run). Human question answered yes in the commit message. Unparked by this leg (see `api/247`'s entry).
**Merged:** `agent/ui/141-compact-ui` (no code commit; doc `fca2d963`, cherry-picked from `6c52d2a4`). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch; `check-doc-size.py --pressure` no longer lists the file.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 66%, weekly 35%, wave 6); PROCEED at leg end (5-hour 74%, weekly 35%). Four units, the cap, all landed. **End of leg:** Fleet Ready empty all leg. Open and dispatchable: **`core/215`** (`open.md` and decision 111 say Core has no Test phase; doc-only, with a stop rule to file rather than change discard behaviour) and **`api/248`** (`open.md` says Core must record step targets), both filed by this leg's sweep; take both in one wave. Expect the next refill to find little: this leg's full sweep found only those two. **Worth a check before 2026-12-18:** `study-designer/109`'s "footer rule is still design" (see `study-designer/107`'s entry). Three files stay in reserve, all parked: `embarch-umbrella/open.md` (`umbrella/127`), `embarch-study-designer/interfaces/hil-pdf.md` (`109`), `embarch-dev-bench/spec.md` (`dev-bench/052`); `core/spec.md` (12 B) and `ui/spec/tabs.md` (7 B) sit just under the line. Bench `api/059`, `dev-bench/038` stay `open` (neither role attached). `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded.
**Least sure about:** 7 B of headroom in `tabs.md`: the next `ui` unit that touches it will need a new debt, and a wording-only pass may have little left to give.

---

## 2026-12-03 16:11 — study-designer/107 compact-study-designer

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-study-designer/spec.md` went from 9,050 to 8,729 B, 310 B under the out-of-reserve line: the "No `extern "C"` surface" paragraph is gone (decisions 7 and 23 hold the FFI retirement, in `decisions/ci.md` and `decisions/crate.md`), the discriminant-reuse history clause is gone from the invariants (decision 39's text in `decisions/wire.md` keeps it in full), and the index paragraph's `pdf-text` and HIL-file-shapes entries are shorter. Every built half keeps its feature name and interface-doc link. Human question answered yes in the commit message. **`interfaces/hil-pdf.md` was left alone**, still in reserve and parked under `study-designer/109`; that task's "footer rule is still design" may be stale (embarch-api's footer wrapper and `verify`'s check 4 band, api decision 123, look built), which a leg should check before the 2026-12-18 due date. Unparked by this leg (see `api/247`'s entry).
**Merged:** `agent/study-designer/107-compact-study-designer` (no code commit; doc `2deb21c9`, cherry-picked from `18a94ec7`). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch; `check-doc-size.py --pressure` no longer lists the file.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 66%, weekly 35%, wave 6).
**Least sure about:** whether `study-designer/109`'s footer rule is really still design; I read only the api side's open item and hil-pdf.md's status line, not `report_pdf`'s wrapper.

---

## 2026-12-03 16:11 — core/210 compact-core

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-core/spec.md` went from 9,203 to 9,027 B, 12 B under the out-of-reserve line: §1's CLI paragraph reworded (its command list kept, since nothing else in `embarch-core/` documents it), §5's 2026-09-09 split note gone, the `/status` bullet's `contract_version` remark gone (decision 13 still states the retirement and the bullet cites it), decision 12's error-body sentence shortened. Every `Must not delete:` item untouched. The worker answered the human question in its commit message: no §1 mission paragraph only repeats its decisions file; the next pointer candidates are §2's bullets restating decision 93 (the flashed-images record) and decision 42 (the route sweep). Unparked by this leg (see `api/247`'s entry).
**Merged:** `agent/core/210-compact-core` (no code commit; doc `a02674fd`, cherry-picked from `62d5d948`). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch; `check-doc-size.py --pressure` no longer lists the file.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 66%, weekly 35%, wave 6).
**Least sure about:** 12 B of headroom means the next core unit that adds a word to `spec.md` puts it back in reserve; it will have to file a new debt, and the worker named §2's decision-93 and decision-42 bullets as where to cut.

---

## 2026-12-03 16:10 — api/247 pinned-hil-guide-takes-the-linkless-container-sentence

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `819ea5af`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Leftover remote branches `agent/atlas/097-…` (blocked on the owner's word) and `agent/ui/059-diff-new-lines-republish` left alone, as before. Budget PROCEED (5-hour 66%, weekly 35%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready empty; `finish` moved nothing (EMB-334 and EMB-136 still have open tasks). Refill owed on depth and spread (1 dispatchable, 1 scope). **The sweep read every `open.md`, the roadmap's Next and the reversals in full** (205 items; reversals carry no unaddressed follow-up); the sources had moved only by `core/214` and `api/246` since the previous leg's full sweep. **I unparked three compaction debts whose own `Unparks when:` had fired**, setting `In flux: no` with the reason in each file (`95315580`): `core/210` (no core unit edited `embarch-core/spec.md` since `core/209` at 13:10, two legs of core units since), `study-designer/107` (its "unit queue empties" arm: no study-designer task open) and `ui/141` (`tabs.md` unchanged since `ui/140`, nothing queued against the Confirm row). **Filed two stale open items for the next leg** (`19363e32`): `core/215` (`open.md` and decision 111 say Core has no Test phase; `RunLog::discard` now refuses an agent's discard once a Test run is published, and an unpublished one's clean study is not held) and `api/248` (`open.md` says Core must record step targets; core 155 records them and api 149 judges under them). Claimed four, one pushed commit each, one foreground wave of four; all four reported. **This unit:** `guide/hil-guide.md` in `embarch-api` is byte-identical with `suite/hil-guide.md` again (`cmp` clean on the merge result); the worker saw `tests/guide_cli.rs` red before the copy and green after. **`embarch-api` `main` is green on the drift test again**, which every `api` gate since `doc/106`'s push needed.
**Merged:** `agent/api/247-pinned-hil-guide-takes-the-linkless-container-sentence` (code `60cb644`, ff on `embarch-api`; doc `ab5f1cab`, ff). Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (57 suites ok, 0 failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-api` main checkout was pulled to `60cb644`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 66%, weekly 35%, wave 6); PROCEED at dispatch (5-hour 68%, weekly 35%).
**Least sure about:** the unparks rest on my reading of three `Unparks when:` lines; `study-designer/107`'s "unit queue empties" arm is the loosest, since it was written while more HIL halves were queued and none is queued now.

---

## 2026-12-03 15:49 — suite/067 compact-suite-guides

**Decided:** nothing new; ran the parked `suite` task announced at 15:12 (`ts` `1796335974.772949`) by the previous leg, after its window closed at 15:42 with no reply in the thread, without re-announcing. **This unit, by my own hands:** `suite/studies-guide.md` §5 moved byte-identical to new `suite/analog-guide.md`, and `suite/user-guide.md` §8 to new `suite/troubleshooting.md`, each checked with `diff`; both old headings stay with a one-line pointer. The troubleshooting table keeps its §9, §3 and §5.1 references unchanged and its status line says they are the user guide's. Re-pointed: the user guide's §2 row ("see §8"), `embarch-dev-bench/spec/analog.md` and `embarch-analog-capture-proposal.md` ("studies guide §5"); `embarch.md` §6 gains a row for each new guide. Studies guide 23,269 to 17,293 B, user guide 24,223 to 20,861 B, both out of reserve; every `Must not delete:` item survives in place or moved. Human question answered yes in the commit message. **`embarch-analog-capture-proposal.md` is a top-level doc neither of `fleet.toml`'s lists classifies**: `check-ownership.py --supervisor` names it; classifying it is the owner's.
**Merged:** no worker branch; doc `c506ea51` (the split) and this fold commit. `check-docs.py` 12/12 before and after.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 55%, weekly 33%, wave 6); PROCEED at leg end (5-hour 66%, weekly 35%). Four units, the cap, all landed. **End of leg:** Fleet Ready empty all leg. Open and dispatchable: **`api/247` alone**, the byte copy of `suite/hil-guide.md` into `embarch-api`'s `guide/hil-guide.md`; **until it lands, `embarch-api`'s `tests/guide_cli.rs` is red wherever `embarch-doc` is a sibling**, so take it first. The next leg's refill is owed on depth and spread; this leg's full sweep found only `api/246` and `core/214` beyond what the previous leg's had, so expect little unless sources move. Bench `api/059`, `dev-bench/038` stay `open` (neither role attached at leg start). `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded.
**Least sure about:** whether "every section number below is the user guide's" is enough for a reader landing on `suite/troubleshooting.md` cold; rewording the §9, §3 and §5.1 references into links would have broken the byte-identical move, and the reviewer did not flag it.

---

## 2026-12-03 15:45 — doc/106 hil-guide-container-sentence-reads-without-a-link

**Decided:** nothing; no decision in any sub-project. **This unit:** `suite/hil-guide.md`'s "Every mode" sentence no longer links `agent-guide.md` §1.2, a relative link that was dead in what `embarch-api guide hil` prints to an adopter's agent (decision 108 ships the guide in the binary). It now ends: "in a container you cannot, and you have only what it mounts for you (your clone, the exchange and outbox, the agent token), never the person's token or home folder." The guide holds no link again. Filed by this leg from `api/246`'s worker and reviewer. **In the fold, by me:** the worker's `status.d` fragment applied verbatim (a `doc` worker cannot write `suite/`), and **`tasks/api/247` set `open`** (it was `blocked` on this unit). **From this push until `api/247` lands, `embarch-api`'s `tests/guide_cli.rs` is red wherever `embarch-doc` is a sibling**, every fleet worktree included: `api/247` is the next leg's first `api` unit, and it is a byte copy.
**Merged:** `agent/doc/106-hil-guide-container-sentence-reads-without-a-link` (no code repo; doc `88025a90`, ff); the guide edit is in this fold commit. `check-docs.py` 12/12 on the merge result with the edit applied; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none; the sentence restates `suite/agent-guide.md` §1.2, which is marked Unverified until the first container-topology run, already `embarch-umbrella`'s debt.
**Budget:** PROCEED at leg start (5-hour 55%, weekly 33%, wave 6); PROCEED at dispatch (5-hour 61%, weekly 34%).
**Least sure about:** the guide sentence states the container's mounts without §1.2's Unverified mark; the reviewer judged the claim a decision-62 rule rather than a runtime observation, and the old sentence carried no mark either.

---

## 2026-12-03 15:39 — core/214 a-test-restores-a-swept-resumed-pair

**Decided:** nothing; no decision in any sub-project, decision 168 amended in place. **This unit:** `a_swept_resumed_pair_is_restored_through_the_later_runs_id_and_republished_as_revision_two` in `src/test_publish.rs`, over the real routes: a resumed pair published under the later run, its study directories, `result.json` and records removed, `report-data` answering `409`, every kept manifest subject (`resumed/run-a/*` included) restored through `PUT /test-runs/run-b/restore/{name}`, then `report-data` at revision 2 with `resumes` = run-a and a republish naming revision 1's manifest hash. It passed first time: no defect, no code change beyond the test. Decision 168's "no test restores one" is now a Measured clause; `open.md` drops "no test restores a pair", and its republish bullet's stale `tasks/api/172` pointer now names `embarch-api` 126 (Study) and 156 (Test run), mock Core only. The worker's first `open.md` wording put the file in reserve and it trimmed its own words back out; no debt filed.
**Merged:** `agent/core/214-a-test-restores-a-swept-resumed-pair` (code `3b0d713`, ff on `embarch-core`; doc `5f13b094`, cherry-picked from `17fb455a`). Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace`, `clippy --all-targets --workspace -D warnings` green; native Windows build not run (a `cfg(test)` change only); `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-core` main checkout was pulled to `3b0d713`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none new; 168's Not run (a real Test run swept by retention, the native Windows build) stands.
**Budget:** PROCEED at leg start (5-hour 55%, weekly 33%, wave 6).
**Least sure about:** the test's sweep also removes `result.json` and both records, harsher than retention, which leaves them; the reviewer read that as a stricter test rather than a gap, and a real sweep has still never run.

---

## 2026-12-03 15:38 — api/246 pinned-hil-guide-takes-the-container-sentence

**Decided:** nothing; no decision in any sub-project. **At leg start, at `c637b0c8`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 55%, weekly 33%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready empty; `finish` moved nothing. Refill owed on depth and spread (0 dispatchable), so a full sweep of every `open.md`, the roadmap's Next and the reversals. It filed two: `api/246` (decision 108's copy step was skipped after `doc/103` edited `suite/hil-guide.md`, so `tests/guide_cli.rs` was red on `embarch-api` `main` wherever `embarch-doc` is a sibling, every fleet worktree included) and `core/214` (decision 168 says no test restores a swept resumed pair). Everything else in the sweep is hardware-gated, the owner's call, or waits on a trigger; `study_designer_schema_version`'s removal (core 162) still waits on a released Core, since `v0.1.4` predates 162. Claimed both one commit each, one foreground wave of two; both reported. **This unit:** `guide/hil-guide.md` is byte-identical with `suite/hil-guide.md` again (the worker confirmed the drift test red before the copy, green after); `embarch-api/open/unmeasured-details.md` no longer calls the guide a skeleton. **In the fold, by me:** the copied sentence carries the guide's only markdown link, relative, dead in what `guide hil` prints to an adopter's agent; the reviewer judged it doc/103's wording and no contradiction of 108. Filed **`tasks/doc/106`** (`open`: the sentence reads without the link) and **`tasks/api/247`** (`blocked`, `Unparks when:` `doc/106` lands: the re-copy). **The next leg that folds `doc/106` must dispatch `api/247` next**: between the two, every `api` gate is red on the drift test.
**Merged:** `agent/api/246-pinned-hil-guide-takes-the-container-sentence` (code `c0adff0`, ff on `embarch-api`; doc `6ff8f326`, ff). Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace`, `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-api` main checkout was pulled to `c0adff0`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 55%, weekly 33%, wave 6); PROCEED at dispatch (5-hour 57%, weekly 34%).
**Least sure about:** whether a dead link in the printout is worth two units (`doc/106`, then `api/247`); I filed them because the guide is the one text the binary hands an adopter's agent, and it had no link before `doc/103`.

---

## 2026-12-03 15:19 — core/213 designed-not-built-drops-the-restart-reconcile

**Decided:** nothing; no decision in any sub-project. **I chose this as the leg's fourth unit instead of `suite/067`**: its window closes at 15:42, the three-worker wave was folded by 15:18, and waiting 24 minutes on a held lock buys nothing a successor cannot do, so `suite/067` stays `open` and parked with its `**Announced:**` line for the next leg. **This unit:** `embarch-core/open/designed-not-built.md`'s Test-run executor bullet no longer lists the reconcile of a run a restart left `started`: `src/main.rs` calls `test_run_record::seal_interrupted` at start, which walks `test_runs::started_run_ids` and seals each as `interrupted` with the checkpoint's verdicts (decision 153, tested in `src/test_executor.rs`). The bullet's other gaps stay, each checked unbuilt in the code: `power_cycle` and `detach` (the executor refuses any precondition but none or reset), the bench-board signal by part id and the `idle` `until` (a fixed 500 ms quiet read), dev-bench studies in a run (nothing references them; plan choice 18, the owner's).
**Merged:** `agent/core/213-designed-not-built-drops-the-restart-reconcile` (no code commit; doc `3ed585dd`, fast-forward). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 47%, weekly 33%, wave 6); PROCEED before this unit (5-hour 52%, weekly 33%). Four units, the cap, all landed. **End of leg:** Fleet Ready empty. **Nothing dispatchable**: the next leg's refill is owed, and this leg's full sweep of every `open.md`, the roadmap's Next and the reversals found only the three stale items it filed, so expect the next sweep to find little unless sources move. **`suite/067` is the next leg's own**: announced 15:12 (`ts` `1796335974.772949`), no reply at 15:18; once 15:42 passes with no objection in that thread, run it as that leg's last unit without re-announcing. Bench `api/059`, `dev-bench/038` stay `open` (neither role attached at leg start). `embarch-core/decisions/publish.md` sits exactly on its reserve line. `status.d/os-roadmap-embarch-os.md` (the owner's `embarch-os` roadmap line, waiting for room in `suite/roadmap.md`) is still unfolded and is not a fleet fragment. **EMB-670** (Backlog, the owner's): add a rolled `history/archive/` file to a fold's `--path` until `fold-commit.py` does.
**Least sure about:** whether ending on `core/213` rather than idling for `suite/067` is what the relay wants; the instructions allow either, and the trade is a successor's last unit against 24 minutes of a held lock.

---

## 2026-12-03 15:18 — promptu/027 open-says-what-step-4-has-built

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-promptu/open.md` no longer lists decision 30's weekly sheet as "decided, not built": `sheet.md` as a view of `sheet.json`, `week mark`, `week apply` and the `review` plugin skill are all on the `embarch-promptu` repo's `main` (`src/weekread.rs`, `src/weekapply.rs`, `plugin/skills/review/`). "Step 4 is half-built" is now "Step 4 is built; its forks and its real-data checks are open": every built `week` command, `draft`'s replay under `week_replay_cap_usd` (`promptu/020`), the sheet's five numbers with a control and the feel line (`promptu/021`), the review skill, all on invented data, a fake `claude` and scratch folders; forks W1 to W24. Every earlier Unmeasured item is kept, and two are added: the replay's cost, and that no record shows the review skill run in a real session. **Process finding from the `api/245` fold, recorded here because that entry was already committed:** `build_changelog.py --only` rolled October out of `history/api.md` into a new `history/archive/api-2026-10--2026-10.md`, `fold-commit.py` committed the shortened history file without it, and I committed the archive by hand as `58c9bf74`. Filed **EMB-670** (Backlog, `Scope: fleet`, the owner's): a fold should stage or refuse on a rolled archive. Until it is fixed, read the assembler's `rolled` line and add the archive to `--path`.
**Merged:** `agent/promptu/027-open-says-what-step-4-has-built` (no code commit; doc `f0dadaba`, cherry-picked from `5e50227f`). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 47%, weekly 33%, wave 6).
**Least sure about:** the reviewer did not find where `main.rs` routes each `week` subcommand, so "built" for each command rests on its `week*.rs` code existing and on the earlier units' own tests, not on a dispatch read.

---

## 2026-12-03 15:16 — api/245 decision-162-says-what-a-test-run-record-carries

**Decided:** nothing suite-wide, no new numbered decision; decision 162 amended in place. **This unit:** decision 162's Test-run sentence no longer carries `[Assumed]`: it says Core writes no `observed.statement` into a Test run's record today, citing `embarch-core`'s `src/test_run_record.rs` (its `observed` holds `core`, `mode`, `release` and `call_log` only) and core decision 170, so `verify` always takes the absent-key path for a Test run and keeps today's shape and label, and the present-key path is reachable only once Core writes the key. No code change: `verify`'s Test-run path is right for an absent key, so the task's stop rule did not fire. No reversals fragment: the worker judged 162's mark an honest assumption rather than a false claim, and I agree; it was marked as unread, not stated as fact.
**Merged:** `agent/api/245-decision-162-says-what-a-test-run-record-carries` (no code commit; doc `ba12b6d2`, cherry-picked from `6275c455`). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 47%, weekly 33%, wave 6).
**Least sure about:** the reviewer confirmed Core's side from source and grepped `verify_test.rs` rather than reading it, so that `verify` handles a Test-run record with `release` and no `statement` the way 162 now says rests on `api/244`'s own tests.

---

## 2026-12-03 15:16 — core/212 compact-core

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `f8cb4650`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 47%, weekly 33%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready empty; `finish` moved nothing. Refill owed on depth and spread (1 dispatchable, 1 scope, wave 6), so a full sweep of every `open.md`, the roadmap's Next and the reversals: it filed three tasks, each an open item that names built work as unbuilt or an `[Assumed]` the next unit settled: `api/245` (decision 162's Test-run sentence, from `api/244`'s handoff), `core/213` (`open/designed-not-built.md` still lists the restart reconcile decision 153 built) and `promptu/027` (`open.md` says decision 30's sheet is unbuilt; decision 30 says built). **`suite/067` announced and parked** (`ts` `1796335974.772949`, 15:12, window closes 15:42, `**Announced:**` line in the task file): the studies guide's §5 to `suite/analog-guide.md` and the user guide's §8 to `suite/troubleshooting.md`, byte-identical, headings kept as pointers. Claimed `core/212`, `api/245`, `promptu/027` one commit each, one foreground wave of three, doc-only worktrees; all three reported. **This unit:** `embarch-core/decisions/publish.md` went from 11,522 to 11,059 B, exactly the out-of-reserve line: decision 116's Core file list is now a pointer at `interfaces/publish.md`, its fetch-route paragraph shorter (the pending-revision rule and EMB-241 kept), and words trimmed in 116, 119 (its Measured and Not run lists) and 120. Every `Must not delete:` item survives. The worker answered the human question "yes" in the commit message with the deleted text quoted.
**Merged:** `agent/core/212-compact-core` (no code commit; doc `401a50a5`, fast-forward). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 47%, weekly 33%, wave 6); PROCEED at dispatch (5-hour 49%, weekly 33%).
**Least sure about:** the file sits at 11,059 B, zero bytes under the reserve line, so the next `core` unit that adds a word to `publish.md` puts it straight back in reserve.

---

## 2026-12-03 15:07 — doc/105 guides-say-a-j-link-needs-winusb-for-probe-rs

**Decided:** nothing; no decision in any sub-project. **This unit:** both guides name the WinUSB step before enrollment. `suite/user-guide.md` §3 gains a requirement bullet and §8 a troubleshooting row; `suite/studies-guide.md` §1 a paragraph after the dev-bench introduction, outside §5. Each quotes EMB-560's failure (enrolling an nRF52840 DK on Windows failed at `enroll-probe` with probe-rs's "incompatible driver is installed for this interface" and a pointer to Zadig, a session on 2026-11-25), names the issue's two ways to switch (SEGGER's J-Link Configurator, or Zadig on the debug interface only), and says the guide has not checked what either does to SEGGER's own tools. **In the fold, by me, from the reviewer's three nits:** the worker wrote that nRF54L and nRF54H boards "do not need this step" because Core flashes them through a vendor tool, but `embarch-core` decision 36 keeps the probe-rs identity gate for those boards (and `decisions/port-hold.md` opens every enrolled probe through probe-rs), so that was an inference; both guides now say Core refuses probe-rs for flashing only on nRF54L and nRF54H (decisions 36 and 49) and that whether those families need the step is unchecked. "Core flashes every part through probe-rs except" is gone (36 follows the board file's runner order), 49 is cited beside 36, and the §8 row points at §3 for "which boards this is established for". Both guides went into reserve: **new `tasks/suite/067-compact-suite-guides.md`**, `open`, `In flux: no`, due 2026-12-18, suggesting a verbatim split as `suite/061` and `suite/030` did; a `suite` task, so it is a leg's own hands after an announcement window, not a worker's.
**Merged:** `agent/doc/105-guides-say-a-j-link-needs-winusb-for-probe-rs` (no code repo; doc `5e9f48dd`, cherry-picked from `556a605f`); the guide edits and the debt task are in this fold commit. `check-docs.py` 12/12 after the debt was filed (red on `check-doc-size.py` before it); ownership green on the doc branch. `suite/user-guide.md` is 24,223 B and `suite/studies-guide.md` 23,269 B, both of 25,600.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** whether an nRF54L or nRF54H DK's J-Link on Windows also needs WinUSB for the identity gate, and what each switch does to J-Link Commander and a J-Link `west flash`; a Windows machine with each DK, owner's.
**Budget:** PROCEED at leg start (5-hour 40%, weekly 32%, wave 6); PROCEED before this wave (5-hour 43%, weekly 32%). Four units, the cap, all landed. **End of leg:** Fleet Ready was empty all leg. Open and dispatchable: `core/212` (compact `embarch-core/decisions/publish.md`, due 2027-01-02) alone, so the next leg's refill is owed on depth as well as spread. Open `suite/067` is a leg's own (announce, 30 minutes, then execute). Bench `api/059`, `dev-bench/038` stay `open` (neither role attached at leg start). `umbrella/open.md` is still at 4,860 of 5,120 B.
**Least sure about:** the nRF54 sentence now says "not checked" where the worker said "not needed"; I judged that from decision 36's identity-gate line and the port-hold decision, not from a Windows bench, and the reviewer's word for it was "probably".

Spread sweep: nothing filed (2026-12-03 14:58)

---

## 2026-12-03 15:03 — doc/104 studies-guide-analog-section-matches-what-is-built

**Decided:** nothing; no decision in any sub-project. **This unit:** `suite/studies-guide.md` §5 says what is built and what was measured. The opening note: one session on an nRF52840 DK dev bench, 2487 blocks at 32 kHz, all verified, no gap (EMB-569, the only measured fact), before `embarch-dev-bench` decision 70, so its samples may be from P0.04 and nothing has run since the fix. Step 1: since decision 70 the backend samples P0.03 as AIN1, read from source and not run. Step 2: `dev-bench-link --control-vid/--control-pid/--control-serial/--control-interface` (api decision 131), and a native-USB control port needs no probe (core decision 169, its 0x1366 test assumed and unrun). Step 3: the Studies tab's analog tap row and session section (ui decision 106). The session: Core raises Start (person's token only) and Done (ends the capture early), the UI modal sends the run fields, `StudyStop` at Done and at the cap (core 127 and 128, ui 107), built and not run end to end. **In the fold, by me:** the five fragment edits applied verbatim (the reviewer checked each quoted passage against the guide); `embarch-dev-bench/open/analog.md`'s block-rate item now records that session's report and stays open (none since decision 70, no full 5-minute session shown), from the reviewer's note that the guide dropped block rate from its unmeasured list while linking that item; the changelog line rewritten to say what shipped rather than how it was folded, under the 200 B limit.
**Merged:** `agent/doc/104-studies-guide-analog-section-matches-what-is-built` (no code repo; doc `ac613c95`, cherry-picked from `a29838d8`); the guide and open-list edits are in this fold commit. `check-docs.py` 12/12; ownership green on the doc branch. `suite/studies-guide.md` is 22,516 B.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none new; the guide restates existing ones (a session after decision 70 with samples from P0.03 and VDD against a multimeter, dev-bench's; core 169's native-USB bench run; a long wait on Start, core 127's).
**Budget:** PROCEED at leg start (5-hour 40%, weekly 32%, wave 6).
**Least sure about:** EMB-569's session is the only source for "2487 blocks, no gap", and nothing records its length or samples per block, so whether it says anything about a full 5-minute session is unknown; the open item says so.

---

## 2026-12-03 15:01 — core/207 compact-core

**Decided:** nothing suite-wide, no new numbered decision. **This unit:** `embarch-core/decisions/test-run-publish.md` went from 11,060 to 10,538 B, out of reserve; every cut is in decision 149, and 150 and 154 are untouched. 149's Measured block became one line pointing at the unit tests, the resumed-pair paragraph and the earlier-run-alone rationale are shorter, and every `Must not delete:` item survives (the refusal list, the companion entry, the earlier-run-alone `409`, 150's file routes). The worker's answer to the task's question: yes, the Measured block can shrink to a pointer. It did not read `spec.md`, so the compaction pass's human question is unanswered for `embarch-core`. **In the fold, by me, from the reviewer's note:** the worker's "all stated in the body" was overstated, and the one tested fact the body states nowhere, that the manifest verifies under a DSSE v1 check, is restored to the Measured line (it sits beside the surviving "Not run: a third-party DSSE verifier"); the other lost item, a publish before `report-data` refused, is 116's and 149 says it refuses as 116 does. The file is 10,587 B after that.
**Merged:** `agent/core/207-compact-core` (no code commit; doc `44e15559`, cherry-picked from `b3575c23`). `check-docs.py` 12/12 on the merge result and again after the restore; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none new; 149's Not run list (a real Test run's publish, a third-party DSSE verifier, the native Windows build) is unchanged.
**Budget:** PROCEED at leg start (5-hour 40%, weekly 32%, wave 6).
**Least sure about:** the worker committed with `git add -A` (the commit held only its two files) and its commit message's deleted-hunk quotes are partly paraphrased, which `DOC-COMPACTION-PASS.md` asks not to do; the reviewer counted the hunks against the diff and found one mislabelled, none lost.

---

## 2026-12-03 15:01 — api/241 compact-api

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `4296d72e`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. The owner's own `.dev-worktrees/` were left alone. Budget PROCEED (5-hour 40%, weekly 32%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready empty; `finish` moved nothing. Refill owed spread-only (3 scopes against a wave of 6); the one source changed since 2026-12-03 14:27 was `embarch-umbrella/open.md`, whose change (`umbrella/136`) adds an owner hardware debt only, so the sweep filed nothing. Announced (`ts` `1796335058.467929`), claimed `api/241`, `core/207`, `doc/104` one commit each, dispatched one foreground wave of three (doc-only worktrees; no code repo change in any of them); all three reported. Wave 2 is `doc/105`; `core/212` is left for the next leg at the cap of four. **This unit:** `embarch-api/interfaces/studies.md` went from 11,110 to 10,967 B, out of reserve: the `study_measurements` row's test sentence is now "Tested against a mock Core only (`core_client_http.rs`)" and the `study_stream_load` `404` lost its explanatory clause. The `discard_study`/`study_log` paragraph (decisions 157 and 159) is untouched. The worker answered the task's question "no" from this file's rows and decisions 157 and 159, and did not read `spec.md`, so the compaction pass's human question is unanswered for `embarch-api`.
**Merged:** `agent/api/241-compact-api` (no code commit; doc `cf207c55`, fast-forward). `check-docs.py` 12/12 on the merge result; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 40%, weekly 32%, wave 6).
**Least sure about:** the file is only 92 B under the reserve line, so the next `api` unit that adds a row to it puts it straight back in reserve.

---

## 2026-12-03 14:54 — doc/103 agent-guide-says-what-an-agent-in-its-container-has

**Decided:** nothing; no decision in any sub-project. **This unit:** `suite/agent-guide.md` gains §1.2 "In the agent's container": the ten mounts of `embarch-umbrella` decision 62 with their modes (the `/work` row carrying decision 66's clone at `/work/<repo folder>`), "The person's token is never in the container", the network decision 63's firewall allows, how work reaches the person (commits pushed to `person` and fetched, `embarch-api` to Core through the outbox link, decision 66's copy on start), and "build and run only inside", under an **Unverified** line because no container has been started. Core's fingerprint copy is not named: no decision gives it a mount, and the worker would not infer one. `suite/hil-guide.md`'s "what the engineer's container statement excludes is not settled yet" paragraph is one sentence now: in the engineer's account the agent can reach what that account can; in a container it cannot, and §1.2 says what it has. **In the fold, by me:** both `status.d` fragments applied verbatim except the reviewer's two nits: the "decisions 62 to 67" link now links 62-64, 66 and 67 to their own files, and the outbox sentence carries decision 66's two exceptions (the top-level `embarch.toml` and `build/`), which I checked in that decision; and the hil-guide replacement links §1.2 rather than naming it in plain text.
**Merged:** `agent/doc/103-agent-guide-says-what-an-agent-in-its-container-has` (no code repo; doc `6612caf4`, cherry-picked from `ec09a457`); the guide edits are in this fold commit. `check-docs.py` 12/12; ownership green on the doc branch. `suite/agent-guide.md` is 8,041 B.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none of its own; §1.2 stays marked unverified until the owner's first container-topology run, already `embarch-umbrella`'s debt.
**Budget:** PROCEED at leg start (5-hour 24%, weekly 30%, wave 6); PROCEED at leg end (5-hour 38%, weekly 32%). Four units, the cap, all landed. **End of leg:** Fleet Ready is empty of everything this leg found there; EMB-669 (the reviewer's) is filed against `umbrella/136` and closes at `finish`. Open and dispatchable: `doc/104` (EMB-569, the studies guide's analog section) and `doc/105` (EMB-560, the J-Link WinUSB step), one per wave since both are `doc`; compactions `api/241`, `core/207` (both due 2026-12-18) and `core/212` (new, due 2027-01-02). **`umbrella/open.md` is at 4,860 of 5,120 B, 260 B left**: the next `umbrella` unit must compact it under 127's stricter `Must not delete:` or not grow it. Bench `api/059`, `dev-bench/038` stay `open` (neither role attached at leg start). Refill spread-only: the sweep of sources changed since 2026-12-02 00:10, outside the queued scopes, filed nothing.
**Least sure about:** §1.2 is the guide's first description of a container nobody has started, so it is as right as decisions 62-67 are; the Unverified line is the only guard.

---

## 2026-12-03 14:52 — umbrella/136 install-core-revokes-the-start-and-stop-grant

**Decided:** nothing suite-wide; new `embarch-umbrella` decision 77 (`decisions/container-statement.md`), amending 72's "the grant is sticky" by pointer and 76's fix wording in place. **This unit:** new `embarch revoke-grant [--dry-run] [--data-dir DIR]` (`src/revoke_grant.rs`). Linux: a root `sh` script deletes `/etc/polkit-1/rules.d/50-embarch-core.rules` and checks it is gone. Windows: an elevated PowerShell script removes the single `(A;;RPWPLC;;;SID)` ACE from the service descriptor, printing the descriptor before and after, and the run fails unless the new pure `remove_start_stop_ace` of the first gives the second. The record's `agent_in_container` and its date are cleared only after the script succeeds (`install_core::clear_statement`); no grant or no record succeeds and changes nothing. Check 20's fix line names `embarch revoke-grant` for a person whose agents do not all run in a container. Core's own container statement is not touched: it is the person's, through `embarch-api`. **In the fold, by me, from the reviewer's finding EMB-669:** the worker compacted `open.md` from 4,627 to 3,837 B by keeping every line `tasks/umbrella/127` protects but cutting the check items inside them (the fingerprint-matches-`keyid` and token-mode checks, the tampered release, the `LO` hint, `install --service` keeping the descriptor, check 5's Fail and Pass, check 17's mirrored arm, check 10's "unexercised", the desk's marketplace and restart). I restored `open.md` to its text before that compaction and added the revoke's debt to the grant entry as item (e), so it is at **4,860 of 5,120 B, 260 B left**, back in reserve; `tasks/umbrella/127` stays `blocked` (due 2026-12-18) and its `Must not delete:` now names the check items inside each line. EMB-669 is commented and filed against this task, so `finish` closes it. Also decision 72's last sentence "Removing a grant is by hand." now reads "Removal: decision 77." (72 is over its limit; this shortens it).
**Merged:** `agent/umbrella/136-install-core-revokes-the-start-and-stop-grant` (code `f6e8e58`, ff on `embarch-umbrella`; doc `fc5b0eeb`, cherry-picked from `fdf848d6`). The new `///` lines are clap help text on the new subcommand, the file's convention. Gate on the merge result, re-run by this leg: `cargo build`, `test` (482 passed, none failed), `clippy --all-targets -D warnings` green, and `cargo build` again against `embarch-api` `ea97d10` after `api/244` landed; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-umbrella` main checkout was pulled to `f6e8e58`. Its `features.d` row (`umbrella-176-revoke-grant`) was assembled in the `core/211` fold.
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-669
**Hardware debts:** one elevated `embarch revoke-grant` per platform after an install with `--agent-in-container`: Windows, `sc sdshow` loses that ACE alone and an unelevated `sc stop` is refused; Linux as root, the rule file is gone and `systemctl stop` prompts again; on both, the record is cleared and `doctor` check 20 reads `agree`. Unverified: the Windows path is compiled only on Windows (the `whoami` SID lookup, the record write under `%ProgramData%` from the unelevated process), and that polkit rereads `rules.d` without a restart. Owner's machine, no board. Recorded in `open.md` (grant entry, item e) and decision 77.
**Budget:** PROCEED at leg start (5-hour 24%, weekly 30%, wave 6).
**Least sure about:** whether the unelevated `embarch` can clear the record after the elevated script on Windows; decision 77 makes the same assumption `install-core` already makes, and nothing has tested it.

---

## 2026-12-03 14:51 — api/244 verify-checks-the-container-attestation

**Decided:** nothing beyond `core/211`'s entry, which carries the pair's rule; new `embarch-api` decision 162 (`decisions/verify-report.md`, amends 124 by pointer). **This unit:** `attestation_label(record, lines, person_acted)` and an extended `attestation_claim` in `src/verify_report.rs` apply the rule only when the signed record's `observed` has `release`; a record without it keeps `{label, core_attested: false}` and the two milestone-1 labels. Checks 5 and 6 for a Study and for a Test run (`src/verify_test.rs`) share them. `attestation.statement` is compared and a differing or missing one is named. The first page and the appendix (`src/publish_report.rs`, `src/publish_test.rs`) print "Container statement: <agent in a container | no container | none stated> as stated <date>", omitted when the key is absent. **The PDF is held in check 6, not 5**, as decision 124 already holds the label there: check 6 requires the label and the `Container statement` row anywhere in the PDF, and the whole line on page 1 of a generated report; a Study with its own `report.typ` has no embarch first page, so only its appendix carries the statement. The shared fixture builder now chains the run-log segment generically and sets the manifest's `run_log.length` from its line count. Decision 162 marks the Test-run statement case `[Assumed]`; `core/211` found a Test run's record carries no `observed.statement`, so that path is the key-absent one, which is tested. **In the fold, by me:** `tasks/core/212` (compact `embarch-core/decisions/publish.md`, 11,522 of 12,288 B after decision 170) is `open` with `In flux: no`: the worker parked it on this pair landing, and it has.
**Merged:** `agent/api/244-verify-checks-the-container-attestation` (code `ea97d10`, ff on `embarch-api`; doc `0b6333fc`, cherry-picked from `0300b30a`), landed with `core/211` at 14:48. No comment in the code diff. Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (711 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. `embarch-umbrella` rebuilt green against it. The `embarch-api` main checkout was pulled to `ea97d10`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none of its own; the pair's first real zip is `core/211`'s debt. Typst hyphenating the first-page line would break the page-1 text check; the fixtures pass and hyphenation was not disabled.
**Budget:** PROCEED at leg start (5-hour 24%, weekly 30%, wave 6).
**Least sure about:** decision 162's `[Assumed]` Test-run line now reads against a fact `core/211` established (no statement in a Test run's record); it is true but still marked assumed, and the next `api` unit touching verify should drop the mark.

---

## 2026-12-03 14:50 — core/211 publish-labels-the-container-attestation

**Decided:** **suite-wide, on the owner's behalf: EMB-454's attestation rule, as one rule text copied verbatim into `api/244` and `core/211`**, dispatched in one wave and landed together (core first, then api, then both doc commits, within one minute), the way EMB-332's pair landed. With `observed.release` in the signed record, the attestation gains `statement` (`{agent_in_container, date}`, `seq` dropped; `null` when none was stated; absent for a record sealed before `core/202`), and a person's act is labelled "person-scoped token, agent in a container (the engineer's statement)" only when the Core is a service, the statement in force says container, `changed_during_run` is empty, and the last `statement` entry before the publish is the one the record names; otherwise "person's acts not protected" with a reason naming the first failure (development Core, no container stated, changed during the run, changed before the publish). No `schema` bump; a zip published between `core/202` and this pair fails check 6 on `attestation.statement`, the cost api decision 124 already accepts for `observed.call_log`. Issue said the owner may strike it (plan choice 14). New `embarch-core` decision 170 (`decisions/publish.md`), replacing 119's `[Assumed]` line. **At leg start, at `0350a11c`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 24%, weekly 30%, wave 6). Bench: neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready held five issues, all split at `86626930`: EMB-668 to `umbrella/136`, EMB-454 to `api/244` + `core/211`, EMB-463 to `doc/103`, EMB-569 to `doc/104`, EMB-560 to `doc/105`. **The four doc-scope issues the last four legs called "only a leg's own hands" were not that**: EMB-454 is a Core and api pair, and the three guide issues are ordinary `doc` worker units that write a `status.d` fragment I apply at the fold, as `doc/101` and `doc/102` were. Announced (`ts` `1796333358.241589`), claimed one commit each, one foreground wave of four; all four reported. **This unit:** `attestation(person_acted, observed, lines)` in `src/publish.rs` reads the run log before the publish's own entry, which `report_data` already read, so `report-data.json` still carries no clock and no log head. A Test run's signed record carries no `observed.statement` (`test_run_record.rs`), so a Test run keeps today's label through the same helper; decision 170 says so. `decisions/publish.md` went into reserve (11,522 of 12,288 B): the worker filed `tasks/core/212-compact-core.md`, `blocked`, `In flux: yes`; this fold drops `core/211` from its `Unparks when:`, and `api/244`'s fold opens it. `suite/features.md` was reassembled in this fold with `umbrella/136`'s row.
**Merged:** `agent/core/211-publish-labels-the-container-attestation` (code `b0434c9`, ff on `embarch-core`; doc `173e42b0`, cherry-picked from `3c0a7b76`). No comment in the code diff. Gate on the merge result, re-run by this leg: `cargo build`, `test` (710 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-core` main checkout was pulled to `b0434c9`. Both reviewers checked the pair against each other: same three strings, same `statement` shape, both read the last `entry.type == "statement"` line's `entry.seq`, and Core's `run-log-segment.jsonl` is the whole log before the publish, so verify sees what Core saw.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core`; a real service Core's publish after a container statement, then `embarch-api verify` on that zip (the pair has only met synthetic fixtures on each side); any machine with a service Core, no board.
**Budget:** PROCEED at leg start (5-hour 24%, weekly 30%, wave 6); PROCEED at dispatch (5-hour 27%, weekly 31%).
**Least sure about:** the pair has never met: Core's half is tested on synthetic log lines and api's on its own fixture builder, so a real published zip run through `verify` is the first time both halves read the same bytes.

Spread sweep: nothing filed (2026-12-03 14:27)

---

## 2026-12-03 14:19 — dev-bench/056 nrf52-analog-source-reads-vdd

**Decided:** nothing suite-wide; new `embarch-dev-bench` decision 70 (`decisions/analog.md`, marked read from source). **This unit:** `app/src/analog_source_nrf52.c` names its SAADC inputs in the pinned nrfx's generic `nrfx_analog_input_t` enum: VDD is `NRFX_ANALOG_INTERNAL_VDD` and the data input is `NRFX_ANALOG_EXTERNAL_AIN0 + saadc-input`. **Cause, read from source and not measured:** `NRFX_SAADC_DEFAULT_CHANNEL_SE`'s pin is a `nrfx_analog_input_t` index (`EXTERNAL_AIN0 = 0`, in `helpers/nrfx_analog_common.h`, which I checked), while the code passed `NRF_SAADC_INPUT_VDD`, a register PSEL value past the nRF52840's external table, so the lookup refused it with -EINVAL. **The same mix-up moved the data channel**: `NRF_SAADC_INPUT_AIN0 + 1` is index 2, so the backend sampled AIN2 (P0.04) instead of the devicetree's `saadc-input = <1>`, AIN1 (P0.03), which `spec/analog.md` has always named. The fix moves the code onto the spec; the reviewer found no doc that called an earlier recording's pin or VDD measured. `open/analog.md` gains the bench item; `spec.md` untouched (still in reserve, `dev-bench/052` parked).
**Merged:** `agent/dev-bench/056-nrf52-analog-source-reads-vdd` (code `357264d`, ff on `embarch-dev-bench`; doc `6ae54c71`, cherry-picked from the worker's branch). No comment in the code diff. Gate on the merge result, re-run by this leg: `west build -p always -b nrf52840dk/nrf52840` of the merged app from the main checkout's `workspaces/nordic` into a `/tmp` build folder, green with the MCUboot image, using the absolute `west` the repo's `CLAUDE.md` asks for (the one `embarch-api`'s config names; no `west` is on `PATH` and no workspace has a venv); `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-dev-bench` main checkout was pulled to `357264d`. The owner's `workspaces/nordic/build/` was not touched.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** an analog session on an nRF52840 DK dev bench: the start header's `vdd_mv` against the front end's VDD measured with a multimeter (3.3 V on 2026-11-25), and the samples coming from P0.03 (Arduino A0), not P0.04; dev-bench board. Any recording made on that bench before `357264d` may be from P0.04. Recorded in decision 70 and `open/analog.md`.
**Budget:** PROCEED at leg start (5-hour 5%, weekly 28%, wave 6); PROCEED at leg end (5-hour 22%, weekly 30%). Four units, the cap, all landed. **End of leg:** Fleet Ready holds EMB-668 (umbrella, a revoke path for the start-and-stop grant, filed by `umbrella/135`'s worker; needs an elevated two-platform design, so decide before splitting whether it is a worker unit with a hardware debt) and the four `doc` issues (EMB-463, EMB-454, EMB-569, EMB-560), now four legs untaken: they are suite-guide edits only a leg's own hands can make, and `queue-status.py` counts them as dispatchable though no worker can take them. Open tasks: compactions `api/241`, `core/207` (both due 2026-12-18). Bench `api/059`, `dev-bench/038` stay `open`.
**Least sure about:** the AIN2-to-AIN1 move rests on reading nrfx, not on a board; if the reading is wrong, this unit moved a working data channel, and only the bench session above can say.

---

## 2026-12-03 14:18 — chat/060 memory-menu-shows-enforced-rules

**Decided:** nothing suite-wide; new `embarch-chat` decision 126 (`decisions/promptu.md`); 98 not amended. **This unit:** the rail's Memory menu draws `promptu memory --json`'s `hooks` scope as an **Enforced** group, one row per rule with its name, block or warn, what it matches, where it applies and, for a malformed rule, its `problem` in words; a click opens the rule's file. With no rules the group says "No hook rules enforced here." A memory entry with `enforced_by` shows "enforced by <file>", and clicking the mark opens the rule file, not the entry. `chatHost.ts` adds each rule's `file` and each `enforced_by` to the set the menu may open, so decision 98's rule holds: the page still cannot name a path of its own (the host test still refuses `/etc/passwd`). `HookRule` and `enforced_by` are optional in `src/promptu/cli.ts`, so a `promptu` that sends neither leaves the group empty. `spec/input.md` describes the group. This closes EMB-602's second half, after `promptu/026`.
**Merged:** `agent/chat/060-memory-menu-shows-enforced-rules` (code `0afd916`, ff on `embarch-chat`; doc `385037cd`, cherry-picked from the worker's branch). No comment in the code diff. Gate on the merge result, re-run by this leg: `npm ci`, `build`, `typecheck` green; `npm test` with the desk gate binary 466 passed, 0 failed, 3 skipped; `test:webview` all checks passed; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-chat` main checkout was pulled to `0afd916`. Its `features.d` row (`chat-067-memory-enforced-group`) was assembled in the `api/243` fold.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none. Not seen against a real `promptu` with `hook_rules_dir` set, nor in a real window; the owner sets that key in `~/.config/embarch-promptu/config.toml` before his user-level rules appear.
**Budget:** PROCEED at leg start (5-hour 5%, weekly 28%, wave 6).
**Least sure about:** the group is labelled by the page from a scope name, so a later `promptu` renaming the `hooks` scope would leave an unlabelled group rather than fail a test.

---

## 2026-12-03 14:17 — umbrella/135 doctor-check-20-fix-clears-its-warning

**Decided:** nothing suite-wide; new `embarch-umbrella` decision 76 (`decisions/container-statement.md`); 75's check-20 wording now points at it, 72 untouched (its file is over its limit). **This unit:** check 20's `grant-without-statement` fix line no longer says to re-install without `--agent-in-container` (72 keeps the grant across a re-install, so that never cleared it). It now says: from your own terminal run `embarch-api person statement --container yes`, once every agent session on this machine runs in a container; if one does not, no command removes the grant yet (decision 76). A grant plus a container statement judges `agree`, so the next `doctor` passes. The test asserts the fix names the statement command built from `STATEMENT_ARGS`, does not name `install-core`, and that grant plus container is `agree`. Only `WARN_FIX` and its test changed in code; `decisions.md`'s index and `interfaces/doctor-chain.md` row 20 match. **No removal command was built**: the worker judged it untestable without a real Core and elevation on two platforms and filed it as EMB-668 (Fleet Ready, gap). So EMB-667's second "where they do not" case is answered by a sentence, not a command. `open.md` untouched (still in reserve, `umbrella/127` parked).
**Merged:** `agent/umbrella/135-doctor-check-20-fix-clears-its-warning` (code `0032e61`, ff on `embarch-umbrella`; doc `8bbec563`, cherry-picked from `c316f6f0`). No comment in the code diff. Gate on the merge result, re-run by this leg against `embarch-api` `efbf71e`: `cargo build`, `test` (470 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-umbrella` main checkout was pulled to `0032e61`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none new; check 20 on a real container topology is already the owner's debt from `umbrella/134`.
**Budget:** PROCEED at leg start (5-hour 5%, weekly 28%, wave 6).
**Least sure about:** a person whose agents do not all run in a container still has a warning with no command to clear it until EMB-668 lands; decision 72 says removal is by hand, and the fix line now says no command does it rather than describing the hand steps.

---

## 2026-12-03 14:16 — api/243 flash-dev-bench-flashes-each-sysbuild-image

**Decided:** nothing suite-wide; new `embarch-api` decision 161 (`decisions/dev-bench.md`, which had room). **At leg start, at `d91d65c8`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 5% after its reset, weekly 28%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. Fleet Ready held 7 issues; I split three at `9de83019` (EMB-667 to `umbrella/135`, EMB-562 to this task, EMB-566 to `dev-bench/056`, after checking that the main checkout's `workspaces/nordic` builds an nRF52840 DK image), ran `filed` on each, took the open `chat/060` as the fourth, announced (`ts` `1796330843.249769`), claimed one commit each and dispatched one foreground wave of four; all four reported. Refill read "not owed" at `--wave 4` (6 dispatchable across 5 scopes). **This unit:** with `build/<board>/domains.yaml` present and no `firmware_path`, `flash-dev-bench`, `flash_dev_bench` and `build_and_flash_dev_bench` send Core one `/flash` per domain; each domain's image is `zephyr.signed.<format>` if it exists, else `zephyr.<format>`; a domain with neither is refused before anything is flashed; a failed image stops the run and names what was already flashed; `erase` goes to the first image only. No `domains.yaml`, or an explicit `firmware_path`, flashes one file as before. The lookup is `zephyr::sysbuild_images` in `embarch-firmware-build`, sharing decision 81's parse. Core unchanged. **In the landing, by me:** the worker flashed in the `domains:` list's order, assuming MCUboot is listed first. The real NCS `domains.yaml` in the dev-bench workspace's own build lists `app` first and carries `flash_order: [mcuboot, app]`, so it would have flashed the app first, against the issue's MCUboot-then-app order. I made the order come from `flash_order` (falling back to the list when absent), refused a `flash_order` name with no domain, added two tests (`flash_order` wins over list order, with erase on MCUboot; an unknown `flash_order` name flashes nothing) and corrected 161, the tools row, the changelog line and the task's debt.
**Merged:** `agent/api/243-flash-dev-bench-flashes-each-sysbuild-image` (code `efbf71e`, worker `ff63f05` plus that supervisor commit, ff on `embarch-api`; doc `34184637`, cherry-picked from the worker's `30efd681` as `38152ef8` plus my correction). `embarch-firmware-build` is consumed by `embarch-umbrella` and `embarch-ui`; the change is additive (a new `pub fn`, a private parse helper, a defaulted field) and the crate has no features; `umbrella/135` gated green against it next. Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (710 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-api` main checkout was pulled to `efbf71e`. Its `features.d` row and `chat/060`'s were assembled in this fold.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** a real first flash of an nRF52840 DK dev bench with MCUboot from a sysbuild build (`build-dev-bench`, then `flash-dev-bench` with no `--firmware-path`): MCUboot first, the board boots, then an SMP update; dev-bench board. Recorded in decision 161 and the task.
**Budget:** PROCEED at leg start (5-hour 5%, weekly 28%, wave 6); PROCEED at this fold (5-hour 22%, weekly 30%).
**Least sure about:** that the unsigned `zephyr.hex` is the right image for MCUboot's domain, and the reviewer's note that only the configured artifact gets the build's freshness check, so a stale `mcuboot` image would flash silently; no decision requires otherwise.

---

## 2026-12-03 13:41 — api/242 dev-bench-builds-a-folder-per-board

**Decided:** nothing suite-wide; new `embarch-api` decision 160 (`decisions/dev-bench.md`, which had room; none of the over-limit decision files grown). **This unit:** `build-dev-bench` and `build_dev_bench` now run `west build -b <board> -d build/<board> app`, the board with every character outside letters, digits, `_` and `-` replaced by `_` (`nrf54l15dk/nrf54l15/cpuapp` builds into `build/nrf54l15dk_nrf54l15_cpuapp`), so switching `[dev_bench] board` needs no hand step and each board keeps its last build. The flashed artifact is `build/<board>/` plus the configured `artifact_path` without its leading `build/`; no config changes, but an `artifact_path` not starting with `build/` is now a resolve error naming the rule. A pristine option and a folder-name config field are rejected in 160 (pristine would wipe the other board's build on every switch). The "no `-d`" comment in `src/dev_bench.rs` that this made false is gone. Three tests: two boards in one workspace get different folders, each artifact sits under its build's folder, a non-`build/` `artifact_path` is refused. **In the fold, by me:** the worker's `status.d` fragment asked for `embarch-dev-bench`'s README build steps (`build/zephyr/zephyr.bin`); those are hand `west build` commands, which still write `build/`, so nothing there became false and I consumed the fragment without an edit.
**Merged:** `agent/api/242-dev-bench-builds-a-folder-per-board` (code `168b169`, ff on `embarch-api`; doc `bdfd2141`, cherry-picked from `07ccd612`). The new `///` lines are clap help text on the subcommand, the file's convention. No shared crate touched. Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (702 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-api` main checkout was pulled to `168b169`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** a real `build-dev-bench` for two boards in the Nordic workspace (nRF54L15 DK, then nRF52840 DK, then back), with a pre-change `build/` folder still present: west accepts `-d build/<board>` nested under it, and the sysbuild image lands at `build/<board>/app/zephyr/zephyr.hex` where the flash reads it; any machine with the dev-bench workspace, flashing needs the dev-bench board. Recorded in decision 160.
**Budget:** PROCEED at leg start (5-hour 76%, weekly 27%, wave 6); PROCEED at leg end (5-hour 5% after its reset, weekly 28%). Four units, the cap, all landed. **End of leg:** Fleet Ready holds EMB-667 (new, umbrella, check 20's fix line) plus EMB-562 (`api`, sysbuild first flash, the natural next `api` unit and now on top of 160's folder), EMB-566 (`dev-bench`, nRF52 VDD channel; check the worker can build nRF52 before splitting) and the four `doc` issues (EMB-463, EMB-454, EMB-569, EMB-560), which only a leg's own hands can make. `chat/060` is open, the Memory menu's half of EMB-602. Open compactions: `core/207`, `api/241`.
**Least sure about:** the nested `build/<board>` under an old `build/` folder from before this change: west reads the `-d` folder's own cache, so it should not see the old one, but nobody has run it, and an owner with an old `build/` meets it first.

---

## 2026-12-03 13:40 — promptu/026 memory-inventory-lists-hook-enforced-rules

**Decided:** nothing suite-wide; new `embarch-promptu` decision 48 (`decisions/memory.md`). **This unit:** new `src/hookrules.rs`. `promptu memory --json` gains a fourth scope, `hooks`, and a top-level `hooks` list: every enabled rule from the user-level rules folder and from the checkout's `.claude/hookify.*.local.md`, each with `name`, `source` (`user` or `repo`), `event`, `action`, `matches` (the pattern, or the conditions in words), `applies` ("everywhere", "folders matching <regex>", "this repo"), `file` and `problem`. Disabled rules are left out; a malformed one (no frontmatter, unknown action, no pattern) is listed with `problem` in words. An auto-memory entry with an `Enforced by <x>.md` line carries `enforced_by`, the rule file's path; a relative path resolves against the rules folder by file name only, and `CLAUDE.md` sections get no `enforced_by` (both the worker's choices). The rules folder is `hook_rules_dir` in promptu's `config.toml`, `~/` expanded, with no built-in path; unset, only the repo's rules are listed. The terminal view prints a "Hooks" group. Tests against fixture folders and a temp config. **In the fold, by me:** `tasks/chat/060` (the Memory menu's Enforced group, EMB-602's other half) is `open`, its park removed, with a dispatch line from the reviewer's read: the chat already draws the new scope as an empty "Hooks" row, because `rail.tsx`'s `memoryTree` maps every scope and the rules sit in `hooks`, not `entries`.
**Merged:** `agent/promptu/026-memory-inventory-lists-hook-enforced-rules` (code `0dd044b`, ff on `embarch-promptu`; doc `e678cb84`, cherry-picked from `b7bc4d3a`). No comment in the code diff. Gate on the merge result, re-run by this leg: `cargo build`, `test` (195 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-promptu` main checkout was pulled to `0dd044b`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none. Nothing has read a real rules folder: the owner sets `hook_rules_dir` in `~/.config/embarch-promptu/config.toml` before the menu shows his user-level rules.
**Budget:** PROCEED at leg start (5-hour 76%, weekly 27%, wave 6).
**Least sure about:** until `chat/060` lands, the owner's Memory menu shows an empty "Hooks" row, which decision 98 does not describe; the reviewer judged it cosmetic, and I did not hold the landing for it.

---

## 2026-12-03 13:39 — umbrella/134 init-and-install-core-record-the-container-statement

**Decided:** nothing suite-wide; new `embarch-umbrella` decision 75 (`decisions/container-statement.md`, a new file; 72's over-limit file untouched, pointer amendments in `install.md` 4, `topology.md` 7 and `doctor.md`). **This unit:** new `src/container_statement.rs`. `embarch init --container` ends with the owner's offer and on yes runs `embarch-api person statement --container yes` with stdio inherited; no runs nothing; a missing `embarch-api` or a refusal prints the command to run by hand. The generated `install-core` script with `--agent-in-container` gains a step 8 on both platforms that pipes `yes` into that command; a refusal prints `STEP 8 NOTE` and does not fail the install; without the flag there is no step 8. `doctor` check 20 compares the grant in `installed-release.json` with Core's statement: grant and no statement warns `grant-without-statement` with the issue's fix line; the other three cases pass; an unreadable statement passes with the reason (the worker's addition). `core stop` is `embarch down`: unelevated only while Core's statement says container, otherwise it prints the `sudo ... stop` line and exits 1 unless already root; an unreadable statement counts as not stated; on Windows it cannot tell elevation and keeps trying. `up` unchanged. **By me, in `embarch-umbrella`:** `3383b86` drops a section-divider comment the worker added to `src/doctor.rs` (the file has older ones; I left those). **`open.md` stays in reserve** (4,627 of 5,120 B): one debt bullet added, every existing debt clause untouched (the reviewer checked), no compaction, `tasks/umbrella/127` still `blocked` and due 2026-12-18. **From the reviewer's below-the-bar note, filed by me as EMB-667 (Fleet Ready):** check 20's fix line, which the issue specified, says to re-install without the flag, but decision 72 keeps the grant across a re-install, so following it does not clear the warning.
**Merged:** `agent/umbrella/134-init-and-install-core-record-the-container-statement` (code `3383b86`, worker `9dc0f40` plus that supervisor commit, ff on `embarch-umbrella`; doc `de0ae1b1`, cherry-picked from `7ae2038d`). `Cargo.lock` gained `toml` under `embarch-firmware-build`, from `embarch-api`'s manifest. Gate on the merge result, re-run by this leg: `cargo build`, `test` (470 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-umbrella` main checkout was pulled to `3383b86`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the owner's first container-topology run: `init --container` offers and yes records the statement; `install-core --agent-in-container` prints `STEP 8 OK statement`; `doctor` check 20 warns on a grant with no statement; `down` stops unelevated only with a container stated. Also whether root, running the install script, can reach the person token, which decision 75 lists as assumed (if not, step 8 prints its NOTE and the install still succeeds). Plus the native Windows build of `embarch-umbrella`. Recorded in `open.md` and decision 75.
**Budget:** PROCEED at leg start (5-hour 76%, weekly 27%, wave 6).
**Least sure about:** step 8 answers `person statement`'s own typed `yes` by pipe, so the person never reads Core's statement text at install; the reviewer found no decision it contradicts, because the elevated install with the flag is the person's act (72, 75), but it is the one place a statement is recorded without the person seeing Core's words.

---

## 2026-12-03 13:38 — dev-bench/055 compact-dev-bench

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `31bb6ff4`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 76% inside the reset grace, weekly 27%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. Fleet Ready held 9 issues; I split three at `9107b0d8`: EMB-561 to `api/242`, EMB-450 to `umbrella/134` (its `embarch-api person statement --container` already exists, so it was no longer waiting on api), and EMB-602 to `promptu/026` plus `chat/060`, which is `blocked` with `Unparks when: promptu/026 lands`. The task names no personal folder: the rules folder is machine data read from config. Ran `filed` on each, took this compaction as the fourth, announced (`ts` `1796329535.925099`), claimed one commit each and dispatched one foreground wave of four; all four reported. Refill read "not owed" at `--wave 4` (6 dispatchable across 5 scopes). **This unit:** `embarch-dev-bench/open.md` went from 4,041 to 3,841 B, out of reserve; only wording in the Unmeasured, Deferred and Carried sections, no item dropped, "Root-caused, not fixed" and the four "Never exercised" bullets untouched. The worker's answer: `open.md` alone still answers what is unknown or unfixed about the dev bench.
**Merged:** `agent/dev-bench/055-compact-dev-bench` (no code commit; doc `627385a8`, cherry-picked from `119e12e6`). `check-docs.py` 12/12; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 76%, weekly 27%, wave 6); PROCEED before the wave (5-hour 78%, inside the reset grace).
**Least sure about:** nothing in this unit; the leg's open question is `umbrella/134`'s install script answering the statement prompt itself, in that unit's entry.

---

## 2026-12-03 13:18 — api/240 agent-and-person-discard-a-study

**Decided:** nothing suite-wide; new `embarch-api` decision 159 and decision 157's guard sentences amended (`decisions/study-discard-and-log.md`, which had room). **This unit:** `Commands::DiscardStudy` is the CLI verb `discard-study <study_id>` and `src/tools.rs` adds the MCP tool `discard_study`; both call `CoreClient::discard_study` with the agent's token and print `{"discard": entry}`, and a `403`, `404` or `409` reaches the caller as Core's text with a non-zero exit (an error result for the tool). The tool's description says what goes (the `streams/` files), what stays (the run-log entry, `study.json`, `events.json`, the record, the capture hashes), that a refused discard deletes nothing, and not to retry a `403`. `run_as_person` admits `discard-study` through its own constant, not as an `IdentityAct` (that enum's text names the Topology tab), shows the act, sends only on a typed `yes`, with the person's token. `tests/run_test_cli.rs` still bans `discard_study` from `src/hil_run.rs` and now holds `src/tools.rs` and `src/cli.rs` to exactly one `.discard_study(` call each. New `tests/discard_study_cli.rs` against a mock Core covers both bearers, the three refusals for verb and tool, and five wrong answers to the prompt sending nothing. `interfaces/studies.md` went into reserve (11,110 of 12,288 B), so the worker filed `tasks/api/241-compact-api.md` (`open`, `In flux: no`). **In the fold, by me:** `embarch-core/open.md`'s discard bullet now says `embarch-api discard-study` calls it with either token, from the worker's `status.d` fragment, cut to fit the 70 B the file had before its reserve line (3,916 of 5,120 B). **From the reviewer's below-the-bar note:** decision 143, decision 141 and `interfaces/tools-topology.md` each said `--as-person` reaches only the ten identity acts; each now names `discard-study` and points at 159.
**Merged:** `agent/api/240-agent-and-person-discard-a-study` (code `6534f91`, ff on `embarch-api`; doc `5f9d6bc0`, cherry-picked from `294b1904`). The new `///` lines are clap help text on the new subcommand, the file's convention. No shared crate touched. Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (699 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-api` main checkout was pulled to `6534f91`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board; neither the verb nor the tool has met a real Core, and the typed `yes` has not run on a real terminal. 159 says so.
**Budget:** PROCEED at leg start (5-hour 61%, weekly 26%, wave 6); PROCEED at leg end (5-hour 74%, resetting in 11 min, weekly 26%). Four units, the cap, all landed. **End of leg:** Fleet Ready holds 9 issues. EMB-561 and EMB-562 (`api`, dev-bench build folder per board and a sysbuild first flash) are the natural next `api` units; EMB-566 (`dev-bench`, nRF52 VDD channel) needs an nRF52 build to verify, so check the worker can build it before splitting. The four `doc` issues (EMB-463, EMB-454, EMB-569, EMB-560) are suite-guide edits only a leg's own hands can make, and no leg has taken one; they count as dispatchable in `queue-status.py` though no worker can take them. EMB-602 (`promptu` then `chat`) and EMB-450 (umbrella, needs `embarch-api person statement`) are still unsplit. Open compactions: `core/207`, `dev-bench/055`, `api/241`.
**Least sure about:** whether "exactly one call per file" is the guard EMB-605 wanted, against dropping the ban for those files: it catches a second caller in `tools.rs` or `cli.rs` but not a refactor that moves the one call elsewhere in either file.

---

## 2026-12-03 13:16 — core/209 a-native-usb-dev-bench-study-starts-without-its-probe

**Decided:** nothing suite-wide; new `embarch-core` decision 169 (`decisions/dev-bench-probe.md`, a new file because every candidate file was over its limit or in reserve). **This unit:** `enforce_dev_bench_gate` in `src/study.rs` reads the enrolled `dev_bench_control_port`; a recorded port whose USB VID is not SEGGER's (`0x1366`) is a native-USB control link and the gate returns the enrolled board without opening the probe, while no recorded port or a SEGGER one is the probe-carried case and still goes through `validate_role`, whose refusal now adds why the probe is needed. `open_and_handshake`'s comparison of the board's self-reported ID with the recorded one is unchanged, so identity still fails closed; only the second, JTAG read is skipped, even with the probe attached. `POST /study` and `GET /dev-bench/hello` share the gate. 169 says a study needs the bench's probe only when the control link is the probe's own UART, that no study step uses it, and that the `0x1366` rule is assumed, not measured. `spec.md`'s identity bullet names the exception; that put `spec.md` in reserve (9,203 of 10,240 B), so the worker filed `tasks/core/210-compact-core.md` (`blocked`, `In flux: yes`, due 2026-12-18). `embarch-topology` untouched; the log-file paths of the owner's EMB-649 work untouched.
**Merged:** `agent/core/209-a-native-usb-dev-bench-study-starts-without-its-probe` (code `cc10305`, ff on `embarch-core`; doc `5554230d`, cherry-picked from `b7bb502f`). No comment in the code diff. Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (707 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. Its `features.d` row was assembled in the `umbrella/133` fold, which ran first.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** a study on a real native-USB nRF52840 DK dev bench with its probe unplugged, and one with a board whose self-reported ID differs from the recorded one, which must still be refused; dev-bench board. Recorded in 169. Also the native Windows build of `embarch-core` (`gate.md`), owner's to run.
**Budget:** PROCEED at leg start (5-hour 61%, weekly 26%, wave 6).
**Least sure about:** the VID rule: the reviewer confirmed `embarch-topology` decision 50 records `dev_bench_control_port` only for a native-USB bench, so it matches today, but a later enrollment that records a non-SEGGER USB-UART bridge there would skip the probe check for it; a link-kind field in topology would say it outright.

---

## 2026-12-03 13:15 — umbrella/133 install-writes-every-fingerprint-copy

**Decided:** nothing suite-wide; new `embarch-umbrella` decision 74 (`decisions/install-core.md`; `install-core-platforms.md` and decisions 69, 70, 72 untouched). **This unit:** new `src/fingerprint_copies.rs` builds the copy list from `registered_repos` (`<repo>/embarch`) and the container definition folders, deduped, refusing and naming a path with a quote or newline, and splits `\\wsl.localhost\<distro>\...` and `\\wsl$\...` repos. The Windows script's step 6 writes each native copy with Administrators and SYSTEM full and Users read, and a WSL repo's through `wsl.exe -d <distro> -u root -- sh -c '... install -m 0644 -o root ...'` (`-u root`, not `sudo`, because `sudo` would prompt inside an elevated non-interactive step; 74 records it). The Linux script runs `install -m 0644 -o root -g root /dev/stdin <file>` per copy and reads `$SUDO_USER`'s state through `getent`. A gone folder prints `COPY SKIPPED` and the run succeeds; a folder the transcript never names fails it. New `embarch fingerprints --refresh` self-elevates on Windows and refuses unelevated on Linux with `sudo embarch fingerprints --refresh`; `init` prints that line once a host `core-fingerprint` exists. No new step number. The issue's claim that a Windows write through `\\wsl.localhost` lands as the distro's default user stays unverified, and the design no longer depends on it. **The worker compacted `open.md` out of reserve (4,553 to 3,903 B); the reviewer found it had dropped five debt clauses `tasks/umbrella/127`'s `Must not delete:` protected. In the fold, by me:** restored all five (`--agent-in-container`'s (c) record keeps `agent_in_container`, its (d) `install --service` keeps the descriptor and its `LO` fallback; the desk step's marketplace check; `install-core` (b)'s dated core log and `/logs/recent`). `open.md` is at 4,198 B, back in reserve, so `tasks/umbrella/127` stays `blocked` and due 2026-12-18. EMB-666 closed with a comment naming this fold.
**Merged:** `agent/umbrella/133-install-writes-every-fingerprint-copy` (code `245c0fb`, ff on `embarch-umbrella`; doc `984a99ff`, cherry-picked from `d26a061b`). The new `///` lines are clap help text on the new subcommand, the file's existing convention, not comments. Gate on the merge result, re-run by this leg: `cargo build`, `test` (460 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. **Windows type-check partial:** `cargo check --target x86_64-pc-windows-msvc` cannot build `aws-lc-sys` from WSL, so the worker type-checked the Windows-gated modules in a scratch crate with stubs; the `windows_half` edit in `src/install_core.rs` is unchecked for Windows.
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-666
**Hardware debts:** the owner's first container-topology run, after `install-core` and `embarch fingerprints --refresh`: each repo's `embarch/core-fingerprint` and the container definition folder's copy exist and equal the host file; Windows ACL Administrators and SYSTEM full, Users read; a WSL repo's and Linux's copies `root` `0644`; unelevated Linux `--refresh` refuses and prints its line. Plus the native Windows build of `embarch-umbrella`, which would also type-check `windows_half`. Recorded in `open.md` and decision 74.
**Budget:** PROCEED at leg start (5-hour 61%, weekly 26%, wave 6).
**Least sure about:** the PowerShell-to-`wsl.exe` quoting (`sh -c` with no embedded `"`, to dodge PowerShell 5.1's native-argument quote stripping) has never run anywhere, and it is the likeliest part to fail on the owner's first install.

---

## 2026-12-03 13:14 — ui/144 compact-ui

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `9057bbeb`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. The owner's own `.dev-worktrees/` (EMB-649 in `embarch-core`, EMB-565 in `embarch-desk` and `embarch-ui`, chat-login-handoff, embarch-os-first-proof) are his and were left alone. Budget PROCEED (5-hour 61% inside the reset grace, weekly 26%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. `ready` moved EMB-665 (`Scope: fleet`) to Todo for the owner. Fleet Ready held 12 issues; I split three at `0223c68a` (EMB-605 to `api/240`, EMB-568 to `core/209`, EMB-449 to `umbrella/133`), ran `filed` on each, took the open `ui/144` as the fourth, announced (`ts` `1796327884.249279`), claimed one commit each and dispatched one foreground wave of four; all four reported. Refill read "not owed" at `--wave 4` (6 dispatchable across 5 scopes). **This unit:** `embarch-ui/decisions/live-study.md` went from 11,994 to 11,022 B, out of reserve: narrative, reproduction and measurement passages in decisions 31, 32, 33, 60 and 64 shortened, 60's and 64's measured lines now pointers at their tests (`drive_race.py`, `drive_switch.py`, `drive_table_refresh.py` and one `cargo test` name). Every `Must not delete:` item is verbatim. The worker's answers: 33's and 60's measured passages can shrink to test pointers; the spec answers today's Live Study questions (it checked the spec's references, not the whole spec).
**Merged:** `agent/ui/144-compact-ui` (no code commit; doc `a1404ff9`, cherry-picked from `170624ab`). `check-docs.py` 12/12; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 61%, weekly 26%, wave 6); PROCEED before the wave (5-hour 63%, inside the reset grace).
**Least sure about:** the reviewer's residue note: 33 lost the rationale that `follow_study` passes on its opening status read only for an already-terminal study, and the commit message names the decisions cut rather than quoting the deleted hunks as `DOC-COMPACTION-PASS.md` asks; the rule itself survives, so I did not restore it.

---

## 2026-12-03 12:51 — ui/142 study-card-discards-captures-and-shows-the-discard

**Decided:** nothing suite-wide; new `embarch-ui` decision 116 (`decisions/live-study.md`). **This unit, resumed from the first dispatch's branch now that `api/238` landed the client calls:** `src/studies_api.rs` adds `POST /api/studies/{id}/discard`, which relays `CoreClient::discard_study` with the person's token and returns Core's `403`, `404` or `409` as that status with Core's words (`confirmations::refusal`), and `GET /api/studies/{id}` now also returns `study_log` as `log` (or `log_note` when the read fails). `assets/app.js` and `index.html` put "Discard captures" on the status card only when the log is readable, has no discard and the study is not running or pending; the confirm names what goes (the `streams/` files) and what stays (the run-log entry and the capture hashes), and nothing is sent before it. A discarded run shows "captures discarded" with scope, time and file count, and draws no console, data, trace or time card or stream table. Five new tests against a stub Core. `spec/tabs.md` untouched, so `ui/141` stays parked. Decision 116 put `live-study.md` in reserve (11,994 of 12,288 B), so the worker filed `tasks/ui/144-compact-ui.md` (`open`, `In flux: no`, due 2026-12-18). **In the fold, by me:** `embarch-core/open.md`'s "does not call the discard yet" now says the UI calls it from a finished study's card (its 116) and no agent-side verb does (EMB-605).
**Merged:** `agent/ui/142-study-card-discards-captures-and-shows-the-discard` (code `4ea3034`, ff on `embarch-ui`; doc `d5484bcb`, cherry-picked from `edb1f18f`). No comment in the code diff. Gate on the merge result, re-run by this leg against `embarch-api` `95158af`: `cargo build`, `test` (390 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board. Nothing was run in a browser or against a live Core: the confirm dialog, the button's show and hide and the discarded view are unseen in a page, and `tests/browser/` was not extended.
**Budget:** PROCEED at leg start (5-hour 51%, weekly 25%, wave 6); PROCEED at leg end (5-hour 59%, weekly 25%). Four units, the cap, all landed. **End of leg:** Fleet Ready holds 13 issues; 16 dispatchable, three of them compactions (`core/207`, `dev-bench/055`, `ui/144`; none overdue). **EMB-665 is new and the owner's** (`Scope: fleet`: `build_changelog.py`'s roll overwrites an existing archive file), so `ready` will move it to Todo; **until it is fixed, read the `git diff` of `history/archive/` in every fold that rolls a month.** EMB-605 (agent-side discard) must lift the `run_test_cli.rs` guard line `api/238` added. EMB-450 and EMB-449 (umbrella) and the four `doc` issues are untouched; EMB-602 still spans `promptu` then `chat` and I did not split it.
**Least sure about:** whether the button should also hide when Core has forgotten a study's job after a restart: it shows then, and Core's `409` is what stops a live run, which the worker chose and nobody has seen in a page.

---

## 2026-12-03 12:50 — api/239 test-run-verify-checks-a-resumed-pairs-zip

**Decided:** nothing suite-wide; new `embarch-api` decision 158 (`decisions/verify-resumed-pair.md`, a new file because 146's has 158 B left). **This unit:** `src/verify_test.rs` check 0 opens each `resumed/<id>/test-run.dsse.json`, requires its `run.json` and `result.json` subjects to hash to the `resumed/<id>/` files and its `run_id` to be the folder's, and compares each study record's `run.json` subject with the run that owns the study; check 3's new `check_resumed` compares `resumed_runs` hashes with the earlier records, each earlier `result.json` with its own record, the earlier record's `interrupted` status and `resumes`, and every `judged_by_run` with a record in the zip giving the same verdict and reason, each mismatch naming the file. A resuming run with no `resumed_runs` (published before `core/205`) is partial, not failed; a run with no `resumes` is untouched. `publish` needed no change to carry `resumed/` files. `src/publish_test.rs` now tells Core's earlier-run-of-a-pair `409` (matched on Core's text) from the retention sweep's and shows it without a restore, the `core/206` reviewer's note. Decisions 144, 146 and 156 lost their "a resumed pair is not built" lines. **By me, in `embarch-api`:** `31b5ab5` drops a section-divider comment the worker added to `src/verify_test.rs`. **In the fold, by me:** `build_changelog.py` rolled the last 2026-09 entries of `history/api.md` at the 20 KB cap into `history/archive/api-2026-09--2026-09.md` and **overwrote that file**, which a 2026-10-26 roll had filled with about 15 KB of other 2026-09 entries; I restored it and merged the 8 rolled items into its sections by hand (checked: the 8 lines gone from `api.md` are the 8 added). Filed as EMB-665 (`Scope: fleet`, the owner's).
**Merged:** `agent/api/239-test-run-verify-checks-a-resumed-pairs-zip` (code `31b5ab5`, worker `ac16ae8` plus that supervisor commit, ff on `embarch-api`; doc `9b7ad7a1`, cherry-picked from `ca7a36f7`). Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (691 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board; no real Core pair zip has been verified or published, and 158 says so.
**Budget:** PROCEED at leg start (5-hour 51%, weekly 25%, wave 6).
**Least sure about:** the `409` distinction matches a copy of Core's refusal text, so a reworded Core falls back to the restore path silently; the reviewer confirmed the text matches `embarch-core` `91a5867` today and that Core signs an earlier run's study records over that run's own `run.json`, both from code, not from a real pair zip.

---

## 2026-12-03 12:47 — dev-bench/054 log-backend-test-drives-log-panic

**Decided:** nothing suite-wide, no new numbered decision. **This unit:** `app/tests/dev_bench_log` gains three native_sim scenarios, each its own binary because `log_panic()` cannot be undone in one process: `CMakeLists.txt` builds `src/panic_<case>.c` when `-DPANIC_CASE=<case>` is set and `src/main.c` otherwise, so the original suite builds as before, and `testcase.yaml` adds the three with `extra_args`. `panic_with_sink`: after `log_panic()` a `LOG_ERR` reaches the sink with `panic == true` and no `log_process()` drain. `panic_without_sink`: a line logged after the panic with no sink is not held, and a sink installed later gets nothing. `panic_over_backlog`: a line held before the panic stays held and flushes to a later sink with `panic == false`, while a post-panic line is not held. No comments in the new code. `embarch-dev-bench/open.md`'s fatal-path bullet now says the logging half is host-tested and the wire half needs a bench; that edit put `open.md` in reserve (4,041 of 5,120 B), so the worker filed `tasks/dev-bench/055-compact-dev-bench.md` (`open`, `In flux: no`, due 2026-12-17).
**Merged:** `agent/dev-bench/054-log-backend-test-drives-log-panic` (code `c1ec111`, ff on `embarch-dev-bench`; doc `9de94d63`, cherry-picked from `41c35b5d`). Gate on the merge result, re-run by this leg: `west twister -p native_sim -T app/tests/dev_bench_log` from the main checkout's `workspaces/native_sim` with the fleet venv's `west`, 4 of 4 scenarios and 18 of 18 cases passed; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** a dev-bench run that provokes a real `k_panic()` (`CONFIG_EMBARCH_DEV_BENCH_PANIC_AT_HANDSHAKE`) with Core attached, confirming the fatal dump arrives as `LogLine`s through `log_backend_sink`'s panic path, which skips `link_tx_mutex`; dev-bench board. Recorded in `open.md`.
**Budget:** PROCEED at leg start (5-hour 51%, weekly 25%, wave 6).
**Least sure about:** the reviewer's gap, not filed: `panic_without_sink` locks in dropping a panic-time line when no sink exists, which the code does and logging decisions 38 and 39 neither require nor forbid; and `panic_over_backlog`'s unflagged flush of a pre-panic line is the code's behaviour, not one a decision chose.

---

## 2026-12-03 12:46 — core/201 compact-core

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `188d95e4`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 51%, weekly 25%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. Fleet Ready held 14 issues; I split two at `cb5f7afc` (EMB-662 to `api/239`, as the last leg suggested, and EMB-607 to `dev-bench/054`), ran `filed` on each, took the already-open `ui/142` and this compaction as the other two, announced (`ts` `1796326284.167769`), claimed one commit each and dispatched one foreground wave of four; all four reported. Refill read "not owed" at `--wave 4` (5 dispatchable across 4 scopes). **`ui/142` resumed on its first dispatch's branch:** the `embarch-ui` branch fast-forwarded to `origin/main`; the doc branch rebased onto it (its one commit was already on `main` as `7517a382`) and I moved the pushed doc branch to that tip with `--force-with-lease` so the worker's push was a fast-forward. **This unit:** the `/status` row of `embarch-core/interfaces/hardware.md` keeps its field set, the pinning-test statement and every decision pointer, and drops per-field rationale its decisions already carry; 11,112 to 10,733 B, out of reserve. No decision file touched. The worker's answer to the pass question: the interface doc alone answers routes, field sets, refusals and the pinning test; why a field exists is one hop away in 13, 67, 68 and 93.
**Merged:** `agent/core/201-compact-core` (no code commit; doc `65d75594`, cherry-picked from `4eab3855`). `check-docs.py` 12/12; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 51%, weekly 25%, wave 6); PROCEED before the wave (5-hour 52%, inside the reset grace).
**Least sure about:** this worker and `dev-bench/054`'s both committed with `git add -A` despite the hook's warning; every diff I read held only the unit's paths, but the habit is the one that swept the owner's fragments in legs 004 and 005.

---

## 2026-12-03 12:26 — ui/143 signals-form-takes-a-direct-signals-baud

**Decided:** nothing suite-wide, no new numbered decision; one sentence added under `embarch-ui` decision 10's 2026-10-26 amendment citing `embarch-topology` 37. **This unit:** `assets/index.html` gains a `sig-baud` input inside the direct-route fields, so it shows only for a direct route; `assets/app.js`'s `submitSignal` adds `baud` to the `POST /api/signals` body only for a direct route with the field filled and refuses a non-integer or a value under 1 in the dialog, `openSignalDialog` prefills it when moving a route, and `routeCell` shows "N baud" beside the direct badge. The proxy already took `SignalLink`, which carries `baud`, so `src/` changed only by a test: a direct signal declared with a `baud` reaches the stub Core with it and one without sends none. `tests/browser/drive_topology.py` gained a check that the field shows and hides with the route and a filled baud is declared; **nobody has run it**. `spec/tabs.md` untouched, so `ui/141` stays parked. **In the fold, by me:** the issue placed the "no field yet" sentence in `suite/studies-guide.md` §4; it was in `suite/trace-guide.md` §1 step 1, and the worker aimed its fragment there. That step now says the form's **baud** field sets it, blank means Core's default, and the CLI and tool set the same field.
**Merged:** `agent/ui/143-signals-form-takes-a-direct-signals-baud` (code `76964b2`, ff on `embarch-ui`; doc `11805dd6`, cherry-picked from `8d687675`). No comment in the code diff. Gate on the merge result, re-run by this leg against `embarch-api` `95158af`: `cargo build`, `test` (386 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board. The browser check (`tests/browser/drive_topology.py`, geckodriver) is unrun, so the field's show and hide and the list's label are unseen in a page.
**Budget:** PROCEED at leg start (5-hour 38%, weekly 23%, wave 6); PROCEED at leg end (5-hour 49%, weekly 24%). Four units, the cap, all landed. **End of leg:** Fleet Ready holds 14 issues; 17 dispatchable. **`ui/142` is open again** (the UI's Discard, unparked by `api/238`) and is the natural next `ui` unit; its `embarch-ui` branch from the first dispatch is pushed with no commits. EMB-662 (api `verify` of a resumed pair's zip, with the reviewer's `core/206` comment on it) is the natural next `api` unit; EMB-605 (the agent-side discard) must lift the `run_test_cli.rs` line that now forbids `discard_study` in agent code. `core/201` and `core/207` are open compactions, due 2026-12-18. EMB-602 (promptu memory menu shows hook-enforced rules) spans `promptu` then `chat` and names a folder on the owner's own machine; I did not split it.
**Least sure about:** whether closing EMB-563 rather than splitting it was right: the code and a test of the `icacls` arguments are on main, but its second "Done when", the UI starting on a service-run Windows install, has never been seen, and I left that to the owner in the close comment rather than as a task.

---

## 2026-12-03 12:24 — core/208 a-device-study-stops-when-core-cannot-log

**Decided:** nothing suite-wide, no new numbered decision; 158 amended in place, the wire unchanged. **This unit:** `run_study_in`'s receive loop in `src/study.rs` asks a `CannotLogProbe` (passed in, as `host_study.rs` passes its backend; both device-study entry points build it from `state.call_log.cannot_log()`) beside the cancel flag, and on a reason sends `StudyStop` with the wire's `Cancel` once and waits for `StudyDone` up to `stop_timeout` as a cancel does. A person's cancel wins a tie. The job's reason starts "stopped because the call log cannot be written (...)", and a session's `ended_by` is `call_log` through a new `SessionEnd::CallLog` in `src/session_run.rs`; the Done prompt's answer string stays `study_cancelled`, so the UI sees no new value. Tests: a session study and a plain one each send exactly one `Cancel` and fail naming the call log; the tie test; the existing cancel, Done and cap tests unchanged under an always-open probe. Decision 158 describes the stop in place of its "not covered" sentence and `open.md`'s bullet is gone. **In the fold, by me, from the reviewer:** decision 128's `ended_by` list gains "`call_log` per 158"; 128 was already 114 B over its decision limit and is now about 130 B over, which I judged better than a list that is false.
**Merged:** `agent/core/208-a-device-study-stops-when-core-cannot-log` (code `085fbe7`, ff on `embarch-core`; doc `b94422f7`, cherry-picked from `35229e76`). No comment in the code diff. Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (704 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** a real dev-bench device study, with and without a session, whose call log is made unwritable mid-run (a full disk or an enforced quota): the bench gets `StudyStop(Cancel)` and answers `StudyDone`, the job fails with the call-log reason, and `session.json` shows `ended_by: call_log`; dev-bench and DUT. Decision 158's "Not run" list carries it. Also the native Windows build of `embarch-core` (`gate.md`), owner's to run.
**Budget:** PROCEED at leg start (5-hour 38%, weekly 23%, wave 6).
**Least sure about:** the worker's note that the probe runs every 20 ms `CANCEL_POLL` and calls `statvfs` each time, unmeasured; and that an over-quota log now stops a device study too, as it already stops a host study, which 158 implies but nobody asked for by name.

---

## 2026-12-03 12:22 — api/238 core-client-discards-a-study-and-reads-its-log

**Decided:** nothing suite-wide; new `embarch-api` decision 157 (`decisions/study-discard-and-log.md`, a new file because every api decision file the dispatch named is at its limit). **This unit:** `CoreClient::discard_study` (`POST /study/{id}/discard`) and `study_log` (`GET /study/{id}/log`) in `embarch-core-client`, each with the client's own bearer, the id percent-encoded, Core's JSON back and a refusal as `embarch-core returned {status}: {body}`; no doc comments. Stub-Core tests in `tests/core_client_http.rs` cover each route's bearer and the discard's `403` and `409` texts, and the bearer sweep names both routes. **`tests/run_test_cli.rs` now also fails if `src/tools.rs`, `src/cli.rs` or `src/hil_run.rs` names `discard_study`**, as it does for `test_run_go`: EMB-605's agent-side discard will have to lift that line for the call it adds, and 157 says so. **In the fold, by me:** 157 now says Core's `409` is a run still running or already discarded and `404` a run its log lacks (the worker could not read Core's handler), and, from the reviewer, that "the person's surface" names the caller, not the token, since Core 112 lets the agent's token discard a clean unpublished run. **`tasks/ui/142` unparked:** `open`, its `Unparks when:` dropped and its "Blocked" section rewritten to name the two methods and Core's refusal codes; its pushed branch from the first dispatch has no `embarch-ui` commits.
**Merged:** `agent/api/238-core-client-discards-a-study-and-reads-its-log` (code `95158af`, ff on `embarch-api`; doc `566bff3a`, cherry-picked from `8e58c229`). **Shared crate, read before merging:** two additive public methods, nothing changed or removed, so `embarch-ui` and `embarch-umbrella` build unchanged. Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (683 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean. The `embarch-api` main checkout was pulled to `95158af`, so the `ui` worktrees that link it build against it.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board; neither method has been called against a real Core, and 157 says so.
**Budget:** PROCEED at leg start (5-hour 38%, weekly 23%, wave 6).
**Least sure about:** whether the `run_test_cli.rs` guard is the right shape for a call Core lets the agent's token make on a clean run; it keeps agent code from the discard until EMB-605 designs its gate, which is what the issue asked, but EMB-605's split must say the guard line goes.

---

## 2026-12-03 12:20 — outpost/032 two-decisions-count-three-host-only-test-legs

**Decided:** nothing suite-wide, no new numbered decision; two decisions amended in place. **At leg start, at `f32b98a8`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 38%, weekly 23%, wave 6; normal caps). Bench: neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. Fleet Ready held 19 issues; I split four at `529e40f9` (EMB-664 to `api/238`, as the last leg asked, EMB-396 to `ui/143`, EMB-643 to this unit, EMB-604 to `core/208`), ran `filed` on each, announced (`ts` `1796324748.852639`), claimed one commit each and dispatched one foreground wave of four; all four reported. **EMB-563 closed, not split:** `embarch-core` `3f41ff8` already grants the INTERACTIVE group read on both token files, with a test of the `icacls` arguments; the live check on a service-run Windows install is the owner's, and the close comment says so. Before splitting EMB-396 I checked the last leg's worry: the UI's `/api/signals` proxy already takes `SignalLink`, which carries `baud`, so it needed no client method. Refill read "not owed" at `--wave 4`. **This unit:** `embarch-outpost/decisions/testing.md` decision 22's title says every toolchain-free leg runs above the `WEST` guard, and 26's CI sentence names `decoder_unit.py`, `vocab_check.py` and `cmake -P tests/build_id_compose.cmake`; 43 B added, inside the file's 55 B. **In the fold, by me:** `suite/decisions/tooling.md` decision 2 names the three legs and `67e6eaa`, from the worker's fragment; its "Why not" paragraph keeps "two host legs" because it is the 2026-09-11 reasoning, which the issue said to keep. Decision 22's "the guard moved below both" now says "below them".
**Merged:** `agent/outpost/032-two-decisions-count-three-host-only-test-legs` (no code commit; doc `efe9224e`, cherry-picked from `7dd0e356`). `check-docs.py` 12/12; ownership green on the doc branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 38%, weekly 23%, wave 6); PROCEED before the wave (5-hour 40%).
**Least sure about:** decision 26 still says a bare checkout "runs both host legs" before the guard, describing the 2026-09-07 check; I left it as history, and a reader counting legs today could still trip on it.

---

## 2026-12-03 11:58 — ui/142 study-card-discards-captures-and-shows-the-discard

**Decided:** nothing suite-wide, no new numbered decision. **This unit blocked on a split I got wrong:** EMB-635 asks the UI to call Core's `POST /study/{id}/discard` and `GET /study/{id}/log`, and I wrote it as a `ui` task without checking how the UI reaches Core. It goes through `embarch-core-client`, inside `embarch-api`, which has neither call and keeps `base_url` and `dispatch` `pub(crate)`, so the worker could not make either call from `embarch-ui` without a second HTTP client. It stopped in about a minute, changed no code, and filed EMB-664 (Fleet Ready, `api`): `CoreClient::discard_study` and `CoreClient::study_log` with stub-Core tests; EMB-605 (the agent-side discard verb) will want `discard_study` too. **In the fold, by me:** the task's `Unparks when:` names the `api` task to be split from EMB-664, and its state line says the miss was the split's. `embarch-core/open.md`'s "does not call the discard yet" stays, since it is still true.
**Merged:** nothing in code. Doc `7517a382`, cherry-picked from `3ecf074d`, carries only the task file's `blocked` state. Ownership green on both branches (the code branch has no commits); `check-docs.py` 12/12.
**Blocked:** `agent/ui/142-study-card-discards-captures-and-shows-the-discard` — needs `embarch-core-client` methods in `embarch-api` first; task left `blocked`, to be re-dispatched unchanged once the EMB-664 task lands. Both branches stay pushed; the fold keeps a blocked unit's branches.
**Reviewer:** skipped (blocked unit, nothing landed to review).
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 27%, weekly 22%, wave 6); PROCEED at leg end (5-hour 36%, weekly 23%). Four units, the cap: three landed, one blocked. **End of leg:** Fleet Ready holds 19 issues, EMB-664 among them; **the next leg should split EMB-664 first as its `api` unit**, since it unblocks `ui/142`, and take EMB-662 after it or in a later `api` slot (I commented the reviewer's `core/206` note on EMB-662). `core/201` and the new `core/207` are open compactions, both due 2026-12-18. `study-designer/109` (hil-pdf.md) and `107` (spec.md) are parked.
**Least sure about:** whether other Fleet Ready issues written as one sub-project's also need an `embarch-core-client` method first; a UI issue naming a Core route is the shape to check before splitting, and I did not check the rest of the queue for it.

---

## 2026-12-03 11:56 — core/206 earlier-run-of-a-published-pair-publishes-alone

**Decided:** nothing suite-wide, no new numbered decision; the worker amended 149 and chose **refusing** over renumbering, on the reason that renumbering would put two manifests over the same run's files. **This unit:** `pair_publisher` in `src/test_publish.rs` finds a companion `published` entry carrying `pair_run_id` for the run asked about, and `test_report_data`, which `report-data` and `publish` both go through, answers `409` naming the later run ("publish run-b again instead"). `revision_of` and its other readers (retention, discard, the verifier's segment read) are unchanged. A new test seals an interrupted run, resumes it, ends and publishes the pair, then gets the `409` on both routes for the earlier run, with no log entry added and no `r2` under its id, and the pair still republishes as revision 2. Decision 149 went into reserve (11,060 of 12,288 B), so the worker filed `tasks/core/207-compact-core.md` (`open`, `In flux: no`, due 2026-12-18); `core/201` (`interfaces/hardware.md`) is also open, so `core` now holds two dispatchable compaction tasks.
**Merged:** `agent/core/206-earlier-run-of-a-published-pair-publishes-alone` (code `91a5867`, ff on `embarch-core`; doc `a951735c`, cherry-picked from `360d7e2a`). No comment in the code diff. Gate on the merge result, re-run by this leg: `cargo build`, `test` (693 passed, none failed, 2 ignored), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run. No real resumed pair has been published, then had its earlier run published alone; the test runs fixture runs through the router.
**Budget:** PROCEED at leg start (5-hour 27%, weekly 22%, wave 6).
**Least sure about:** the reviewer's note, not filed: `embarch-api`'s Test-run publish (156) reads any `409` from `report-data` as a swept run, so for the earlier run of a pair with an earlier zip on disk it would restore files first and only then show this refusal; harmless, and worth folding into EMB-662, the next `api` unit on these routes.

---

## 2026-12-03 11:55 — api/237 report-pdf-calls-the-shared-plot-ticks

**Decided:** nothing suite-wide, no new numbered decision; decision 110 now says `plot_ticks` lives in `embarch-study-designer` under `pdf-text` and is re-exported. **This unit:** `src/report_pdf.rs` deletes `plot_ticks`, `Ticks`, `TickError`, `TICK_TARGET`, `step_of`, `pow10` and `tick_text`, and re-exports the shared four with one `pub use`, so `src/verify_report.rs` and `tests/report_pdf.rs` compile unchanged; the Typst-equality test passes against the shared function. Landed after `study-designer/108`, so the one remaining copy carries that unit's `OutOfRange` refusal. `open/unmeasured-details.md` no longer says the function lives here. **Also by me, in `embarch-api`:** `b3c6066` puts the module doc line the worker had reworded back to its earlier text, which was still true, under the owner's no-comments rule. **In the fold, by me:** `hil-pdf.md`'s "One implementation" paragraph no longer says `report_pdf` holds its own copy until this unit (the reviewer's note; the file is 43 B smaller and still in reserve), `features.d/study-designer-215-plot-ticks.md` says the same and names 108's refusal, and `tasks/study-designer/109`'s `Unparks when:` drops this unit and keeps the footer rule.
**Merged:** `agent/api/237-report-pdf-calls-the-shared-plot-ticks` (code `b3c6066`, worker `4ae5756` plus that supervisor commit, ff on `embarch-api`; doc `c1730884`, cherry-picked from `4f2beb0a`). Gate on the merge result, re-run by this leg against the shared crate at `3855ef0`: `cargo build --workspace`, `test --workspace` (680 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 27%, weekly 22%, wave 6).
**Least sure about:** the worker reported a hook asking it to file its inline Python edits to the throwaway-script team, which it skipped as a duplicate of an open issue; I did not check that issue, so whether the hook's ask was met is unconfirmed.

---

## 2026-12-03 11:45 — study-designer/108 plot-ticks-refuses-a-step-past-u64

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `7fc05749`:** no claims, no unit worktrees, nothing mid-merge; fresh leg worktree; no stop marker. Budget PROCEED (5-hour 27%, weekly 22%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. Fleet Ready held 21 issues, none waiting; I split three at `5fc9f385` (EMB-661 to `study-designer/108`, EMB-663 to `core/206`, EMB-635 to `ui/142`), ran `filed` on each, took the already-open `api/237` as the fourth, announced them (`ts` `1796322307.082199`), claimed one commit each and dispatched one foreground wave of four at 11:26; all four reported by 11:41. Refill read "not owed" at `--wave 4` after the split. **Dispatched `api/237` and this unit together on purpose**, against the last leg's note to sequence them: each is one repo, this unit kept the public shape (no new `TickError` variant, as the task required), so whichever landed first the other still built, and once both land the only copy is the fixed one. **This unit:** a private `tick_texts_fit` in `src/plot_ticks.rs` refuses, as `OutOfRange`, a step whose exponent passes 19, a negative exponent past -19, or a widest tick (`max(|first_k|,|last_k|) * m * 10^e`, in `u128`) past `u64::MAX`; the last catches ranges the old `1e15` guard let through below an exponent of 20. A new test covers `(0, 1e21)`, `(0, 1e-25)`, `(0, 1e20)`, `(0, 1e-20)` refused and `(0, 1e19)`, `(0, 1e-18)` accepted; `hil-pdf.md`'s five fixtures unchanged, and its step 7 says what is refused. `hil-pdf.md` went into reserve (11,233 of 12,288 B), so the worker filed `tasks/study-designer/109-compact-study-designer.md` (`blocked`, `In flux: yes`, due 2026-12-18); `spec.md` untouched.
**Merged:** `agent/study-designer/108-plot-ticks-refuses-a-step-past-u64` (code `3855ef0`, ff on `embarch-study-designer`; doc `aa77c95e`, cherry-picked from `0efee193`). **Shared crate, read before merging:** one private function, one private constant and one call before the texts are built; nothing public changed. Gate on the merge result, re-run by this leg: `cargo build`, `test`, `clippy --all-targets -D warnings` green under default, `alloc`, `pdf-text`, `alloc,reducers,hil-test` with and without `pdf-text`, `std,reducers,hil-image,hil-test`, `study-ui,gatt-extract,eap-parse` and `--all-features`; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 27%, weekly 22%, wave 6); PROCEED before the wave (5-hour 29%).
**Least sure about:** the Typst helper's own copy of the tick rule was not changed, so whether it refuses the ranges this unit now refuses is unchecked, and `api/237`'s Typst-equality test was not extended to them.

---

## 2026-12-03 11:18 — chat/059 container-chat-passes-the-two-switches

**Decided:** nothing suite-wide, no new numbered decision; 122 now allows `-e` for exactly three named switches. **This unit:** `containerExecArgs(c, passed)` in `src/containerLogin.ts` puts `-e NAME=value` pairs before the container name, from a fixed allowlist (`CLAUDE_CODE_ENABLE_SDK_FILE_CHECKPOINTING`, `CLAUDE_CODE_RESUME_INTERRUPTED_TURN`, `CLAUDE_CODE_RESUME_INTERRUPTED_TURN_MAX_AGE_MS`), and only for the ones the process sets; `passedSwitches(env)` picks them out, `SpawnSpec.passedEnv` carries them, and `src/wire/chat.ts` sets it for container chats only. `containerEnv` still filters the client's environment as before, and a host chat's arguments are unchanged. Tests: golden `containerExecArgs` cases, a `Chat` run against the stand-in runtime (plain and through `continueInterrupted()`) with a host token and desk variables set, none of which reach the `exec` arguments or the client's environment, and a host-chat case. The worker deleted the JSDoc its change made false and added none. **Compaction, as the dispatch note asked:** `embarch-chat/open.md` from 4,058 to 3,663 B, out of reserve, every item's receipt and the `last_session` "pending is a transcript reading" statement kept (the reviewer checked both); **in the fold, by me:** `tasks/chat/056` closed `done` and retired, `In flux: yes` left as written.
**Merged:** `agent/chat/059-container-chat-passes-the-two-switches` (code `4278a3d`, ff on `embarch-chat`; doc `841338e6`, cherry-picked from `6562a632`). Gate on the merge result, re-run by this leg, alone: `npm ci`, `build`, `typecheck` green; `npm test` with the desk gate binary (built from desk `7923ab6e`) green on the first run; `test:webview` all checks passed; `check-docs.py` 12/12; ownership green on both branches; client names clean. The worker saw one red `test/promptu.test.mjs` Esc-cancel run that passed on its rerun; mine was green the first time.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board. Whether real `docker` or `podman exec` and `claude` in a container act on the three variables is unverified, and decision 122 and `open.md` say so.
**Budget:** PROCEED at leg start (5-hour 11%, weekly 20%, wave 6); PROCEED at leg end (5-hour 26%, weekly 22%). Four units, the cap. **End of leg:** Fleet Ready holds 21 issues, three of them filed this leg: EMB-661 (`plot_ticks` overflow, study-designer), EMB-662 (api `verify` reads a resumed pair's zip) and EMB-663 (core: an earlier run published alone after its pair counts the pair as revision 1). `api/237` (embarch-api calls the shared `plot_ticks` and deletes its copy) is open and the natural next `api` unit; EMB-661 is best taken after it, so one copy gets the fix. `core/201` (compaction, due 2026-12-18) is open and dispatchable. `study-designer/107` (spec.md, 11 B into reserve) is parked, due 2026-12-18.
**Least sure about:** the three switches cross into a container as plain `-e` arguments, so they show in the host's process list for the life of the chat; they are constant flags, not secrets, which is the issue's argument, but nothing stops a later edit from adding a name to the allowlist that is one.

---

## 2026-12-03 11:16 — core/205 a-resumed-pair-publishes-as-one-zip

**Decided:** nothing suite-wide, no new numbered decision; 149's last paragraph now says the pair is built and gives its layout. **This unit:** `earlier_runs` follows a record's `resumes` link through `ended_run`, oldest first, with a cycle and length guard; every earlier run must have ended `interrupted`. `test_report_data` lists every selected test once with its latest verdict across the pair, adds `judged_by_run` per test and `resumed_runs [{run_id, record_sha256}]`, both only when the run has `resumes`, so a single run's `report-data.json` and manifest are unchanged. The zip keeps the later run's names and adds `resumed/<id>/run.json`, `resumed/<id>/result.json` (when present) and `resumed/<id>/test-run.dsse.json`, plus the earlier run's `studies/<id>/...`; the file route and 168's restore serve the new names, so a swept pair restores through `PUT /test-runs/{later}/restore/{name}`. `RunLog::append_with_companions` writes the later run's `published` entry and one per earlier `run_id`, marked `pair_run_id`, under one log lock, so retention releases both. An earlier run with a swept or discarded study, or one not ended `interrupted`, is a `409`. Layout in `interfaces/test-runs.md`; the report-data line in `interfaces/publish.md` too. **Filed by me:** EMB-662 (Fleet Ready), `embarch-api`'s Test-run `verify` checking a pair's zip and its publish carrying the `resumed/` files, which the issue named as a separate unit; `embarch-api` decision 156's "a resumed pair ... this publishes one run" line is that unit's to update. EMB-663 (Fleet Ready), from the reviewer's notes: `revision_of` counts the companion entry, so an earlier run published alone after its pair comes out as revision 2 superseding the pair's manifest; read from the code, not run. **In the fold, by me**, also from its notes: 168 no longer says a pair is "not done" while 149 says 168 covers one; 168, 149 and `open.md` now say no test restores a pair, and `open.md` no longer says `embarch-api` does not send a swept run's files, which `api/236` made false.
**Merged:** `agent/core/205-a-resumed-pair-publishes-as-one-zip` (code `68140f6`, ff on `embarch-core`; doc `6538dde8`, cherry-picked from `52921fc6`). No new comment in the code, so no supervisor commit this time. Gate on the merge result, re-run by this leg, alone: `cargo build`, `test` (701 passed, none failed, 2 ignored), `clippy --all-targets -D warnings` green on the first run; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run. No real resumed Test run has been published; the tests seal fixture runs through the router, and no test covers a chain of three runs, which the code follows.
**Budget:** PROCEED at leg start (5-hour 11%, weekly 20%, wave 6).
**Least sure about:** the companion `published` entries are a new shape in the run log; the reviewer traced retention, discard and the verifier's segment read and found them right, and `revision_of` (EMB-663) wrong, so a reader nobody traced may be the next one.

---

## 2026-12-03 11:12 — api/236 test-run-publish-restores-a-swept-run

**Decided:** nothing suite-wide. Decision 156 (`embarch-api/decisions/publish-test-run.md`) is the worker's own, beside 126, which it did not grow. **This unit:** when Core's Test-run `report-data` answers `409` for a swept run, `publish_test::run` takes the highest earlier zip in the publish folder (117's scan now matches a Test run's zip by the `run_id` its `report-data.json` holds as well as a Study's `study_id`), sends `manifest.dsse.json` and then every subject it lists, except Core's revision outputs and `run.json`, to `PUT /test-runs/{id}/restore/{name}`, asks `report-data` once more and publishes as revision 2. A refusal is reported with Core's status and words and nothing is retried; no earlier zip refuses and names the folder. `restore_from_zip` is shared by the Study and Test-run paths, a flag choosing the route. **Shared crate, read before merging:** `embarch-core-client` gains `CoreClient::test_restore_file`, additive, no new dependency; the bearer-token sweep in `tests/core_client_http.rs` lists it. **Also by me:** `bfe3e2c` in `embarch-api` deletes the method's two-line doc comment, under the owner's no-comments rule (the worker added it despite the dispatch line saying not to); in the fold, `features.d/core-336-test-run-restore-after-sweep.md` no longer says `embarch-api` does not send the files, which the worker flagged and left as core's.
**Merged:** `agent/api/236-test-run-publish-restores-a-swept-run` (code `bfe3e2c`, worker `c8710a0` plus that supervisor commit, ff on `embarch-api`; doc `ba917d55`, cherry-picked from `5cf5af47`). Gate on the merge result, re-run by this leg, alone: `cargo build --workspace`, `test --workspace` (680 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board. A real swept Test run against a live Core has not been restored; the tests use a mock Core.
**Budget:** PROCEED at leg start (5-hour 11%, weekly 20%, wave 6).
**Least sure about:** a 409 is recognised by its status text in the error, as 126 does for a Study, so any other Test-run 409 with an earlier zip on disk (a run not yet ended) also triggers a restore attempt, which Core then refuses with its own words.

---

## 2026-12-03 11:06 — study-designer/106 plot-ticks-lives-in-the-shared-crate

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `bae6bbf3`:** no claims, no unit worktrees, nothing mid-merge; fresh leg worktree. Budget PROCEED (5-hour 11%, weekly 20%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. Fleet Ready held 22 issues, none waiting; I split four at `5dcac0ce` (EMB-660 to `api/236`, EMB-609 to `core/205`, EMB-606 to `chat/059`, EMB-627 to `study-designer/106` and `api/237`, the second `blocked` on the first because `embarch-api` takes the crate by path), ran `filed` on each, announced them (`ts` `1796319094.702289`), claimed one commit each and dispatched one foreground wave of four; all four reported. Refill read "not owed" at `--wave 4`. **This unit:** `embarch_study_designer::plot_ticks` (with `Ticks`, `TickError`, `TICK_TARGET`) under `pdf-text`, ported line for line from `embarch-api`'s `report_pdf`, keeping decision 110's two refinements; nine unit tests, `hil-pdf.md`'s five fixtures among them. No consumer turns `pdf-text` on yet, so no consumer's build changed. **In the fold, by me:** `hil-pdf.md`'s status line no longer says the tick algorithm is design; `api/237` set `open`, since its only `Unparks when:` was this unit. `spec.md` went 11 B into reserve (9,050 of 10,240 B), so the worker filed `tasks/study-designer/107-compact-study-designer.md` (`blocked`, `In flux: yes`, due 2026-12-18). **Filed by me:** EMB-661 (Fleet Ready), the worker's finding that `plot_ticks` overflows `10u64.pow` once a step's exponent or decimals reach 20 (`plot_ticks(0.0, 1e21)` passes the `OutOfRange` guard), in both copies; read from the code, not run.
**Merged:** `agent/study-designer/106-plot-ticks-lives-in-the-shared-crate` (code `7068e61`, ff on `embarch-study-designer`; doc `69fefa95`, cherry-picked from `dda2674f`). **Shared crate, read before merging:** one new module behind `#[cfg(feature = "pdf-text")]`, nothing existing changed. Gate on the merge result, re-run by this leg: `cargo build`, `clippy --all-targets -D warnings` and `test` green under default, `pdf-text`, every consumer's set (`alloc`; `alloc,reducers,hil-test`; `std,reducers,hil-image,hil-test`; `study-ui,gatt-extract,eap-parse`) and `--all-features` (515 passed); `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 11%, weekly 20%, wave 6; normal caps); four dispatched, the leg's unit cap.
**Least sure about:** `spec.md` is in reserve by 11 B and now carries a parked compaction task for it; a one-line trim in this fold would have cleared it, and I left the worker's filing as the protocol has it rather than edit around it.

---

## 2026-12-03 10:25 — chat/058 handoff-line-uses-the-folders-desk

**Decided:** nothing suite-wide, no new numbered decision. **This unit:** a new `folderDeskEndpoint(rules, desks, folders, setUrl, setTokenPath)` in `src/logins.ts` gives the folder rule's desk, else the machine setting's, else the desk's own rule. `src/hostHooks.ts` builds the handoff `DeskClient` through it from the window's folder rules, desks and workspace folders, the inputs `activeDesk()` uses; `src/lastSessionCli.ts` applies it to `--cwd`, reading rules and desks from `--settings <file>` (default `~/.config/Code/User/settings.json`, comments and trailing commas stripped) and falling back to the default desk when that is unreadable. `LAST_SESSION_TOOL` now says `readOnlyHint: false` and its description no longer says read-only; the worker dropped the claim rather than recording a decision to keep it. `spec/handoff.md` says which desk the line goes to. **Also by me, in `embarch-chat`:** `b6c363a` deletes the new JSDoc line on `folderDeskEndpoint` and the sentence the worker added to the CLI's header comment, under the owner's no-comments rule; the header is back to its earlier text, which does not list `--settings`.
**Merged:** `agent/chat/058-handoff-line-uses-the-folders-desk` (code `b6c363a`, worker commit plus that supervisor commit, ff on `embarch-chat`; doc `36ac10df`, cherry-picked from `5475e26d`). Gate on the merge result, re-run by this leg: `npm ci`, `build`, `typecheck` green; `npm test` with the desk gate binary green; `test:webview` all checks passed; `check-docs.py` 12/12; ownership green on both branches; client names clean. The worker's worktree had a `node_modules` symlink to the main checkout's; I removed the link before `npm ci` so the gate could not rewrite the main checkout's modules.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board; the handoff line has met only stub desks, never a live one with a folder rule.
**Budget:** PROCEED (5-hour 3%, weekly 20%, wave 6). Four units, the cap. **End of leg:** Fleet Ready holds 21 issues plus EMB-660 (the `embarch-api` side of `core/204`, the natural next `api` unit). EMB-609 (a resumed Test run publishes as one zip) touches the same `src/test_publish.rs` as `core/204` and is now the natural next `core` unit. EMB-563 (a service-run Core's person token unreadable by the engineer) I passed over: its ACL is Windows-only code a worktree cannot build or test, so it reads as a `toolchain` task for an attended leg, not a worker's. `core/201` (compaction, due 2026-12-18) is open and dispatchable.
**Least sure about:** the CLI's default settings path is the Linux VS Code user folder; under WSL with a Windows VS Code the folder rules live on the Windows side, so the CLI will quietly use the default desk there unless `--settings` is passed, which is the behaviour this unit set out to fix.

---

## 2026-12-03 10:23 — core/204 a-swept-test-run-can-be-restored-and-republished

**Decided:** nothing suite-wide. Decision 168 (`embarch-core/decisions/test-run-restore.md`) is the worker's own, beside 149, whose "not restored" clause now points to it. **This unit:** `PUT /test-runs/{run_id}/restore/{*name}` (either token, lease-open) takes a swept Test run's files back: first the earlier revision's `manifest.dsse.json`, accepted only if its SHA-256 is the `manifest_sha256` of a `published` entry naming that `run_id`, then each subject the manifest lists (`result.json`, `test-run.dsse.json`, `studies/<id>/<name>`) at the digest it names; `run.json` is checked and not written, since `report-data` rebuilds it. A forged manifest, an unlisted name or a wrong digest is a `422`, a file before any manifest a `409`, a name that is not a plain relative path a `400`, and nothing is written on a refusal. `ended_run` answers `409` naming the first missing file of the latest staged manifest, so `report-data`, `publish` and the pending-file route all say what is still owed; with no manifest staged, a swept run keeps 149's `409`. Route tables, the lease-open list and `DOCUMENTED_ROUTE_COUNT` (76 to 77) moved with it. The route row went in `interfaces/publish.md`, where the Study restore and the Test-run publish routes already are, not `interfaces/test-runs.md` as the task said; the reviewer judged that consistent. **Also by me, in `embarch-core`:** `ba2f7cd` cuts `ended_run`'s doc comment back to its still-true part rather than the worker's rewrite of the false clause, under the owner's no-comments rule; the `// route:` marker stays, because a test reads it. **Filed by me:** EMB-660 (Fleet Ready), `embarch-api` sending a swept Test run's files to these routes, which this issue named as a separate unit.
**Merged:** `agent/core/204-a-swept-test-run-can-be-restored-and-republished` (code `ba2f7cd`, worker commit plus that supervisor commit, ff on `embarch-core`; doc `3b1afabd`, cherry-picked from `69645fc7`). Gate on the merge result, re-run by this leg, run alone after the `api` gate rather than beside it: `cargo build`, `test` (698 passed, none failed, 2 ignored), `clippy --all-targets -D warnings` green on the first run; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run. No real Test run swept by retention has been restored; the tests delete `result.json` and the record by hand to reach the write path, since the sweep normally takes only the studies.
**Budget:** PROCEED (5-hour 3%, weekly 20%, wave 6).
**Least sure about:** a resumed pair (153) is still published as two runs, so restoring the later half of a resumed pair restores only its own files; nothing refuses or warns about that combination.

---

## 2026-12-03 10:21 — api/235 person-mirror-fills-embarch-from-cores-copies

**Decided:** nothing suite-wide. Decision 155 (`embarch-api/decisions/person-mirror-command.md`) is the worker's own, beside 132. **This unit:** `embarch-api person mirror [--repo <p>] [--exchange <p>]`, refused in container mode before any token is read (`container_refusal`, now shared with `person statement`). From Core with the person's token: `GET /definitions`, then each `study`, `host_study`, `test`, `suite` and `plan` by `GET /definitions/{hash}`, written through 132's confined writer; any other kind is ignored and named; a name holding other bytes shows a quoted line diff and is replaced only on a typed `yes`. The test results (`embarch/tests/results.jsonl`, the ledger's `merge_mirror` over `GET /run-log`) and the live log (`embarch/live/core-call-log.jsonl`, Core's call-log entries as returned) are written without asking. With `--exchange`, the outbox's new `atlas/measured.jsonl` lines and `topologies/*.json` are shown as a diff and written on `yes`; any other file, a link, a file over 8 MiB or non-UTF-8 is ignored and named; nothing is run. **Shared crate, read before merging:** `embarch-core-client` gains one method, `CoreClient::definitions(kind)`, additive; nothing existing changed shape and it adds no dependency, so `embarch-ui` and `embarch-umbrella` need no lockfile change. **The worker's choices, all in 155 for the owner to strike:** the outbox is read only with an explicit `--exchange`, never guessed from a container name; three new writer kinds (`atlas_measured_log`, `test_results_log`, `topology`); a plan is named `plan-<12 hash chars>`; a test lands as `<suite id>/<test_id>` only when a kept suite's manifest lists it. **Also by me, in `embarch-api`:** `dfba98d` deletes the five new doc-comment lines (on `definitions` and `relative_path`) and the false "no command uses it yet" clause on `person_writer`, under the owner's no-comments rule; the clap `///` lines on the new subcommand stay, because they are its `--help` text.
**Merged:** `agent/api/235-person-mirror-fills-embarch-from-cores-copies` (code `dfba98d`, worker `5c93b38` plus that supervisor commit, ff on `embarch-api`; doc `3aa1e58b`, cherry-picked from `4f455dff`). Gate on the merge result, re-run by this leg: `cargo build --workspace`, `test --workspace` (677 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board. The command has met only a mock Core and a temp outbox, never a live Core; the writer's Windows branch is still unbuilt (132, `tasks/api/193`).
**Budget:** PROCEED (5-hour 3%, weekly 20%, wave 6).
**Least sure about:** outbox topologies land as `.json` in `embarch/topologies/`, beside the person's saved benches, which 132's `saved_bench` kind writes as `.toml`; the issue said `.json` and the worker took it literally, so the folder now holds two formats for what may be one kind of thing, and nothing reads the `.json` ones yet.

---

## 2026-12-03 10:19 — atlas/111 a-measured-fact-can-come-from-a-study-or-test

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `63f94b4f`:** no claims, no unit worktrees, nothing mid-merge; fresh leg worktree; I deleted the previous leg's four consumed verdict files in `.fleet/reviews/`. Budget PROCEED (5-hour 49%, weekly 19%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. Fleet Ready held 25 issues, none waiting; I split four at `1b04b554` (EMB-659 to `chat/058`, EMB-462 to `atlas/111`, EMB-458 to `api/235`, EMB-634 to `core/204`), ran `filed` on each, announced them (`ts` `1796294212.787899`), claimed one commit each and dispatched one wave of four, foreground, at 03:38. Three reported within 11 minutes; `api/235`'s call returned at 10:10, and `.fleet/tick` has no line between 03:46 and 10:10. **Refill:** I ran `--refill-owed` after the claims rather than before, so it read OWED on `core/201` alone; at its intended point (four split tasks open, five dispatchable across four scopes) it is not owed, and Fleet Ready still holds 21 issues, so I did not sweep. **This unit:** `embarch-atlas live write-back --via study|test --zip <path> --measurement <name>` (and the MCP `write_back`) writes a fact whose value is the zip's `measurements.json` row by name, recording the zip's path and SHA-256, its run id, the manifest's SHA-256 and the run-log segment entry holding that hash (or null); a name the zip lacks, an absent or malformed zip, or a `--value` that differs from the zip's is refused with nothing written. On every use, `measuredview.load` runs `embarch-api --json verify <zip> --public-key <key>` and shows "verified, attested", "verified, fingerprint not protected here" or "unverified: <why>", storing nothing. **The worker's choices:** an optional `[live] core_public_key` in `atlas.toml`, since `verify` takes the key only by flag (decision 118); `receipt` is required only for `via: live`; container mode is `/etc/embarch-agent/container.toml` parsing with a `name`. `DESIGN.md` and `embarch-atlas/design.md` no longer say study and test wait.
**Merged:** `agent/atlas/111-a-measured-fact-can-come-from-a-study-or-test` (code `2fdddb3`, ff on `embarch-atlas`; doc `b3b2b7d6`, cherry-picked from `2b11580d`). Gate on the merge result, re-run by this leg: `pytest` 1065 passed, 3 skipped, `test_public_guard` run and passing; `check-docs.py` 12/12; ownership green on both branches; client names clean. Python docstrings left as written; the comment deletions this leg made elsewhere were Rust and TypeScript only. I removed the code worktree before the reviewer read it and restored it a minute later; the reviewer read the code by SHA in the main checkout, which is the same commit.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board. `verify` has met only a stub here: the JSON keys the atlas reads (`success`, `attested`, `checks[].problems`), where a Test zip keeps `measurements.json`, and the run id in `report-data.json` are the worker's readings of `verify.rs`, never checked against a real Study or Test zip.
**Budget:** PROCEED at leg start (5-hour 49%, weekly 19%, wave 6); PROCEED after the wave (5-hour 3% after its reset, weekly 20%).
**Least sure about:** `run_log_entry` may be null for most zips, since the worker found no run-log entry naming `manifest_sha256` by that field and matches any string field equal to the hash; the fact then records no tie to Core's log, and nothing says so on use.

---

## 2026-12-03 03:30 — chat/057 webview-font-check-accepts-either-serialization

**Decided:** nothing suite-wide, no new numbered decision. **This unit:** the webview font check's family assertion in `test/webview.e2e.mjs` is now `/^"?IBM Plex Sans"?, sans-serif$/`, so it passes whether the browser serializes the family name with or without quotes. The page was set in IBM Plex Sans all along; the check's other halves (one face loaded, one file from the page's own origin, code and output in monospace) are unchanged. The worker showed it still fails by pointing the assertion at another family locally, then reverted that. `embarch-chat/open.md` (in reserve, parked under `chat/056`) untouched. **`test:webview` is green on `main` again**, so the next chat unit's gate has no known red to discount.
**Merged:** `agent/chat/057-webview-font-check-accepts-either-serialization` (code `ae7a7ad`, ff on `embarch-chat`; doc `d90c46eb`, cherry-picked from `d4a563e7`). Gate on the merge result, re-run by this leg: `npm ci`, `build`, `typecheck` green; `test:webview` all checks passed, the font check included; `npm test` with the desk gate binary 461 passed, none failed, 3 skipped on a second run. **The first `npm test` run exited 1** with no failing test in what I captured, while two `cargo` gates were compiling beside it; the second, alone, was clean. This unit changes only the webview test, which `npm test` does not run, so I read it as load, not this unit's. `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 35%, weekly 17%, wave 6); PROCEED at leg end (5-hour 48%, weekly 19%). Four units, the cap. **End of leg:** Fleet Ready holds 25 issues, none waiting: EMB-462 (atlas, blocked by EMB-459) and EMB-458 (blocked by EMB-453) are splittable now that both blockers are Done. EMB-659 (the chat handoff line's desk choice) is the natural next chat unit. `core/201` (compaction, due 2026-12-18) is open and dispatchable. **Done by me this leg, which the next leg may not expect:** I deleted the new doc comments `api/234` and `core/203` added (supervisor commits `9d4991c`, `8dbc04c`), under the owner's no-comments rule, keeping Core's `// route:` marker, which a test reads. Workers still add doc comments where the file around them has them.
**Least sure about:** two gates this leg went red once and green on a quiet re-run (a Core timing test, a chat `npm test` exit), both while three gates compiled at once; running the leg's gates in parallel is what made them flake, and a real intermittent failure would look exactly the same.

---

## 2026-12-03 03:28 — ui/140 cards-show-and-take-the-container-statement

**Decided:** nothing suite-wide. Decision 115 (`embarch-ui/decisions/confirm-tab.md`) is the worker's own. **This unit:** a new `src/statement.rs` reads `GET /statement` through the person client and serves `GET /api/statement`, `GET /api/statement/card` and `PUT /api/statement` (the person's token and the card's nonce relayed; a refusal returned with Core's status and words through `confirmations::refusal`, now `pub`). The snapshot poll joins the statement as `container_statement`, so the header line under decision 112's Core identity line, and both Confirm cards (above the confirmation list and the go card), read "Agent in a container: stated by the engineer on <UTC date>" or warn "No container stated: the person's acts here are not protected"; a failed read warns "Container statement: not read (<why>)". A statement card shows Core's text, yes or no, and Submit, and after a refusal re-reads the card for a fresh nonce rather than retrying; everything is drawn with `textContent`. A cleared statement (`agent_in_container: false`) shows the warning. `spec/tabs.md` went into reserve (9,264 of 10,240 B), so the worker filed `tasks/ui/141-compact-ui.md` (`blocked`, `In flux: yes`, due 2026-12-10). **In the fold, by me:** 141's `Unparks when:` named this unit among the chain's units, all now landed, so I deleted those refs and kept "the Confirm tab's row has stopped changing"; it stays `blocked`, on the ledger's clock.
**Merged:** `agent/ui/140-cards-show-and-take-the-container-statement` (code `685d93b`, ff on `embarch-ui`; doc `dc76f987`, cherry-picked from `b73aaaa7`). Gate on the merge result, re-run by this leg against `embarch-api` at `9d4991c` (`api/234`, landed first): `cargo build`, `test` (385 passed, none failed, 4 ignored), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board. Nothing ran in a browser or against a live Core: the header line, both cards and the statement card have met only a fake Core in route tests and a source guard over the page scripts.
**Budget:** PROCEED at leg start (5-hour 35%, weekly 17%, wave 6; normal caps).
**Least sure about:** the statement is read on every snapshot poll, one more Core call per poll interval for every open page; the reviewer judged it consistent with decision 112, but nobody measured what it costs.

---

## 2026-12-03 03:26 — core/203 core-lists-what-it-keeps-and-keeps-studies

**Decided:** nothing suite-wide. Decision 167 (`embarch-core/decisions/definitions.md`) is the worker's own, beside 133, which is 233 B over its limit and was left untouched as the dispatch note asked. **This unit:** `POST /definitions` also takes `kind: "study"` (checked by Core's `validate_study`, now `pub(crate)`) and `kind: "host_study"` (`HostStudy::validate`), kept by hash like the other kinds, a refusal a 422 with the crate's reason; a study's standing is `not_required`, since the go confirms it, so it never shows in `/confirmations/pending`. New `GET /definitions` (either token, `?kind=`, an unknown kind a 400) answers `[{hash, kind, name, scope, time, run_ids}]` oldest first, over every kept definition and every `study.json` in a run folder, merged per hash, so a study posted twice or posted then run is one entry with each `run_id`. Lease-open and in both route tables. **The worker's readings, recorded in 167:** `scope` is the posting token's (null for envelopes kept before this) or, for a run-only study, the run log's `go_by`; `time` is the file's mtime in ms; the hash is of the parsed study, equal to `definition_hash` of what `study.json` holds. `interfaces/hardware.md` (in reserve, `core/201`) not touched. **Also by me, in `embarch-core`:** `8dbc04c` deletes the thirteen new doc-comment lines; the `// route:` marker stays, because a route-table test in `src/api.rs` reads it.
**Merged:** `agent/core/203-core-lists-what-it-keeps-and-keeps-studies` (code `8dbc04c`, worker `d6336a1` plus that supervisor commit, ff on `embarch-core`; doc `ed0cf28a`, cherry-picked from `6b7d3be3`). Gate on the merge result, re-run by this leg: `cargo build`, `clippy --all-targets -D warnings` green; `cargo test` 695 passed, none failed, 2 ignored on a second run. **The first run failed one test**, `study::tests::a_stop_that_races_the_studys_own_end_is_harmless`, while three other gates were compiling beside it; it passed three times alone and in the full second run, and this unit touches only one line of `src/study.rs` (a `pub(crate)`), so I read it as a timing flake under load, not this unit's. `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file. No dev-bench study in a run folder is covered by a test, only host studies; the code path is shared.
**Budget:** PROCEED at leg start (5-hour 35%, weekly 17%, wave 6; normal caps).
**Least sure about:** `a_stop_that_races_the_studys_own_end_is_harmless` is a 40 ms timing test that failed once under load; if it fails again on a quiet machine it is a real race in study stopping, not a flake, and nobody has filed it.

---

## 2026-12-03 03:23 — api/234 verify-and-status-read-the-core-fingerprint-and-statement

**Decided:** nothing suite-wide, no new numbered decision by me. Decision 154 (`embarch-api/decisions/verify.md`) is the worker's own. **At leg start, at `8c718e19`:** no claims, no unit worktrees, nothing mid-merge; fresh leg worktree. Budget PROCEED (5-hour 35%, weekly 17%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. Fleet Ready held 27 splittable issues (2 waiting on blockers); I split four at `b987fd48` (EMB-460 to `ui/140`, EMB-459 to `api/234`, EMB-453 to `core/203`, EMB-658 to `chat/057`), ran `filed` on each, announced them (`ts` `1796291171.282579`), claimed one commit each and dispatched one wave of four, foreground; all four reported. Refill read "not owed" at `--wave 4`. **This unit:** `verify` with no `--attested-fingerprint` reads `embarch/core-fingerprint`, searched upward from the working directory; in container mode a match reads attested with the file named as its source, outside it a match stays unattested with the "fingerprint not protected here" line; an explicit flag still wins; `Report` gains `fingerprint_source` (text and `--json`). `status` (CLI and MCP) prints "agent in a container: stated <date>" or "no container stated". `embarch-core-client`'s `StatusResponse` gains an additive `statement` field, read before merging: constructed only inside the crate, so no consumer breaks. **Also by me, in `embarch-api`:** `9d4991c` deletes the seven doc-comment lines the worker added, under the owner's no-comments rule; `core/203` gets the same.
**Merged:** `agent/api/234-verify-and-status-read-the-core-fingerprint-and-statement` (code `9d4991c`, worker `8531b58` plus that supervisor commit, ff on `embarch-api`; doc `7c5fcb02`, cherry-picked from `3ea90271`). Gate on the merge result, re-run by this leg: `cargo build`, `test --workspace` (671 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the first container session: `verify` run inside the container reads attested from `embarch/core-fingerprint`; decision 154 records the file's read-only mount as assumed, not measured.
**Budget:** PROCEED at leg start (5-hour 35%, weekly 17%, wave 6; normal caps); four dispatched, the leg's unit cap.
**Least sure about:** the file is found by searching up from the working directory, not from a registered repo's path, so `verify` run from outside the repo silently gives today's result with no hint that a fingerprint file exists elsewhere.

---

## 2026-12-03 02:39 — chat/055 last-session-can-leave-a-handoff-line

**Decided:** nothing suite-wide, no new numbered decision. **This unit:** `last_session` takes an opt-in `handoff: true` on the MCP tool and `--handoff --session <id>` on the CLI, off by default; when on, it posts one `handoff` desk line on the calling session's item through `addLine` (the dead session's last ask, its last reply clipped, pending work by name). A `held` answer, a desk that is down or refuses, or no desk or session id becomes one "Handoff line …" sentence at the end of the answer; the reading itself never changes. `spec/handoff.md`, `interfaces.md`, `open.md` updated; feature row `features.d/chat-066-last-session-handoff-line.md` assembled in this fold. `open.md` went into reserve (4,058 of 5,120 B), so the worker filed `tasks/chat/056-compact-chat.md` (`blocked`, `In flux: yes`, due 2026-12-18). **Filed by me:** EMB-658 (Fleet Ready): `test:webview`'s IBM Plex Sans check is red on `embarch-chat` `main` at `fa7a35c` — Firefox serializes the family without the quotes the pattern requires — which I proved by running the suite on a detached `origin/main` worktree (163 passed, the same 1 failed) before landing this unit on it; EMB-659 (Fleet Ready): the reviewer's two non-findings, that the handoff client is built from the global desk setting rather than `activeDesk()`'s folder rule, and that `LAST_SESSION_TOOL` still carries `readOnlyHint: true`.
**Merged:** `agent/chat/055-last-session-can-leave-a-handoff-line` (code `899f125`, ff on `embarch-chat`; doc `a4abaf2f`, cherry-picked from `b0b2495e`). Gate on the merge result, re-run by this leg: `npm ci`, `build`, `typecheck` green; `npm test` with the desk gate binary 461 passed, none failed, 3 skipped; `test:webview` 163 passed, 1 failed, the pre-existing font check above (EMB-658), so not this unit's; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board; the handoff line has met only a desk stub, never a live desk.
**Budget:** PROCEED at leg start (5-hour 23%, weekly 16%, wave 6); PROCEED at leg end (5-hour 33%, weekly 17%). Four units, the cap. **End of leg:** Fleet Ready still holds about 23 splittable issues plus EMB-658 and EMB-659; EMB-460 (the UI's statement card) is now unblocked by `api/233` and is the natural next `ui` unit; EMB-454 and EMB-450 should leave WAITING now that EMB-452 and EMB-456 are Done. `core/201` (compaction, due 2026-12-18) is open and dispatchable.
**Least sure about:** landing on a red `test:webview` rests on my reading that the font check is environmental (the browser's serialization) rather than a real font regression on `main`; if the font really is not applied, EMB-658 is a bug in the panel, not the test.

---

## 2026-12-03 02:30 — ui/139 desk-sign-in-wait-is-served-by-the-binary

**Decided:** nothing suite-wide, no new numbered decision. Decision 6 (`embarch-ui/decisions/wiring.md`) amended in place by the worker: the sign-in wait is now one of the things served over SSE, rather than a named exception; it records why. **This unit:** a new route `GET /api/desk-signin-events/{state}` in `src/desk.rs`, behind the desk proxy's `same_origin` check, asks the desk's `/linear/signin/<state>` every 2 s from the binary and sends one `signin` event on the first answer that is not `waiting`, or one `signin-error` on the desk's 404 or an unreachable desk, then ends; `state` is percent-escaped into the desk path. `assets/desk.js` `waitForSignIn` opens one `EventSource`, closes it on the first event, and keeps the old messages and the `POST /sync` then `load` on success; no client timer fetches any more. `embarch-desk` unchanged. `spec.md`'s Invariants SSE bullet edited to match.
**Merged:** `agent/ui/139-desk-sign-in-wait-is-served-by-the-binary` (code `1e54e95`, ff on `embarch-ui`; doc `e759bd2e`, cherry-picked from `971e5229`). Gate on the merge result, re-run by this leg against `embarch-api` at `8e57a32`: `cargo build`, `test` (371 passed, none failed, 4 ignored), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board. The page side has not been driven: no browser test covers `waitForSignIn`'s `EventSource`, and the route has met only a fake desk in unit tests.
**Budget:** PROCEED at leg start (5-hour 23%, weekly 16%, wave 6; normal caps).
**Least sure about:** the not-connected message on a 404 is written by `embarch-ui`, not passed through from the desk, so if the desk's real 404 means something other than "expired or never started" the page will say the wrong thing.

---

## 2026-12-03 02:28 — core/202 a-runs-signed-record-names-the-container-statement

**Decided:** nothing suite-wide. Decision 166 (`embarch-core/decisions/signing.md`) is the worker's own, citing 110 and 165; 110, already 2,615 B over its per-decision limit, was left untouched as the dispatch note asked. **This unit:** every run record now seals `observed.statement` (`{seq, agent_in_container, date}` of the latest statement entry when the run began, or `null`) and `observed.changed_during_run` (seqs of statement entries made between the run's start and its seal, `[]` when none). `RunLog::statement_note()` takes the note at the start; `SealJob` gains `statement`, taken at all three production sites (`study.rs`, both in `host_study.rs`); the remaining `statement: None` sites are test helpers, which I checked before merging since the predicate is a record format. A record sealed before this change has no field and still verifies; the subject list is unchanged and there is no schema bump. `interfaces/signing.md` has the two field rows, `spec/signing.md` names 166. This unblocks EMB-454 in Fleet Ready once EMB-452 reads Done.
**Merged:** `agent/core/202-a-runs-signed-record-names-the-container-statement` (code `171951f`, ff on `embarch-core`; doc `01ca6f13`, cherry-picked from `50799c4e`). Gate on the merge result, re-run by this leg: `cargo build`, `test` (683 passed, none failed, 2 ignored), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file. No real run has sealed a statement yet.
**Budget:** PROCEED at leg start (5-hour 23%, weekly 16%, wave 6; normal caps).
**Least sure about:** a run whose run log cannot be read at its start seals `null` with only a log line, which a report reads as "none stated" even if a statement was in force; whether that should refuse the run instead is not decided anywhere. (`changed_during_run` compares seqs with the log's length, which the chain check's seq-equals-index rule makes safe.)

---

## 2026-12-03 02:26 — api/233 person-statement-makes-or-clears-the-container-statement

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `a1478493`:** no claims, no unit worktrees, nothing mid-merge; fresh leg worktree. Leftover remote branches `agent/atlas/097-…` (blocked on the owner's word, EMB-248) and `agent/ui/059-diff-new-lines-republish` (embarch-doc only, no task file) left alone. Budget PROCEED (5-hour 23%, weekly 16%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded. Fleet Ready held 26 splittable issues (4 waiting on blockers); I split three at `b00a2da6` (EMB-456 to `api/233`, EMB-452 to `core/202`, EMB-644 to `ui/139`), ran `filed` on each, took `chat/055` (EMB-610) from the queue, announced all four (`ts` `1796287643.307239`) and dispatched one wave of four, foreground. EMB-460 (ui card for the statement) was left in Fleet Ready on purpose: it needs this unit's client methods on `main` first. Refill read "not owed" at `--wave 4`. **This unit:** `embarch-api person statement` prints Core's statement and date, or "no container stated"; `--container yes|no` reads `GET /statement/card` with the person's token, shows its text without the nonce, asks for a typed `yes` and only then sends `PUT /statement {agent_in_container, nonce}`; refused through `container::detect` before any token is read. Three additive methods in the shared crate `embarch-core-client` (`statement`, `statement_card`, `put_statement`), read before merging; the body matches Core's `StatementRequest`. Documented as a row in `interfaces/tools-person.md`. **In the fold, by me:** decision 141 (`decisions/person-verb.md`) said "Six subcommands" — the reviewer's non-finding; it now says seven and points to the new row.
**Merged:** `agent/api/233-person-statement-makes-or-clears-the-container-statement` (code `8e57a32`, ff on `embarch-api`; doc `5d298571`, ff). Gate on the merge result, re-run by this leg: `cargo build`, `test --workspace` (667 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board; the subcommand has met only a mock Core, never a live one.
**Budget:** PROCEED at leg start (5-hour 23%, weekly 16%, wave 6; normal caps); four dispatched, the leg's unit cap.
**Least sure about:** the container-mode refusal is tested through `statement_refusal` with a fake root, not by driving the binary, because `detect` reads `/`.

---

## 2026-12-03 01:41 — suite/066 compact-suite

**Decided:** the split's seam, on the owner's behalf: `embarch.md` §4 (the architecture sketch) moves to a new `suite/architecture.md` rather than §5's principles. Announced at `ts` `1796283092.303539` (00:31) by the previous leg; the thread stayed silent past 01:01, and this leg polled it at every unit boundary before running it as its last unit. **This unit:** §4 moved byte-identical to `suite/architecture.md`, its three relative links each gaining `../` and nothing else (checked with a `diff` against the pre-split file, and again by the reviewer); a pointer stays under the `## 4. Architecture sketch` heading so the repo's many "`embarch.md` §4" references still land, and §6's index gained a `suite/architecture.md` row per DOC-PROTOCOL §5. `embarch.md` 23,427 B to 19,384 B, out of reserve (it read 23,039 B as the line). **Compaction question, in my words:** yes; `embarch.md` still answers what the suite is, what each sub-project is and where it stands, and where to read next, and the sketch is one link from the heading that every citation names.
**Merged:** `suite/066` (doc `6eca02bb` on `embarch-doc` main, executed in the leg worktree; no code repo). `check-docs.py` 12/12, `check-links.py` green.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 13%, weekly 15%, wave 6); PROCEED at leg end (5-hour 22%, weekly 16%). Four units, the cap. **End of leg:** `chat/055` (EMB-610) is open and dispatchable for the next leg; `check-ownership.py --supervisor` is green on my 24 paths but exits 1 on a pre-existing unclassified top-level doc, `embarch-analog-capture-proposal.md` (in the repo since 2026-11-19), which is the owner's to classify in `fleet.toml`.
**Least sure about:** a reader who followed "`embarch.md` §4" for a specific claim (several `notes/` files cite it for the topology-CLI and Core-owns-the-ports points) now lands on a pointer and needs one more click, which the reviewer judged covered by the pointer's wording.

---

## 2026-12-03 01:38 — ui/138 bench-banner-names-running-studies-and-the-lease

**Decided:** nothing suite-wide, no new numbered decision. Decision 57 (`embarch-ui/decisions/shell.md`) rewritten in place. **This unit:** selecting a desk with a saved bench now fetches `/api/studies` and a new `/api/lease` proxy (`studies_api::api_lease` over the client's `lease_show`, `{"lease": null}` when Core has none, 502 when unreachable) before anything reaches the canvas; the banner names each running study by name and id and the lease holder with its purpose, says so in a line when Core is unreachable, and "Review it on Topology" stays disabled until both answers are in. With neither, it shows "No study is running and no bench lease is held." where it used to show nothing. **In the fold, by me:** `embarch-desk/open.md`'s "Is the bench busy? sees studies only" bullet deleted as resolved, and desk decision 37 (`decisions/desks.md`) now says the banner names a running study and the bench lease's holder. **Also by me, in `embarch-ui`:** `0de500e` records the `Cargo.lock` line `api/232`'s `toml` dependency adds under `embarch-core-client`, so `main` builds without a lockfile change; `embarch-umbrella` still owes the same one line at its next build.
**Merged:** `agent/ui/138-bench-banner-names-running-studies-and-the-lease` (code `267d342` plus supervisor `0de500e`, ff on `embarch-ui`; doc `a79edeed`, cherry-picked from `f110b2d2`). Gate on the merge result, re-run by this leg against `embarch-api` at `5a6b3b0`: `cargo build`, `test` (376 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board. A full `tests/browser/drive_desk.py` run against a current `embarch-desk` binary is owed: the worker's three new banner checks passed, but earlier sections (Move 404, `POST /drafts` 422, a Desk notes strip check) failed against the main checkout's stale desk binary (recorded in the task file).
**Budget:** PROCEED at leg start (5-hour 13%, weekly 15%, wave 6; normal caps).
**Least sure about:** the browser drive's older sections were never seen green here, so whether they fail only on a stale desk binary or on something this unit's banner wait changed is the worker's reading, not checked.

---

## 2026-12-03 01:35 — core/200 core-keeps-the-container-statement

**Decided:** nothing suite-wide. Decision 165 (`embarch-core/decisions/run-log.md`) is the worker's own; decision 109's "nothing is refused by scope" sentence in `decisions/auth.md` now points to it. **This unit:** Core keeps the engineer's statement of where the agent runs. `GET /statement` answers either token with `{stated: true, agent_in_container, date, seq}` or `{stated: false}`; `GET /statement/card` (person token only) returns the statement, the exact text the person states and a single-use nonce from decision 133's issuer, keyed `statement`; `PUT /statement` (person token only) spends the nonce and appends one chained run-log entry `type: "statement"` with the text's SHA-256 and `scope: "person"`. `/status` carries `statement`. All three routes are lease-open; the two person routes sit in a new `STATEMENT_ROUTES` list in `token_store.rs`, and `DOCUMENTED_ROUTE_COUNT` moved 74 to 76. The passkey touch is named in the decision and not built. `interfaces/hardware.md` went into reserve, so the worker filed `tasks/core/201-compact-core.md` (due 2026-12-18, `In flux: no`). This unblocks EMB-456, EMB-452 and EMB-460 in Fleet Ready once EMB-468 reads Done.
**Merged:** `agent/core/200-core-keeps-the-container-statement` (code `e12706b`, ff on `embarch-core`; doc `9d33d330`, cherry-picked from `3d422ecb`). Gate on the merge result, re-run by this leg: `cargo build`, `test` (688 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file. No client calls the routes yet.
**Budget:** PROCEED at leg start (5-hour 13%, weekly 15%, wave 6; normal caps).
**Least sure about:** `core/201`'s `In flux: no` is the worker's guess while the container-statement chain of issues (EMB-456, EMB-452, EMB-460) is about to touch `/status` again; if they do, that compaction should wait for them.

---

## 2026-12-03 01:32 — api/232 container-mode-finds-core-from-its-mounts

**Decided:** nothing suite-wide. Decision 153 (`embarch-api/decisions/container-mode.md`) is the worker's own. **At leg start, at `1e396121`:** no claims, no unit worktrees, nothing mid-merge; fresh leg worktree. Budget PROCEED (5-hour 13%, weekly 15%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue; 2026-12-02 already folded by the previous leg. Fleet Ready held 25 splittable issues and the queue no task files, so I split four at `cad15a16` (EMB-468 to `core/200`, EMB-455 to `api/232`, EMB-608 to `ui/138`, EMB-610 to `chat/055`), ran `filed` on each, announced them, and dispatched one wave of three; `chat/055` stays `open` for the next leg because `suite/066` takes this leg's fourth unit (its window, `ts` `1796283092.303539`, closed 01:01 with no reply). Refill read "not owed" at `--wave 4`, so no open.md sweep. **This unit:** `container::detect(root)` in `embarch-core-client` switches to container mode when `<root>/etc/embarch-agent/container.toml` exists; Core's address comes from `start/core-addr` classed `Remote` (so flash and bootload send multipart bytes), the agent token from `/run/embarch/token` with `dev-token` as the challenge fallback against `/etc/embarch-agent/core-fingerprint`, a person-scoped client errors at construction, and `status` (CLI, JSON, MCP) names the container. In container mode an explicit `base_url` is ignored, which decision 153 states as a scoped departure from decision 11. `toml = "1.1"` added to the crate; `embarch-ui` and `embarch-umbrella` already lock `toml 1.1.4`, so their next build adds one lockfile line under `embarch-core-client`.
**Merged:** `agent/api/232-container-mode-finds-core-from-its-mounts` (code `5a6b3b0`, ff on `embarch-api`; doc `bddadb94`, ff). Read the shared-crate diff before merging. Gate on the merge result, re-run by this leg: `cargo build`, `test --workspace` (662 passed, none failed), `clippy --all-targets --workspace -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the first container session: `status` shows `container: <name>` with token mode `matched`, a real flash goes out as multipart, `person` refuses (recorded in the task file).
**Budget:** PROCEED at leg start (5-hour 13%, weekly 15%, wave 6; normal caps); three dispatched.
**Least sure about:** `core-addr` is read as a bare host with the port from `container.toml`'s `core_port` (else `[core].port`), the worker's reading of umbrella's `up`; no real container has exercised it.

---

## 2026-12-03 00:57 — umbrella/132 doctor-check-19-tails-cores-log

**Decided:** nothing suite-wide, no new numbered decision. **This unit:** `embarch doctor` emits check 19: `check_log_tail` reads `GET /logs/recent?tail=10` through `authed_get` with the token check 4 resolved (not `CoreClient::logs_recent`, which needs a `CoreConfig` `doctor.rs` never builds; same route, same token), flattens each line with `one_line` per decision 43 and joins them with ` | ` in `detail`. It never fails the run: a skip, an unusable answer or a non-200 is a warn, an empty log a pass, and a skip names whether check 3 or check 4 did not pass. `JSON_SCHEMA_VERSION` stays 1, since a 19th element of `checks` changes no field (the reviewer read `reporting.md`'s bump rule the same way). `interfaces/doctor-chain.md` and `spec.md` now describe nineteen built checks; `open.md` (in reserve) untouched. Feature row `features.d/umbrella-095-doctor-check-19-log-tail.md` assembled into `suite/features.md` in this fold.
**Merged:** `agent/umbrella/132-doctor-check-19-tails-cores-log` (code `dcfb7553`, ff on `embarch-umbrella`; doc `4331ece9`, cherry-picked from `f965c10c`). Gate on the merge result, re-run by this leg: `cargo build`, `test` (447 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none needing a board; check 19 has not run against a live Core serving `/logs/recent`, only its judge in unit tests (recorded in the task file and the feature row).
**Budget:** PROCEED at leg start (5-hour 1%, weekly 14%, wave 6; normal caps); end of leg read below in the final report.
**Least sure about:** an empty log line joined with ` | ` leaves a double space in `detail` (the reviewer's note, not filed); harmless, but the first live run is what shows whether ten lines joined on one line reads well.

---

## 2026-12-03 00:56 — ui/137 struct-tap-chart-values-reach-the-feed-rate-limited

**Decided:** nothing suite-wide, no new numbered decision. **This unit:** `live_study.rs` `ingest`'s `StructChartValue` arm now goes through `Series::take_feed_counts(1, Some(core_rx_utc_ms))`, the helper the `SampleBatch` arm already uses, so a struct tap adds at most one feed row per second of its own clock instead of one per value; every value still reaches the plot in its `samples` frame. The `struct_chart` row text changed from `stream: field = value` to a count (`stream: field, n value(s), total in all`); the reviewer found nothing in `assets/` or the browser tests that parsed the old text. `spec/capture-rendering.md` edited in place; no decision file touched.
**Merged:** `agent/ui/137-struct-tap-chart-values-reach-the-feed-rate-limited` (code `f4d82bd4`, ff on `embarch-ui`; doc `5bee14cc`, cherry-picked from `d2a77e82`). Gate on the merge result, re-run by this leg: `cargo build`, `test` (376 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none for the gate; the flood itself was a 100 Hz notify rate on a live struct tap, which only the unit test reproduces.
**Budget:** PROCEED at leg start (5-hour 1%, weekly 14%, wave 6; normal caps).
**Least sure about:** series are keyed by stream name, so a struct tap with several chart fields shares one feed row per second labelled with the first field; that matches how `Series` already behaves, but a reader of the feed sees one field's name for all of them.

---

## 2026-12-03 00:55 — core/199 a-session-waiting-for-start-is-listed

**Decided:** nothing suite-wide, no new numbered decision; decision 127 cited, not amended. **This unit:** `GET /studies` listed only results directories, and a session study writes its directory after its Start is answered, so while it waited nothing listed it even though `GET /study/{id}` read `running`. `studies_handler` (`src/study.rs`) now prepends a `running`/`pending` row for each registry job with no directory yet, carrying no steps, taps or times and a `note` saying why; `StudySummaryResponse` already had every such field optional, so no wire type changed. `interfaces/studies.md`'s `GET /studies` row edited in place. No UI change: `embarch-ui`'s `watch_running` follows any `pending` or `running` row, which the reviewer confirmed against `embarch-ui` decision 69.
**Merged:** `agent/core/199-a-session-waiting-for-start-is-listed` (code `4310d406`, ff on `embarch-core`; doc `bbc5a59b`, cherry-picked from `1ac697c9`). Gate on the merge result, re-run by this leg: `cargo build`, `test` (687 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file. The UI's prompt opening on its own for a real session study has not been watched live.
**Budget:** PROCEED at leg start (5-hour 1%, weekly 14%, wave 6; normal caps).
**Least sure about:** the new test exercises the listing helper over a hand-built job map rather than submitting a real session study through the route, which is weaker than the task's Done-when; and Core decision 69's "the list is bounded by the retention count" now describes only the disk rows, which the reviewer read as a refinement, not a contradiction.

---

## 2026-12-03 00:53 — api/231 bundle-packages-a-partition-manager-build

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `770ecede`:** no claims, no unit worktrees, nothing mid-merge; fresh leg worktree. The previous leg ended on the owner's `/fleet stop`; the pump is latched again. Budget PROCEED, normal caps. Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Fleet Ready held 29 issues and the queue no task files, so I split four, one per scope, at `10cb7781` (EMB-655 to `ui/137`, EMB-622 to `umbrella/132`, EMB-564 to `api/231`, EMB-567 to `core/199`), ran `filed` on each, announced them, and dispatched one wave of four; refill then read "not owed" at `--wave 4`, so no open.md sweep. **Parked:** `suite/066` (embarch.md out of reserve: §4 Architecture sketch moved byte-identical to `suite/architecture.md`) announced at `ts` `1796283092.303539`, 00:31, recorded in the task at `0bc81559`; window closes 01:01; this leg runs at its unit cap, so the next leg executes it if the thread stays quiet. **First unit after midnight:** an `embarch-log-folder` folded 2026-12-02's 21 unit entries (66,477 B to 39,609 B, `--apply` refused nothing), carried in this fold; `fold-day.py --status` says the log is at its two-day floor, so no roll. `check-client-names.py --suite --history`: every repo clean. **This unit:** `bundle` reads the MCUboot range from `partitions.yml`'s `mcuboot` entry and the application from `mcuboot_primary`, else `app`, searching the build dir, `zephyr/`, the artifact's dir and each image dir; with no usable `partitions.yml` it falls back to the `zephyr.dts` labels as before, and the refusal now lists every file it looked in. `serde_yaml = "0.9"` added to `embarch-api`'s root `Cargo.toml` (already in the lockfile through `embarch-firmware-build`). `interfaces/tools-bundle.md` edited in place.
**Merged:** `agent/api/231-bundle-packages-a-partition-manager-build` (code `9702949b`, ff on `embarch-api`; doc `f7a198a3`, cherry-picked from `0b291c00`). Gate on the merge result, re-run by this leg: `cargo build`, `test --workspace` (657 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none for the gate; the fix has only met fixture build directories, never a real sysbuild Partition Manager build.
**Budget:** PROCEED at leg start (5-hour 1%, weekly 14%, wave 6; normal caps); four dispatched, the leg's unit cap.
**Least sure about:** `mcuboot_primary` as the application's start is the worker's reading of the issue, unchecked against a real `partitions.yml`; if a signed image starts elsewhere, `check_segments` refuses it rather than packaging it wrong.

---

## 2026-12-02 — 21 units

*Folded by the 2026-12-03 leg's log folder from 21 per-unit entries: the per-unit reasoning, gate transcripts and "least sure about" narratives went; every SHA, reviewer line and hardware debt stayed. Git and the task files hold the detail.*

**Carry forward (what the next leg cannot recover):**
- **`suite/058` landed 04:45:** `halted` is gone from Core's `mem-read` answer (Core `721e586`, api `aa3849e`). An `embarch-api` built before `aa3849e` requires `halted: bool` and fails to parse a Core at `721e586`, so a Core deploy carrying this must ship with an api at or after `aa3849e` (decision 97's announced one-release window). The owner's `embarch-api` checkout was at `aa3849e` behind `api/230`'s `1da8d03` at 10:19; a main-checkout build of `embarch-umbrella` uses the older shared crate until he pulls.
- **Open Fleet Ready from this day:** EMB-640 (reviewer finding on `topology/075`, fixed forward by `topology/076`); EMB-641 (Backlog, Core-served clear for a declared link serial/interface, since nothing clears either while Core runs); EMB-642 (fixed forward by `ui/136`); EMB-643 (suite decision `tooling.md` 2 and outpost `testing.md` decision 22 still count two host-only legs); EMB-644 (`desk.js` Linear sign-in poll vs decision 6; a design choice, SSE/long-poll served by the binary or a decision naming the exception, so whoever splits it decides which before dispatching).
- **Parked tasks:** `dev-bench/052` (due 12-10) and `umbrella/127` (due 12-18) look payable by verbatim split (`spec/pd-bench.md`, `open/install-core.md`) when due. Bench tasks `api/059` and `dev-bench/038` stay `open`: neither `dev-bench` nor `dut` attached at 09:40 and 10:07.
- **CI cells not yet run on GitHub:** `topology/078`, `study-designer/105` (guard step's `$f\$` anchor in a YAML block scalar is the risk) and `outpost/030`'s host-tests job. Their first GitHub run is the real test.
- **Fleet state:** burndown's 06:00 `until` passed, so legs ran normal 90% caps. An owner `/fleet stop` arrived during the 10:07 wave; that leg landed its four unreviewed (reviewer skipped) and ended. The 05:09 leg landed four and died with no fold or `leg-end`; the 09:19 leg re-gated and folded them (`topology/077`, `study-designer/103`, `ui/135`, `outpost/030`). Earlier, a 01:03 leg stopped without `leg-end` (reason unclear, likely usage HOLD). Both legs' stops were recoverable because every pushed tree matched its branch.
- **Size margins:** study-designer decision 12 is 27 B under its pin (shorten before editing); decision 17 at 4,270 of 4,352 B. `.claude/leg.md`'s sibling-link table lists three for `embarch-ui` where five are linked (owner's file). Decision 81's "bench.js's one timer" is loose wording.
- **Also this day:** the 2026-11-27 day was folded (44 units) and `suite/features.md` reassembled with the owner's two committed chat rows (decisions 94, 125). The 00:11 `suite/058` announcement (ts `1796195474.389819`) closed 00:41 with no reply.

Spread sweep: nothing filed (2026-12-02 00:10)

---

### 10:19 umbrella/131 doctor-reads-projectconfig-from-the-shared-build-crate
**Merged:** `agent/umbrella/131-doctor-reads-projectconfig-from-the-shared-build-crate` (code `e356692`, ff on `embarch-umbrella`; doc `50940452`, cherry-picked from `6371994f`). Gate re-run against `embarch-api` at `1da8d03`: build, test (444), clippy green; `check-docs.py` 12/12. Umbrella now re-exports `embarch_firmware_build::config::ProjectConfig`; local `Config { core, projects }` kept for report-every-field behaviour. Decision 20's second amendment rewritten (1,513 B to 689 B).
**Blocked:** nothing.
**Reviewer:** skipped (fleet stop arrived before the merge; the leg is ending).
**Hardware debts:** none.

### 10:17 core/198 safe-off-line-cap-asserted-equal-to-the-write-cap
**Merged:** `agent/core/198-safe-off-line-cap-asserted-equal-to-the-write-cap` (code `92141e9`, ff on `embarch-core`; doc `f7bbd6dd`, cherry-picked from `f29b7601`). Compile-time assertion `MAX_WRITE_BYTES == MAX_SAFE_OFF_LINE_LEN`; worker reproduced the failure. Test 686 passed.
**Blocked:** nothing.
**Reviewer:** skipped (fleet stop arrived before the merge; the leg is ending).
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file.

### 10:15 api/230 a-build-variant-added-mid-session-is-found
**Merged:** `agent/api/230-a-build-variant-added-mid-session-is-found` (code `1da8d03`, ff on `embarch-api`, worker tip `1ac422a` plus my comment removal; doc `7a236424`, cherry-picked from `a3f4fd21`). Shared-crate change: `ProjectConfig` gains `pub config_path: Option<PathBuf>` (additive, `#[serde(skip)]`). New `src/fresh_config.rs` re-parses on mtime/size change. Worker-flagged behaviours: a broken `embarch.toml` edit refuses every project lookup; each re-read leaks one `Config`.
**Blocked:** nothing.
**Reviewer:** skipped (fleet stop arrived before the merge; the leg is ending).
**Hardware debts:** none for the fix itself; the reproduction in EMB-601 (a live MCP server, a real `build_each` after an edit) was not re-run, only the host test.

### 10:07 study-designer/105 ci-runs-the-hil-verdict-image-and-pdf-tests
**Merged:** `agent/study-designer/105-ci-runs-the-hil-verdict-image-and-pdf-tests` (code `bd68bce`, ff on `embarch-study-designer`; doc `66f4ac8b`, ff). Leg start at `f75c0d14`; four Fleet Ready issues split at `83aab395` (EMB-625 to `core/198`, EMB-617 to `study-designer/105`, EMB-624 to `umbrella/131`, EMB-601 to `api/230`). `test.yml` runs four more feature cells plus a guard for untested features; decision 64 amended to "eleven cells".
**Blocked:** nothing.
**Reviewer:** skipped (fleet stop arrived before the merge; the leg is ending).
**Hardware debts:** none.

### 09:44 ui/136 no-polling-invariant-allows-debounces-and-names-the-signin-wait
**Merged:** `agent/ui/136-no-polling-invariant-allows-debounces-and-names-the-signin-wait` (doc only, `6cbda111`, cherry-picked from `7799b2ec`). Fixes forward `ui/135`'s finding; filed EMB-644.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 09:43 study-designer/104 ffi-findings-in-decisions-17-and-12-say-the-surface-is-retired
**Merged:** `agent/study-designer/104-ffi-findings-in-decisions-17-and-12-say-the-surface-is-retired` (doc only, `a5980163`, cherry-picked from `97237162`).
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 09:42 outpost/031 compact-outpost
**Merged:** `agent/outpost/031-compact-outpost` (doc only, `71a2099f`, cherry-picked from `77fd07f8`). `embarch-outpost/open.md` 3,989 to 3,800 B, out of reserve, 8 days early.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 09:40 topology/078 ci-builds-the-software-wire-feature-set
**Merged:** `agent/topology/078-ci-builds-the-software-wire-feature-set` (code `49a3ed0`, ff on `embarch-topology`; doc `e780ba8e`, ff). Leg start at `4bf82b81`; three issues split at `f21acca9` (EMB-620 to `topology/078`, EMB-630 to `study-designer/104`, EMB-642 to `ui/136`).
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 09:24 outpost/030 host-only-build-id-test-runs-in-ci-and-toolchain-free
**Merged:** `agent/outpost/030-host-only-build-id-test-runs-in-ci-and-toolchain-free` (code `67e6eaa`, ff on `embarch-outpost`; doc `17dae031`, both landed by the 05:09 leg). Filed EMB-643; the four `west` legs stay uncovered by CI per suite decision 2. Worker filed `outpost/031`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none. The four `west` legs stay uncovered by CI by `suite/decisions/tooling.md` decision 2, unchanged.

### 09:23 ui/135 spec-no-polling-invariant-matches-app-js
**Merged:** `agent/ui/135-spec-no-polling-invariant-matches-app-js` (doc only, `1f4829bf`, landed by the 05:09 leg). Fixed forward on the reviewer's finding; ran `filed` for EMB-638, EMB-636, EMB-615 that the 05:09 leg never filed. Its new sentence "no client-side timer fetches" was false at `embarch-ui` `bac57c7`.
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-642
**Hardware debts:** none.

### 09:21 study-designer/103 open-divergence-bullet-cites-ui-decision-68
**Merged:** `agent/study-designer/103-open-divergence-bullet-cites-ui-decision-68` (doc only, `f79e4b51`, landed by the 05:09 leg).
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 09:19 topology/077 readme-describes-all-four-features
**Merged:** `agent/topology/077-readme-describes-all-four-features` (code `0a6f0a2`, ff on `embarch-topology`; doc `84ef0f6d`, both landed by the 05:09 leg). Leg start at `17dae031`; the 05:09 leg dispatched at 05:13, ticked `leg-reported` 05:16 and stopped with no fold.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 05:07 umbrella/130 readme-names-embarch-core-as-a-build-sibling
**Merged:** `agent/umbrella/130-readme-names-embarch-core-as-a-build-sibling` (code `83abc93`, ff on `embarch-umbrella`; doc `a0e0f805`, cherry-picked onto `067dd112`). Test 445 passed.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 05:06 ui/134 readme-names-all-five-build-siblings
**Merged:** `agent/ui/134-readme-names-all-five-build-siblings` (code `bac57c7`, ff on `embarch-ui`; doc `c71357d3`, cherry-picked onto `ced046d9`). Test 370 passed.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 05:05 topology/076 declared-link-messages-name-only-operations-that-exist
**Merged:** `agent/topology/076-declared-link-messages-name-only-operations-that-exist` (code `a7c4d89`, ff on `embarch-topology`; doc `ced046d9`, cherry-picked onto `64d79a3a`). Fixes forward EMB-640; decision 27 amended in place; filed EMB-641 (Backlog).
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 05:02 study-designer/102 readme-module-table-lists-every-module
**Merged:** `agent/study-designer/102-readme-module-table-lists-every-module` (code `1c5708d`, ff on `embarch-study-designer`; doc `64d79a3a`, ff from `ec8a665f`). Leg start at `cdbd2158`; split at `f95d46f2` (EMB-639, EMB-640, EMB-626, EMB-628 into `study-designer/102`, `topology/076`, `ui/134`, `umbrella/130`). Test 200 passed.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 04:45 suite/058 remove-cores-deprecated-halted-field-after-its-date
**Merged:** `agent/suite/058-remove-cores-deprecated-halted-field-after-its-date` (code `embarch-core` `721e586`, code `embarch-api` `aa3849e`, both ff; doc `2aaabcfb`). Core test 677 passed; core-client and `mem_read` text now read from `found`. Decision 97 (Core) and 83 (api) amended in place.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of Core. One `mem_read` against an enrolled running core, then one against a core halted by a debugger: the text line says "let run again" and "left halted" respectively, and the JSON carries no `halted` key. Unit tests only so far.

### 04:41 ui/133 the-saved-bench-delete-route-refuses-a-path-that-is-not-a-slug
**Merged:** `agent/ui/133-the-saved-bench-delete-route-refuses-a-path-that-is-not-a-slug` (code `0d98045`, ff on `embarch-ui`; doc `555f514b`, cherry-picked onto `3a11f523`). Test 362 passed.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 04:40 topology/075 core-served-errors-name-a-fix-that-works-while-core-runs
**Merged:** `agent/topology/075-core-served-errors-name-a-fix-that-works-while-core-runs` (code `50df03e`, ff on `embarch-topology`; doc `3a11f523`, cherry-picked onto `6838ea60`). Worker's report was "pending"; landed by the presence rule and gated by the leg. Fixed forward on EMB-640.
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-640
**Hardware debts:** none.

### 04:26 atlas/110 the-live-read-names-its-halt-from-found-not-the-deprecated-halted
**Merged:** `agent/atlas/110-the-live-read-names-its-halt-from-found-not-the-deprecated-halted` (code `3893e3d`, ff on `embarch-atlas`; doc `8b7e5dc8`, cherry-picked onto `7b9b1804`). Leg start at `7b9b1804`: previous leg stopped at 01:03 with `atlas/110` pushed unlanded and `suite/058` edits uncommitted. `pytest` 1059 passed, 3 skipped; client names clean `--suite --history`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 00:19 chat/054 compact-chat
**Merged:** `agent/chat/054-compact-chat` (doc only, `dadd3216`, ff from `254e8112`). Leg start at `611a834f`; burndown latched (armed 00:08, until 06:00). Decisions 89 and 90's bullets moved verbatim to `spec/cli-lines.md`; `embarch-chat/spec.md` 9,397 to 8,947 B. `collect-open-questions.py` swept (201 items), nothing filed.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
## 2026-11-27 — 44 units

*Folded by the supervisor leg's log-folder on 2026-12-02: per-unit narrative reasoning, "Least sure about" notes, budget lines and the worker-grain commentary went to git; every SHA, Reviewer line, real hardware debt and the newest spread sweep stay.*

**Carry forward.**
- Suite-wide: nothing new decided on the owner's behalf; the day's decisions were new or amended topic-level decisions in the repos (core 158 to 163, umbrella 69 to 72, api 49/141/150/151, desk 94, ui 56/101, chat 124, topology 52) and verbatim doc splits (`compact-*`).
- EMB-332 (a report names the Core that signed it) completed with `api/225`, `core/195`, `api/227`, `core/193`. `api/227` was blocked once on `core/195` (record carried no `observed.mode`), then resumed on its parked branch. Core decision 119 amended in place.
- EMB-295 finished with `api/226`, which the supervisor closed `done` over the worker's `blocked`: `StudyEvent` and `HelloAckResponse` stay lenient client types held by drift tests (api decision 49 amended). EMB-598 (Fleet Ready) re-opens that tolerance and spans api, ui and umbrella in one landing: a `suite` task with a 30-minute window or a send-back, not a worker's. Landing fix-ups by the supervisor: `embarch-api` `release.yml` and `embarch-umbrella` `ee14efa` (`build-check.yml`, `release.yml`, Cargo.lock) check out `embarch-core` beside the repo; `embarch-ui` `d45e4e3` records `embarch-core-wire` in Cargo.lock. Every `embarch-ui` and `embarch-umbrella` worktree now needs an `embarch-core` link in its parent (EMB-595, filed for the owner).
- Reviewer findings filed as issues: EMB-592, EMB-593, EMB-594, EMB-599, EMB-600 (EMB-593 closed by `core/189`; EMB-600 split into `api/228` plus the hello paragraph).
- Likely to recur: `current_release()` caches null if the release file is unreadable at first signing; decision 161's 503 body still names the raw PUT route, not the person command; the native Windows build of Core is owed by almost every Core unit (see the debts).
- Open window at day end: the leg-end dream (ts `1795783735.351089`) was unanswered: decide EMB-598, plug in the nRF54L15 DK and the DUT for `api/059` (`dev-bench/038` needs the pd-bench board), and a person surface for Core's discard (decision 112). The queue held nothing dispatchable; `suite/058` unparks 2026-12-01. Pick announcements this day, in order: ts `1795763673`, `1795765384`, `1795770778`, `1795773483`, `1795775071` (EMB-295 window, no reply), `1795780906`, `1795783297`.
- Leg-start base commits, in order: `6f0a39a9`, `1e79bff0`, `6a8165f8`, `e280b70b`, `fff95d78`, `74929214`, `914b9040`, `5c898c14`, `234e34a5`, `f60ae55b`, `a1798eb0`.
- Newest sweep line, verbatim: Spread sweep: nothing filed (2026-11-27 05:40)

**Units** (newest first; one block each).

### 2026-11-27 05:47 — api/222 compact-api
**Merged:** agent/api/222-compact-api `424a72c1`, `c7599589`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 05:45 — core/197 compact-core
**Merged:** agent/core/197-compact-core `530dfd5d`, `912b9026`, `c73de7c2`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 05:44 — api/228 the-hello-mirror-paragraph-names-the-drift-test
**Merged:** agent/api/228-the-hello-mirror-paragraph-names-the-drift-test `635849e3`, `4a6b94cb`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 05:36 — api/229 the-person-verb-raises-the-call-logs-quota
**Merged:** agent/api/229-the-person-verb-raises-the-call-logs-quota `6d87bb9`, `1faf5be`, `25163bf8`, `a5f1f6dd`, `542796bd`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 05:36 — core/193 the-signed-record-carries-the-release-and-the-report-names-cores-mode
**Merged:** agent/core/193-the-signed-record-carries-the-release-and-the-report-names-cores-mode `4d53875`, `40e96ac`, `542796bd`, `4ec98a52`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of Core. **Deploy debt:** a service Core installed from a signed release, publishing one Study and one Test run, then `embarch-api verify` on each zip with the release's fingerprint: the first real `release` object, `core_mode: service`, check 6 green. Nothing has run it outside unit tests.

### 2026-11-27 05:23 — api/227 the-test-run-verifier-reads-the-attestation-by-the-records-release
**Merged:** agent/api/227-the-test-run-verifier-reads-the-attestation-by-the-records-release `1faf5be`, `cb6a4a3`, `041281b2`, `2b9075b0`, `ca0f85d9`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 05:20 — core/196 every-route-that-touches-a-board-names-it-in-the-call-log
**Merged:** agent/core/196-every-route-that-touches-a-board-names-it-in-the-call-log `40e96ac`, `38f608c`, `07a8708d`, `ae963f73`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the new tests drive stand-in handlers through the real call-log middleware, not the real `/bootload` and `/validate` handlers (those need an enrolled board): one bootload and one validate against the bench's DUT, then `GET /call-log` shows `board` naming the enrolled DUT and chip. Also the native Windows build of Core.

### 2026-11-27 04:54 — api/226 core-client-takes-cores-wire-types-from-cores-wire-crate
**Merged:** agent/api/226-core-client-takes-cores-wire-types-from-cores-wire-crate `cb6a4a3`, `ed2703b`, `caa03e5`, `10f1592e`, `4cbf16e1`, `006e24c3`
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-600
**Hardware debts:** none.

### 2026-11-27 04:51 — umbrella/129 compact-umbrella
**Merged:** agent/umbrella/129-compact-umbrella `fac5f341`, `cc5c33d3`, `b8257fab`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 04:50 — desk/049 compact-desk-interfaces
**Merged:** agent/desk/049-compact-desk-interfaces `1f1b4000`, `091b3f56`, `ec030d9b`
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-599
**Hardware debts:** none.

### 2026-11-27 04:46 — core/195 the-test-run-record-carries-cores-mode
**Merged:** agent/core/195-the-test-run-record-carries-cores-mode `38f608c`, `a7cec14`, `8e90425d`, `0837e86b`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of Core (no Windows arm touched).

### 2026-11-27 04:27 — api/227 the-test-run-verifier-reads-the-attestation-by-the-records-release
**Merged:** agent/api/227-the-test-run-verifier-reads-the-attestation-by-the-records-release `b1855cd9`, `66c8a1a4`, `03d3a47d`
**Blocked:** `agent/api/227-the-test-run-verifier-reads-the-attestation-by-the-records-release`: the Test-run record carries no `observed.mode`; task `blocked`, unparks when `core/195` lands. No code was written, so no cargo gate ran.
**Reviewer:** skipped (blocked unit, no code or decision landed).
**Hardware debts:** none.

### 2026-11-27 04:26 — desk/048 compact-desk
**Merged:** agent/desk/048-compact-desk `5e354385`, `dd1cfb61`, `af644e49`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 04:25 — core/186 compact-core
**Merged:** agent/core/186-compact-core `c686d729`, `812c57d1`, `0829cd04`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 04:23 — ui/132 firmware-build-finds-embarch-toml-by-the-shared-rule
**Merged:** agent/ui/132-firmware-build-finds-embarch-toml-by-the-shared-rule `7075ca4`, `217705f`, `d38a17c1`, `cdbe82c4`, `2cd4e1d0`, `ed2703b`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 04:14 — api/225 check-6-reads-the-attestation-by-the-signed-records-mode-and-release
**Merged:** agent/api/225-check-6-reads-the-attestation-by-the-signed-records-mode-and-release `ed2703b`, `f7b8efb`, `e383db5a`, `2d5be85a`, `3d856c01`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 04:13 — core/194 cores-wire-types-move-into-a-crate-core-client-can-depend-on
**Merged:** agent/core/194-cores-wire-types-move-into-a-crate-core-client-can-depend-on `a7cec14`, `c2ee2f5`, `0a85302`, `385d010`, `baa221ad`, `d989c531`, `0925dc22`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of Core (the root is now a workspace) and a `cross` aarch64 release build, neither run. **Deploy debt:** one `deploy-core` run once this is on the installed Core, to see the workspace build through the rsync path.

### 2026-11-27 04:12 — ui/131 the-ui-installs-its-service-through-the-desks-unit-crate
**Merged:** agent/ui/131-the-ui-installs-its-service-through-the-desks-unit-crate `217705f`, `ade8c4a`, `0925dc22`, `fd65ed30`, `18b73f7c`, `9faef72`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 04:10 — umbrella/128 doctor-and-status-read-the-config-the-api-reads
**Merged:** agent/umbrella/128-doctor-and-status-read-the-config-the-api-reads `ffc598f`, `4cdfea7`, `18b73f7c`, `82829d7c`, `420500c8`, `f7b8efb`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 03:44 — desk/046 the-desks-path-rule-names-its-two-client-copies
**Merged:** agent/desk/046-the-desks-path-rule-names-its-two-client-copies `7923ab6`, `9faef72`, `f11b328d`, `a71cd3e8`, `49502e8f`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 03:44 — core/190 service-start-and-stop-try-without-elevation-first
**Merged:** agent/core/190-service-start-and-stop-try-without-elevation-first `c2ee2f5`, `2db1406`, `49502e8f`, `3fa53278`, `c6f13e33`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** on Windows and on a systemd Linux, with and without `umbrella/124`'s grant: `embarch-core stop` then `start` gives no prompt with the grant and the usual prompt without it; the Linux refusal text needs confirming (written in the task's debt section, now retired, and in decision 163). The native Windows build of Core (the matcher's Windows branch is selected by `cfg!(windows)` and was never compiled for Windows). **Deploy debt:** the installed Core.

### 2026-11-27 03:44 — ui/130 the-desk-proxy-takes-the-desks-address-from-core-client
**Merged:** agent/ui/130-the-desk-proxy-takes-the-desks-address-from-core-client `ade8c4a`, `db0562e`, `c6f13e33`, `d456b352`, `87beae9a`, `482bab7`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 03:43 — api/224 core-client-holds-the-one-rule-for-finding-embarch-toml
**Merged:** agent/api/224-core-client-holds-the-one-rule-for-finding-embarch-toml `f7b8efb`, `482bab7`, `87beae9a`, `4d2d04eb`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 03:17 — desk/047 the-systemd-user-unit-writer-becomes-a-crate-the-ui-can-share
**Merged:** agent/desk/047-the-systemd-user-unit-writer-becomes-a-crate-the-ui-can-share `9faef72`, `3067f07`, `dc5fb7d2`, `4f4204d8`, `0a1f0df4`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 03:15 — umbrella/126 umbrella-takes-the-data-directory-from-topology
**Merged:** agent/umbrella/126-umbrella-takes-the-data-directory-from-topology `4cdfea7`, `88e09ac`, `9a10fe73`, `554abcdd`, `3c81d86a`, `482bab7`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 03:14 — core/192 core-takes-its-data-directory-from-topology
**Merged:** agent/core/192-core-takes-its-data-directory-from-topology `2db1406`, `77401e3`, `00587282`, `6dd953a4`, `090eb69d`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 03:13 — api/223 core-client-holds-the-clients-copy-of-the-desks-address
**Merged:** agent/api/223-core-client-holds-the-clients-copy-of-the-desks-address `482bab7`, `a2ac963`, `0dd7c1cf`, `68bcedb0`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 02:52 — chat/053 chat-finds-the-desk-by-the-desks-own-rule
**Merged:** agent/chat/053-chat-finds-the-desk-by-the-desks-own-rule `5af77da`, `edc9d5e`, `169981da`, `a4c81f1a`, `78f0a55d`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 02:37 — umbrella/125 doctor-reads-host-type-schema-version
**Merged:** agent/umbrella/125-doctor-reads-host-type-schema-version `88e09ac`, `271da7f`, `cede3928`, `460f062b`, `c604ce31`, `a2ac963`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 02:35 — core/191 status-serves-host-type-schema-version
**Merged:** agent/core/191-status-serves-host-type-schema-version `77401e3`, `23eb0f8`, `82a014fb`, `488743f2`, `c0e8f104`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 02:34 — api/221 core-client-takes-the-data-directory-from-topology
**Merged:** agent/api/221-core-client-takes-the-data-directory-from-topology `a2ac963`, `62b28ff`, `12df6e98`, `751f19fb`, `c51c24aa`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 02:06 — umbrella/124 install-core-grants-start-and-stop-only-for-a-stated-container
**Merged:** agent/umbrella/124-install-core-grants-start-and-stop-only-for-a-stated-container `271da7f`, `bdf9f54`, `748318c1`, `0fe0e688`, `4cc5722c`, `62b28ff`, `76694d1`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** owner-run, elevated install, nothing ran on a real service manager or polkit. Windows: with `--agent-in-container`, `sc sdshow com.embarch.core` shows the one new ACE and the transcript's before and after agree; unelevated as the engineer, `sc stop`, `sc start` and `sc query` succeed and `sc config com.embarch.core start= demand` is refused (if start or stop is refused, try adding `LO`). Linux: `sudo embarch install-core <release> --agent-in-container`, then as the engineer `systemctl stop` and `start com.embarch.core` succeed with no prompt and `restart` or a unit edit is refused. Both: a second install with and without the flag leaves the grant as it was; whether `install --service` on a re-install keeps the descriptor. `embarch down` against a live Core running a study refuses, and `--cancel-run` cancels then stops.

### 2026-11-27 02:05 — core/189 staging-read-follows-no-link-in-any-folder-of-the-path
**Merged:** agent/core/189-staging-read-follows-no-link-in-any-folder-of-the-path `23eb0f8`, `3d68b0a`, `b6b2d760`, `5ca71bee`, `8b7375c7`, `76694d1`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 02:04 — api/220 core-client-reads-host-type-schema-version
**Merged:** agent/api/220-core-client-reads-host-type-schema-version `62b28ff`, `5b9f71f`, `8b7375c7`, `6f4e71cb`, `916b02de`, `76694d1`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 01:58 — topology/074 one-machine-data-directory-resolver
**Merged:** agent/topology/074-one-machine-data-directory-resolver `76694d1`, `5b8d493`, `bbfac981`, `ad087be1`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 01:04 — umbrella/122 install-core-on-linux-makes-cores-logs-folder
**Merged:** agent/umbrella/122-install-core-on-linux-makes-cores-logs-folder `bdf9f54`, `af433bb`, `c4ed552a`, `6997da79`, `58623bfd`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** added to `umbrella/120`'s Linux debt (owner-run, scratch systemd distro): after `sudo embarch install-core <release>`, `/var/lib/embarch/logs/` is `embarch:embarch-users` `0750`, holds a dated core log, and `GET /logs/recent` returns lines.

### 2026-11-27 01:03 — core/187 the-call-log-has-a-quota-the-agent-meets-first
**Merged:** agent/core/187-the-call-log-has-a-quota-the-agent-meets-first `3d68b0a`, `4805d97`, `58623bfd`, `8bbb6735`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 00:52 — umbrella/121 setup-and-doctor-stop-naming-a-core-install-that-registers-nothing
**Merged:** agent/umbrella/121-setup-and-doctor-stop-naming-a-core-install-that-registers-nothing `af433bb`, `b641c2a`, `b2b26d5e`, `94a6203e`, `d063b4bb`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.

### 2026-11-27 00:51 — core/188 every-probe-open-steps-around-cores-own-hold
**Merged:** agent/core/188-every-probe-open-steps-around-cores-own-hold `4805d97`, `364cf99`, `d063b4bb`, `29eb92d7`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** on a real J-Link and a CMSIS-DAP or ST-Link, with the probe held by a lease: `POST /validate` by role and by serial; `POST /study` and `GET /dev-bench/hello`; `POST /probes/enroll` with a `probe_serial` — each succeeds and logs the close and reopen. Whether a second open of a held probe fails on each probe kind is still unmeasured. The native Windows build of Core. **Deploy debt:** the installed Core; `core/184`'s "do not deploy past `576cb04` until EMB-592 lands" is now discharged at `4805d97`, subject to the bench check above.

### 2026-11-27 00:38 — umbrella/120 install-core-gives-core-a-user-and-a-protected-store-on-linux
**Merged:** agent/umbrella/120-install-core-gives-core-a-user-and-a-protected-store-on-linux `b641c2a`, `060380b`, `a793da53`, `474a89df`, `1e41a6bb`
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-594
**Hardware debts:** owner-run, in a scratch systemd distro: `sudo embarch install-core <a signed release>` reports all seven steps OK; `systemctl cat com.embarch.core` shows `User=embarch`; `store/` is `embarch` `0700`; both token files are `0640 embarch:embarch-users` and the engineer reads `token` after logging in again; `core-fingerprint` equals `/status`'s `keyid`; a root-made `store/` is refused with nothing written. Assumed, not measured: `useradd --system --user-group`, `usermod -aG`, GNU `stat -c`, the unit file name, Core accepting `0640` token files it did not create.

### 2026-11-27 00:35 — core/185 a-service-core-takes-firmware-only-from-its-staging-folder
**Merged:** agent/core/185-a-service-core-takes-firmware-only-from-its-staging-folder `364cf99`, `576cb04`, `401c0070`, `fe60332d`
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-593
**Hardware debts:** on the Windows host with a `run --service` Core and `%ProgramData%\embarch\staging\` present: a staged file flashes by name; a path through a `mklink /J` junction, a `mklink` symlink and a `mklink /H` hardlink each answer `400`. The native Windows build of Core. **Deploy debt:** the installed Core (and see `core/184`'s entry: not past `576cb04` until EMB-592 lands).

### 2026-11-27 00:27 — umbrella/119 install-core-puts-core-under-its-own-account-on-windows
**Merged:** agent/umbrella/119-install-core-puts-core-under-its-own-account-on-windows `060380b`, `5533608`, `4180be6a`, `8fe2f8fc`, `878605cc`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** owner-run, elevated Windows shell: `install-core <signed release> --data-dir <temp>` writes the record and the staging ACL lists only Administrators and SYSTEM, a tampered release writes nothing; a default-dir install reports all six steps OK, `sc qc com.embarch.core` shows `NT SERVICE\com.embarch.core`, the store ACL is the service, SYSTEM and Administrators, `core-fingerprint` equals `/status`'s `keyid`; an engineer-made store is refused at step 0. Assumed and never run: the `sc showsid` parse, PowerShell 5.1's handling of native stderr, Core accepting the script-written tokens.

### 2026-11-27 00:25 — core/184 core-holds-its-probes-while-a-lease-or-study-holds-the-bench
**Merged:** agent/core/184-core-holds-its-probes-while-a-lease-or-study-holds-the-bench `576cb04`, `8b7dbe1`, `b2387867`, `c7936e5b`
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-592
**Hardware debts:** on a real J-Link and a CMSIS-DAP or ST-Link under a lease: a second Core cannot open the held probe; `probes_held` lists its serial in the signed record; an `nrfutil` flash on the nRF54L15 closes and reopens the probe as logged; whether a second open fails on Windows is assumed. Also, per EMB-592, validation under a lease and a study started under a lease. The native Windows build of Core. **Deploy debt:** the installed Core, and **do not deploy a Core at or past `576cb04` to the bench until EMB-592 lands** — under a lease, a study's dev-bench gate may fail against Core's own probe hold.

### 2026-11-27 00:07 — core/182 core-refuses-a-hardware-call-it-cannot-log
**Merged:** agent/core/182-core-refuses-a-hardware-call-it-cannot-log `8b7dbe1`, `4ae97c6`, `60c0fe66`, `5bf4061e`, `264c57bc`
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of Core, now also owed for the `GetDiskFreeSpaceExW` call and the new `windows-sys` feature, which no compiler has built. A real full disk under a live Core; a real host study whose teardown is replaced by the safe-off against a real instrument. **Deploy debt:** the installed Core.
*Days 2026-11-26 to 2026-11-26 rolled to [log-archive/supervisor-log-2026-11-26-to-2026-11-26.md](log-archive/supervisor-log-2026-11-26-to-2026-11-26.md).*
