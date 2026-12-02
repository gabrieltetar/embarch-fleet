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

## 2026-12-02 10:19 — umbrella/131 doctor-reads-projectconfig-from-the-shared-build-crate

**Decided:** nothing suite-wide, no new numbered decision. **This unit:** `embarch-umbrella` now path-depends on `../embarch-api/crates/embarch-firmware-build`, and `src/config.rs` re-exports `embarch_firmware_build::config::ProjectConfig`; the hand-copied `ProjectConfig` and `Discovery`, the `deny_unknown_fields` shadow drift test and the module header naming the nonexistent `tests/project_config_fixture.rs` are gone. A small local `Config { core, projects }` stays, because the real `Config::load_from_path` fails on the first bad field, checks `source_path` and resolves the token, which would break doctor's report-every-field behaviour; two free functions stand in for the upstream `resolved_artifact_path()`, which panics when `artifact_path` is unset. Decision 20's second amendment (`decisions/mirrors.md`) was rewritten in place, 1,513 B to 689 B, to say the copy is gone. `open.md` (in reserve) untouched.
**Merged:** `agent/umbrella/131-doctor-reads-projectconfig-from-the-shared-build-crate` (code `e356692`, ff on `embarch-umbrella`; doc `50940452`, cherry-picked from `6371994f`). Gate on the merge result, re-run by this leg **against `embarch-api` at `1da8d03`** (the `api/230` landing, which added `ProjectConfig::config_path`): I pointed `.worktrees/embarch-umbrella/embarch-api` at the `api/230` worktree for the gate, confirmed with `cargo metadata` that the crate came from there, and pointed it back at the main checkout afterwards. `cargo build`, `test` (444 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** skipped (fleet stop arrived before the merge; the leg is ending).
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 48%, weekly 5%, wave 6; normal caps).
**Least sure about:** the owner's `embarch-api` checkout is at `aa3849e`, behind `api/230`, so a build of `embarch-umbrella` from the main checkouts uses the older crate until he pulls; both compile, but only the gate above ran the pair as it now stands on `origin/main`. Decision 20's older amendments still say the config half hand-mirrors, left as dated history.

---

## 2026-12-02 10:17 — core/198 safe-off-line-cap-asserted-equal-to-the-write-cap

**Decided:** nothing suite-wide, no new numbered decision. **This unit:** `embarch-core/src/exchange.rs` now carries `const _: () = assert!(MAX_WRITE_BYTES == embarch_topology::hardware::instrument::MAX_SAFE_OFF_LINE_LEN, ...)` directly under `MAX_WRITE_BYTES`, so changing either cap alone fails `cargo build` in Core. The worker checked it by setting Core's side to 4095 (E0080 on the assertion) and restored it; the commit message names the Core side. No spec change: Core's spec does not state the safe-off length limit.
**Merged:** `agent/core/198-safe-off-line-cap-asserted-equal-to-the-write-cap` (code `92141e9`, ff on `embarch-core`; doc `f7bbd6dd`, cherry-picked from `f29b7601`). Gate on the merge result, re-run by this leg: `cargo build`, `test` (686 passed, none failed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** skipped (fleet stop arrived before the merge; the leg is ending).
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file.
**Budget:** PROCEED at leg start (5-hour 48%, weekly 5%, wave 6; normal caps).
**Least sure about:** nothing specific; a one-line compile-time assertion whose failure the worker reproduced.

---

## 2026-12-02 10:15 — api/230 a-build-variant-added-mid-session-is-found

**Decided:** nothing suite-wide, no new numbered decision. **One shared-crate change, read before merging:** `embarch-firmware-build`'s `ProjectConfig` gains `pub config_path: Option<PathBuf>` (`#[serde(skip)]`, set by `Config::load_from_path`), additive; a consumer building the type as a struct literal would need the field, and `embarch-ui` builds none. **I added one commit to the worker's branch** (`1da8d03`) dropping the two-line doc comment the worker put on that field, per the owner's no-comments rule; the rewritten `repo_config` doc comment in `session_desk.rs` is a pre-existing comment made true, so I left it. **This unit:** the MCP server read `embarch.toml` once at startup, and `session_desk::repo_config` cached a desk repo's config forever. New `src/fresh_config.rs` re-parses a config file when its mtime or size changes and re-applies the worktree rebase (decision 106); `EmbarchApi::project()` uses it for the server's own config and a desk repo's. `[core]`, `[dev_bench]` and `[publish]` are still read at startup. The unknown-variant refusal now reads `(configured in <path>: ...)`. Doc edits stay inside existing text: `interfaces/config.md`'s "hot-reload deliberately absent" line, `decisions/session-desk.md`'s "loaded once", `decisions/build.md` decision 106's "once at startup", and `interfaces/tools-build-flash.md`'s refusal note.
**Merged:** `agent/api/230-a-build-variant-added-mid-session-is-found` (code `1da8d03`, ff on `embarch-api`, worker tip `1ac422a` plus my comment removal; doc `7a236424`, cherry-picked from `a3f4fd21`). Gate on the merge result, re-run by this leg: `cargo build`, `test --workspace` (no failures; includes `embarch-firmware-build` and `embarch-core-client`), `clippy --workspace --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** skipped (fleet stop arrived before the merge; the leg is ending).
**Hardware debts:** none for the fix itself; the reproduction in EMB-601 (a live MCP server, a real `build_each` after an edit) was not re-run, only the host test.
**Budget:** PROCEED at leg start (5-hour 48%, weekly 5%, wave 6; normal caps).
**Least sure about:** two behaviours the worker chose and flagged: a broken `embarch.toml` edit now refuses every project lookup rather than serving the stale config, and each re-read leaks one `Config` (bounded by the number of edits, as the old once-per-process cache already leaked one).

---

## 2026-12-02 10:07 — study-designer/105 ci-runs-the-hil-verdict-image-and-pdf-tests

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `f75c0d14`:** no claims, no unit worktrees, nothing mid-merge; fresh leg worktree. Budget PROCEED (normal caps; the burndown latch's 06:00 `until` had passed, so I treated it as a normal leg but kept burndown's two guardrails anyway: no bench, no new numbered decisions, said in every dispatch). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Queue held 0 dispatchable tasks, so I split four Fleet Ready issues at `83aab395` (EMB-625 to `core/198`, EMB-617 to `study-designer/105`, EMB-624 to `umbrella/131`, EMB-601 to `api/230`), ran `filed` on each, announced them, and dispatched one wave of four; refill then read "not owed" at `--wave 4`, so no open.md sweep. A graceful `/fleet stop` from the owner arrived while the wave ran (pump latch already deleted by the listener), so this leg lands its four, folds, and ends. **This unit:** `embarch-study-designer`'s `test.yml` now runs `cargo test --locked --no-default-features --features <f>` for `verdicts`, `hil-image`, `hil-test` and `pdf-text`, and a guard step fails the workflow when `Cargo.toml` declares a feature with no test cell (proved by hand with a dummy feature). `README.md` describes all eleven features; decision 64 (`decisions/ci.md`) was amended in place to "eleven cells", not renumbered.
**Merged:** `agent/study-designer/105-ci-runs-the-hil-verdict-image-and-pdf-tests` (code `bd68bce`, ff on `embarch-study-designer`; doc `66f4ac8b`, ff). Gate on the merge result, re-run by this leg: `cargo build`, `test`, `clippy --all-targets -D warnings` green, plus `clippy --all-features`; `test.yml` parses; `check-docs.py` 12/12; ownership green on both branches; client names clean. The diff touches only `test.yml` and `README.md`, no Rust. The new CI cells and the guard have not run on GitHub from here.
**Blocked:** nothing.
**Reviewer:** skipped (fleet stop arrived before the merge; the leg is ending).
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 48%, weekly 5%, wave 6; normal caps); four dispatched, the leg's unit cap.
**Least sure about:** the guard step's `$f\$` anchor inside a YAML block scalar: the worker ran the loop in a shell, not on a runner, so its first GitHub run is the real test.

---

## 2026-12-02 09:44 — ui/136 no-polling-invariant-allows-debounces-and-names-the-signin-wait

**Decided:** nothing suite-wide, no new decision; decision 6 left as written. **This unit:** fixed forward the reviewer's finding on `ui/135` (EMB-642). `embarch-ui/spec.md`'s "Everything live reaches the browser as SSE" bullet now says no client-side interval polls a server for anything live (decision 6), that a `setTimeout` debounce before a user-triggered check is not polling (`app.js`'s analog check, `bench.js`'s bench check), and names `desk.js`'s 2 s Linear sign-in wait as the one exception in fact, not sanctioned by decision 6. **Filed:** EMB-644 (Fleet Ready, `embarch-ui`, bug) for that sign-in poll, with two ways out: an SSE or long-poll wait served by the binary, or a decision naming it as the exception. The worker and the reviewer each walked every timer in the three scripts at `embarch-ui` `bac57c7`; no other timer fetches.
**Merged:** `agent/ui/136-no-polling-invariant-allows-debounces-and-names-the-signin-wait` (doc only, `6cbda111`, cherry-picked from `7799b2ec`; no code branch). Gate on the merge result: `check-docs.py` 12/12; ownership green.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 32%, weekly 3%, wave 6; normal caps).
**Least sure about:** EMB-644's fix is a design choice, either code or a new numbered decision in `embarch-ui`, so whoever splits it should decide which before dispatching; the reviewer also noted decision 81's "bench.js's one timer" ignores a one-shot focus `setTimeout`, which is loose wording, not a finding.

---

## 2026-12-02 09:43 — study-designer/104 ffi-findings-in-decisions-17-and-12-say-the-surface-is-retired

**Decided:** nothing suite-wide, no new decision. **This unit:** `decisions/seals.md` decision 17 and `decisions/versioning.md` decision 12 no longer describe the FFI decode surface as live: each reads in the past tense and carries "retired 2026-11-10 ... (decision 7)", in the shape of decision 23's note, and decision 12 says dev-bench's build now reads `schema_version.rs`. Both were pinned with under 75 B left; the worker paid for the notes inside each decision (17 at 4,270 of 4,352 B, 12 at 4,325 of 4,352 B). Two clauses went: decision 17's "left as-is with the reason written at the call site" (no call site exists) and decision 12's "dev-bench is not a party to the host hop" (still true, now unstated).
**Merged:** `agent/study-designer/104-ffi-findings-in-decisions-17-and-12-say-the-surface-is-retired` (doc only, `a5980163`, cherry-picked from `97237162`; no code branch). Gate on the merge result: `check-docs.py` 12/12; ownership green.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 32%, weekly 3%, wave 6; normal caps).
**Least sure about:** decision 12 is now 27 B under its pin, so the next edit to it has to shorten something first.

---

## 2026-12-02 09:42 — outpost/031 compact-outpost

**Decided:** nothing suite-wide, no new decision. **This unit:** paid the size debt `outpost/030` filed: `embarch-outpost/open.md` went from 3,989 to 3,800 B, out of reserve (due 2026-12-10, paid 8 days early). Four hunks of filler wording cut, each quoted in the commit message; the `host-tests.yml` bullet and its reference to suite decision 2 are byte-identical. **Compaction question:** the worker answered yes, `open.md` alone still tells someone what to work on: the record-size lever (19.7% loss, 9.92 B per record, layout-4 deferred), the unmeasured emit cost, the remote-Core manifest gap and the clock-backwards rule all survive, with pointers to the settled limits.
**Merged:** `agent/outpost/031-compact-outpost` (doc only, `71a2099f`, cherry-picked from `77fd07f8`; no code branch). Gate on the merge result: `check-docs.py` 12/12; ownership green; `check-doc-size.py --pressure` no longer lists `embarch-outpost/open.md`.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 32%, weekly 3%, wave 6; normal caps).
**Least sure about:** nothing specific; the reviewer counted four changed hunks against four quoted in the commit message, zero residue.

---

## 2026-12-02 09:40 — topology/078 ci-builds-the-software-wire-feature-set

**Decided:** nothing suite-wide, no new decision. **At leg start, at `4bf82b81`:** no claims, no leftover worktrees, nothing mid-merge; the last leg removed its own leg worktree, so I made a fresh one. The burndown latch's `until` (06:00) has passed, so this ran as a normal leg (PROCEED, normal 90% caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. No size debt overdue. Refill was owed (one dispatchable task), so I split three Fleet Ready issues into `topology/078` (EMB-620), `study-designer/104` (EMB-630) and `ui/136` (EMB-642) at `f21acca9`, ran `filed` on each, and dispatched them with `outpost/031` as one wave of four; refill then read "not owed", so no open.md sweep. **This unit:** `embarch-topology`'s `test.yml` now tests and lints `--no-default-features --features software,wire`, the build `embarch-core-client`, `embarch-ui` and `embarch-umbrella` get, and the `Cargo.toml` GATE ITEM note says CI runs it. The worker removed the `cfg(feature = "hardware")` from the `SignalAmbiguous` re-export once by hand and the new clippy cell failed with E0432, then restored it.
**Merged:** `agent/topology/078-ci-builds-the-software-wire-feature-set` (code `49a3ed0`, ff on `embarch-topology`; doc `e780ba8e`, ff). Gate on the merge result, re-run by this leg: `cargo build`, `test`, `clippy --all-targets -D warnings` green under the defaults, `--no-default-features --features software,wire` and `--no-default-features --features hardware`; `check-docs.py` 12/12; ownership green on both branches; client names clean. The new CI cells have not run on GitHub from here.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 32%, weekly 3%, wave 6; normal caps); four dispatched, the leg's unit cap.
**Least sure about:** whether GitHub's runner resolves the new cells the same way as here; the steps copy their neighbours' shape, but no workflow run has exercised them yet.

---

## 2026-12-02 09:24 — outpost/030 host-only-build-id-test-runs-in-ci-and-toolchain-free

**Decided:** nothing suite-wide, no new decision. **This unit:** last of the four the 05:09 leg landed and never folded. `tests/build_id_compose.cmake` (`cmake -P`, no Zephyr, `west` or SDK) now runs in `host-tests.yml` as its own job and in `tests/run-all.sh` above the `WEST` guard, so a toolchain-free run exercises three host legs plus the cross-decoder before it stops at the guard; the README covers it and `overflow_block`, and `open.md` names the three legs CI runs. The worker filed `tasks/outpost/031-compact-outpost.md` (`open.md` at 3,989 of 5,120 B, in reserve; `In flux: no`, due 2026-12-10). **Filed:** EMB-643 (Fleet Ready, from the reviewer's note), because `suite/decisions/tooling.md` decision 2 and outpost `testing.md` decision 22's title still count two host-only legs.
**Merged:** `agent/outpost/030-host-only-build-id-test-runs-in-ci-and-toolchain-free` (code `67e6eaa`, ff on `embarch-outpost`; doc `17dae031`, both landed by the 05:09 leg). Gate on `main`, re-run by this leg: `tests/run-all.sh` with no `WEST` or `ZEPHYR_BASE` runs decoder unit OK, vocab check PASS, cross-decoder PASS (831 rows, 41 frames, siblings linked), build-ID composition PASS, then stops at the `WEST` guard as designed; `host-tests.yml` parses; `check-docs.py` 12/12; ownership green on both commits; client names clean; pushed content identical to the branches. The new CI job has not run on GitHub from here.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none. The four `west` legs stay uncovered by CI by `suite/decisions/tooling.md` decision 2, unchanged.
**Budget:** PROCEED at leg start (5-hour 10%, weekly 1%, wave 6; normal caps).
**Least sure about:** the CI job itself: I checked the YAML parses and the same `cmake -P` passes locally, but I cannot see whether `ubuntu-latest`'s cmake runs it the same way until a push to `embarch-outpost` triggers the workflow.

---

## 2026-12-02 09:23 — ui/135 spec-no-polling-invariant-matches-app-js

**Decided:** fix forward rather than revert on the reviewer's finding (EMB-642, Fleet Ready), because the text a revert would restore was the false claim this unit fixed; no new numbered decision. **Also:** the 05:09 leg never ran `filed` for the three issues it split, so EMB-638, EMB-636 and EMB-615 were still in Fleet Ready, and once `study-designer/103` retired EMB-638's task read "unsplit", which would have sent the next leg to split finished work again. I ran `filed` for all three with their task paths; `finish` moved EMB-638 to Done, and the other two follow their folds. **This unit:** third of the four the 05:09 leg landed and never folded. `embarch-ui/spec.md`'s no-polling invariant now names `app.js`'s one `setInterval`, the operator prompt's countdown, which redraws from `performance.now()` and fetches nothing.
**Merged:** `agent/ui/135-spec-no-polling-invariant-matches-app-js` (doc only, `1f4829bf`, landed by the 05:09 leg; no code branch). Gate on `main`, re-run by this leg: `check-docs.py` 12/12; ownership green; pushed content identical to the branch.
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-642
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 10%, weekly 1%, wave 6; normal caps).
**Least sure about:** the finding's third item. The new sentence "no client-side timer fetches from a server" is false at `embarch-ui` `bac57c7`: two debounces post a check (`app.js` analog check, `bench.js` bench check), and I confirmed `desk.js`'s Linear sign-in wait is a real `setTimeout` loop on `GET /linear/signin/<state>`. That loop is a client-side poll that decision 6 ("no client-side interval polling anywhere") does not exempt, so EMB-642 is a code question as much as a wording one.

---

## 2026-12-02 09:21 — study-designer/103 open-divergence-bullet-cites-ui-decision-68

**Decided:** nothing suite-wide, no new decision. **This unit:** second of the four units the 05:09 leg landed and never folded (see `topology/077`). `embarch-study-designer/open.md`'s one "Open" bullet no longer asks what to do with a protocol divergence: it cites `embarch-ui` decision 68 for the handling (decision 87 for the check) and keeps open only that no divergence has been seen end to end in a real repo. The worker kept the bullet rather than dropping the section.
**Merged:** `agent/study-designer/103-open-divergence-bullet-cites-ui-decision-68` (doc only, `f79e4b51`, landed by the 05:09 leg; no code branch). Gate on `main`, re-run by this leg: `check-docs.py` 12/12; ownership green; pushed content identical to the branch.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 10%, weekly 1%, wave 6; normal caps).
**Least sure about:** nothing specific; the reviewer read decision 68 and study-designer decisions 87, 58 and 75 and found nothing they leave open that the bullet closes.

---

## 2026-12-02 09:19 — topology/077 readme-describes-all-four-features

**Decided:** nothing suite-wide, no new decision. **At leg start, at `17dae031`:** the 05:09 leg claimed `topology/077`, `study-designer/103`, `ui/135` and `outpost/030`, dispatched them at 05:13, ticked all four `leg-reported` at 05:16, pushed every code and doc half to `origin/main` (doc `84ef0f6d`, `f79e4b51`, `1f4829bf`, `17dae031`), and stopped with no fold, no log entry and no `leg-end`; nothing ticked again until 09:11. Its leg worktree was clean at `17dae031`, so I reused it. I re-gated all four on `main` myself and spent this leg's four units on their folds; no new dispatch this leg. The burndown latch's `until` (06:00) has passed and the weekly window reset, so the gate is back to normal caps. Fleet Ready holds 35 issues plus 9 waiting on blockers; I split none, since this leg dispatches nothing. No size debt overdue. **This unit:** `embarch-topology/README.md` now describes all four features (`software`, `hardware`, `wire`, `bin`), with the `software,wire` dependency line and its test run; the spec already stated the three features, so the doc tree changed only its task file and fragment.
**Merged:** `agent/topology/077-readme-describes-all-four-features` (code `0a6f0a2`, ff on `embarch-topology`; doc `84ef0f6d`, both landed by the 05:09 leg). Gate on `main`, re-run by this leg: `cargo build`, `test`, `clippy --all-targets -D warnings` green under the defaults, `--no-default-features --features software,wire` and `--no-default-features --features hardware`; `check-docs.py` 12/12; ownership green on both commits; client names clean; pushed content identical to the branches.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 10%, weekly 1%, wave 6; normal caps).
**Least sure about:** why the 05:09 leg stopped between its last push and its first fold; nothing on disk says, and I read its pushes as complete only because every pushed tree matches its branch.

---

## 2026-12-02 05:07 — umbrella/130 readme-names-embarch-core-as-a-build-sibling

**Decided:** nothing suite-wide, no new decision. **This unit:** `embarch-umbrella/README.md`'s "Building" names four siblings, adding `embarch-core` because `embarch-api`'s `crates/embarch-core-client` path-depends on `embarch-core/crates/embarch-core-wire`; the "trap" paragraph covers `embarch-api` and `embarch-core` alike, and the layout line lists `<parent>/embarch-core`. `open.md` (in reserve, 567 B left) untouched. The worker ran no `cargo` for a README-only diff; I ran the full gate myself.
**Merged:** `agent/umbrella/130-readme-names-embarch-core-as-a-build-sibling` (code `83abc93`, ff on `embarch-umbrella`; doc `a0e0f805`, cherry-picked onto `067dd112`). Gate on the merge result: `cargo build`, `test` (445 passed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED in burndown at dispatch (5-hour 64%, weekly 94%, a wave of 4).
**Least sure about:** nothing specific; the reviewer walked the closure (topology, study-designer, api, core: none missing, none extra).

---

## 2026-12-02 05:06 — ui/134 readme-names-all-five-build-siblings

**Decided:** nothing suite-wide, no new decision. **This unit:** `embarch-ui/README.md`'s "Running it" names five sibling repos with why each is needed — `embarch-desk` (direct, `crates/embarch-user-unit`) and `embarch-core` (transitive, `embarch-core-wire` through `embarch-core-client`) added, and `embarch-api` now named for both `embarch-core-client` and `embarch-firmware-build` — and the layout line lists six directories. The worker re-derived the set from the manifests; `embarch-doc/embarch-ui/` never restated the three-sibling list.
**Merged:** `agent/ui/134-readme-names-all-five-build-siblings` (code `bac57c7`, ff on `embarch-ui`; doc `c71357d3`, cherry-picked onto `ced046d9`). Gate on the merge result: `cargo build --locked`, `test --locked` (370 passed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED in burndown at dispatch (5-hour 64%, weekly 94%, a wave of 4).
**Least sure about:** nothing specific; the reviewer walked the path-dependency closure (five siblings, none missing, none extra), and `.claude/leg.md`'s sibling-link table still lists three for `embarch-ui` where the worktree parent already links five, which is the owner's file to update.

---

## 2026-12-02 05:05 — topology/076 declared-link-messages-name-only-operations-that-exist

**Decided:** nothing suite-wide, no new decision; decision 27 amended in place. **This unit:** fixes forward the reviewer's finding on `topology/075` (EMB-640). `NotFound`'s `DeclaredSerial` and `DeclaredInterface` arms now say to declare the current value with `embarch-api dev-bench-link --serial` / `--interface` (MCP `dev_bench_link`) or the UI's Topology tab, and that Core has no clear for either yet; the worker took that shape over naming the Core-stopped `set-dev-bench-link --clear-*`, so `topology/075`'s "no refused subcommand" test helper is unchanged. Their two tests assert the new text and no `--clear`. Decision 27's body says the clear flags exist only with Core stopped (decision 28); one line in `spec/storage-and-roles.md` reworded to match. **Filed:** EMB-641 (Backlog, `--from audit`), a Core-served clear for a declared link serial/interface (Core's link handler, then `embarch-api dev-bench-link` and its MCP tool), since nothing unsets either while Core runs.
**Merged:** `agent/topology/076-declared-link-messages-name-only-operations-that-exist` (code `a7c4d89`, ff on `embarch-topology`; doc `ced046d9`, cherry-picked onto `64d79a3a`). Gate on the merge result: `cargo build`, `test`, `clippy --all-targets -D warnings` green under the defaults, `--no-default-features --features software,wire` and `--no-default-features --features hardware`; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED in burndown at dispatch (5-hour 64%, weekly 94%, a wave of 4).
**Least sure about:** whether the message should name the Core-stopped clear at all. It does not, so an engineer who wants the probe's own serial back has no route from the message; I checked the flags decision 27 names still exist (`bin/main.rs` `SetDevBenchLink`, `enrollment::clear_link_port_serial`), and EMB-641 is the real fix.

---

## 2026-12-02 05:02 — study-designer/102 readme-module-table-lists-every-module

**Decided:** nothing suite-wide, no new decision. **At leg start, at `cdbd2158`:** no claims, no unit worktrees, no fragments to recover; the previous leg ended cleanly after `suite/058`. Fleet Ready held 40 issues plus 9 waiting on blockers; this leg split four short ones in four scopes (EMB-639, EMB-640, EMB-626, EMB-628 into `study-designer/102`, `topology/076`, `ui/134`, `umbrella/130`, at `f95d46f2`) and dispatched them as one wave, since the burndown deadline is 06:00 and the weekly reading was 93%. Refill not owed at wave 4 (four scopes); no source sweep. Bench tasks `api/059` and `dev-bench/038` held: burndown takes no bench work. No size debt overdue. **This unit:** `embarch-study-designer/README.md`'s Layout table gains the 14 missing modules, so all 37 in `src/` other than `lib.rs` have a row with their gating feature and decision (`hil_image` and `eap_repo` cite none, as their sources give none). The Features section and CI cells stay EMB-617's.
**Merged:** `agent/study-designer/102-readme-module-table-lists-every-module` (code `1c5708d`, ff on `embarch-study-designer`; doc `64d79a3a`, ff from `ec8a665f`). Gate on the merge result: `cargo build`, `test` (200 passed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED in burndown at leg start (5-hour 58%, weekly 93%, wave 6, four units so a wave of 4); PROCEED at dispatch (5-hour 64%, weekly 94%).
**Least sure about:** nothing specific to this unit; the reviewer checked every new row's feature gate against `src/lib.rs` and every decision number against the decisions.

---

## 2026-12-02 04:45 — suite/058 remove-cores-deprecated-halted-field-after-its-date

**Decided:** ran the cross-repo removal announced at 00:11 (ts `1796195474.389819`), whose 30-minute window closed 00:41 with no reply. No new numbered decision: `embarch-core` decision 97 and `embarch-api` decision 83 are amended in place to say `halted` was removed 2026-12-02; decision 58's older-Core allowance stands (`found`, `left`, `halt_count` stay `Option`). **This unit:** the previous leg had made the code edits in both `058` worktrees and died before committing them; I re-read every hunk, re-gated them, and did the doc half. Core's `MemReadResponse` no longer has `halted` and its test asserts the key is absent. core-client drops the field (an older Core's `halted` is ignored on parse); `mem_read`'s text line comes from `found`: running gives "halted for N us and let run again", halted gives "already halted, left halted", and an answer with no `found` says Core did not say what state it found. The tool description loses its deprecation sentence. Doc rows dropped in `embarch-core/interfaces/hardware.md` and `embarch-api/interfaces/tools-build-flash.md`; decision 82's original "the words, `halted`, `halted_us`" stays as history under 83's amendment. Landed in order: Core, then api (whose client still parses either Core), then docs; `atlas/110` had already moved the atlas off the field.
**Merged:** `agent/suite/058-remove-cores-deprecated-halted-field-after-its-date` (code `embarch-core` `721e586`, code `embarch-api` `aa3849e`, both ff; doc `2aaabcfb`). Gate on the merge result: `embarch-core` `cargo build`, `test` (677 passed), `clippy --all-targets -D warnings` green; `embarch-api` `--workspace` build, test and clippy green; `check-docs.py` 12/12; client names clean on both code trees.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of Core. One `mem_read` against an enrolled running core, then one against a core halted by a debugger: the text line says "let run again" and "left halted" respectively, and the JSON carries no `halted` key. Unit tests only so far.
**Budget:** PROCEED in burndown (5-hour 31%, weekly 90% at the last reading).
**Least sure about:** the other direction of compatibility, which the reviewer pointed out: an `embarch-api` built before `aa3849e` required `halted: bool`, so it fails to parse a Core at `721e586`'s `mem-read` answer. That is the one-release window decision 97 announced, not something decision 58 covers, but it means a Core deploy carrying this should ship with an api at or after `aa3849e`.

---

## 2026-12-02 04:41 — ui/133 the-saved-bench-delete-route-refuses-a-path-that-is-not-a-slug

**Decided:** nothing suite-wide, no new decision. **This unit:** split from EMB-611 this leg. `DELETE /api/topology/profiles/{slug}` no longer slugifies its path: it goes through the `/api/bench` routes' own `path_slug` (now `pub(crate)`), so `Bench-A`, `bench a` and `../bench-a` answer `400` and delete nothing, and a slug deletes as before. The task said an existing test pinned the slug delete; the worker found none, so its new test covers both halves. `open/bench.md`'s bullet is gone; no spec or interface text described the route.
**Merged:** `agent/ui/133-the-saved-bench-delete-route-refuses-a-path-that-is-not-a-slug` (code `0d98045`, ff on `embarch-ui`; doc `555f514b`, cherry-picked onto `3a11f523`). Gate on the merge result: `cargo build`, `test` (362 passed), `clippy --all-targets -D warnings` green; `check-docs.py` 12/12; ownership green on both branches; client names clean.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED in burndown at dispatch (5-hour 31%, weekly 90%, wave 6, a wave of 2).
**Least sure about:** nothing specific to this unit; the reviewer tied it to `saved-benches.md`'s "never slugified into another bench's name" and decision 49's lock and `409` still run after the new check.

---

## 2026-12-02 04:40 — topology/075 core-served-errors-name-a-fix-that-works-while-core-runs

**Decided:** fix forward rather than revert on the reviewer's finding (EMB-640, below), because the old text it would restore named commands that refuse while Core runs, which is the bug this unit fixed; EMB-640 is in Fleet Ready for the next leg. No new numbered decision. **This unit:** split from EMB-613 this leg. Every message built in `src/hardware/` (`NotEnrolled`, the two probe-not-enrolled contexts, `NotFound`'s zero-ports lead-in and its three excluding-rule arms, the ambiguous-detection `bail!`, the VCOM-guess warning) now names `embarch-api enroll-probe` / `dev-bench-link`, their MCP tools, the UI's Topology tab, or `embarch status`, instead of an `embarch-topology` subcommand that refuses while Core answers (decision 28). Decision 27's zero-ports paragraph and `open.md`'s `NotFound` bullet say `embarch status`. A test helper asserts no rendered message names a refused subcommand. The two probe-not-enrolled `with_context` strings in `validate.rs` are not rendered by a test (they need a failing enrollment lookup); the others are.
**Merged:** `agent/topology/075-core-served-errors-name-a-fix-that-works-while-core-runs` (code `50df03e`, ff on `embarch-topology`; doc `3a11f523`, cherry-picked onto `6838ea60`). Gate on the merge result: `cargo build`, `test`, `clippy --all-targets -D warnings` green under the defaults, `--no-default-features --features software,wire` and `--no-default-features --features hardware`; `check-docs.py` 12/12; ownership green on both branches; client names clean. The worker's report was the single word "pending"; both branches were pushed with commits, so I landed it by the presence rule and gated it myself.
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-640
**Hardware debts:** none.
**Budget:** PROCEED in burndown at dispatch (5-hour 31%, weekly 90%, wave 6; two scopes free of `suite/058`'s repos, so a wave of 2).
**Least sure about:** fixing forward. EMB-640 is real (checked: `dev-bench-link` has no clear for a declared serial or interface, in `embarch-api` or Core), so the `DeclaredSerial`/`DeclaredInterface` arms now offer a clear that does not exist, and decision 27's body still names `--clear-serial`/`--clear-interface`; nothing clears a declaration while Core runs, so the full fix is a cross-repo `dev-bench-link` clear (api and Core) or a reword, and that is EMB-640's call.

---

## 2026-12-02 04:26 — atlas/110 the-live-read-names-its-halt-from-found-not-the-deprecated-halted

**Decided:** nothing suite-wide, no new decision. **At leg start, at `7b9b1804`:** the previous leg stopped after its 01:03 `leg-waiting` tick with no `leg-end` (the channel's 02:15 post says the usage gate went to HOLD; the dead man's 03:30 post says the fleet could run and was not). It left `atlas/110` finished and pushed but not landed, and `suite/058` claimed with its own hands' edits uncommitted in `.worktrees/embarch-core/058-…` (`src/live.rs`) and `.worktrees/embarch-api/058-…` (core-client, `tools.rs`, `tests/live_log_cli.rs`). I landed `atlas/110` by the presence rule and kept both `058` trees untouched for this leg's last unit; its window (ts `1796195474.389819`) closed 00:41 with no reply. Fleet Ready now holds 41 issues plus 9 waiting on blockers, against none at 00:10. **This unit:** the atlas's live-read line now comes from `found` ("halted N us and let run" for running, "already halted, left halted" for halted), an older Core's `halted`-only answer still reads, and an answer with neither says the halt state is unknown. **Also in this unit:** `check-client-names.py --suite --history` clean on every repo (the day's first unit did not record running it).
**Merged:** `agent/atlas/110-the-live-read-names-its-halt-from-found-not-the-deprecated-halted` (code `3893e3d`, ff on `embarch-atlas`; doc `8b7e5dc8`, cherry-picked onto `7b9b1804`). Gate on the merge result: `pytest` 1059 passed, 3 skipped, `test_public_guard` ran; `check-docs.py` 12/12; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED in burndown at leg start (5-hour 14%, weekly 89%, wave 6; burndown until 06:00, the weekly reset).
**Least sure about:** reading the previous leg's stop as a usage HOLD from the channel's 02:15 post alone; nothing in its log says what it was doing at 01:03, so I treated the `058` edits as unreviewed work and will re-gate all of them.

---

## 2026-12-02 00:19 — chat/054 compact-chat

**Decided:** nothing suite-wide, no new decision. **At leg start, at `611a834f`:** burndown latched (armed 00:08, until 06:00, weekly 80%); no Fleet Ready issues; `finish` moved nothing; no claims, worktrees or fragments to recover. Refill fired on depth and spread (1 dispatchable, one scope). Since the 2026-11-27 05:40 sweep the only source change was the owner's `embarch-chat/open.md` (decision 125's line dropped); I re-read `collect-open-questions.py` (201 items) and every item is still hardware-gated, an owner call or trigger-gated, so nothing was filed. Spread sweep: nothing filed (2026-12-02 00:10). **`suite/058` unparked by its date** (2026-12-01) and was announced and parked (ts `1796195474.389819`, 00:11, no `--action`); it is this leg's last unit once its window closes at 00:41. Bench tasks `api/059` and `dev-bench/038` held: burndown takes no bench work. `dev-bench/052` and `umbrella/127` stay parked (not due until 12-10 and 12-18); both look payable by a verbatim split (`spec/pd-bench.md`, `open/install-core.md`) when their dates come. **This unit:** decisions 89 and 90's bullets moved verbatim from `embarch-chat/spec.md` §2 to a new `spec/cli-lines.md`, one pointer bullet left; `spec.md` 9,397 to 8,947 B, out of reserve. Every `Must not delete:` item survives (125's expired sign-in, 101, 103, 105, 106, 109, 122). **The human question, the worker's answer:** yes; the moved bullets are edge detail and §3's invariant still cites 89. **Also in this fold:** the 2026-11-27 day folded (44 units, by the log folder; 178 SHAs, 44 reviewer lines, 13 debt lines checked by `--apply`), and `suite/features.md` reassembled, picking up the owner's two committed chat rows (decisions 94 and 125) that nothing had assembled.
**Merged:** `agent/chat/054-compact-chat` (doc only, `dadd3216`, ff from `254e8112`; no code branch, the embarch-chat worktree untouched). `check-docs.py` 12/12 on the merge result; ownership green; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED in burndown at dispatch (5-hour 36%, weekly 80%, wave 6; one scope, so a wave of 1); PROCEED at this fold (5-hour 44%, weekly 81%).
**Least sure about:** reassembling `suite/features.md` with two rows the owner wrote but never assembled; the fragments are on `main`, so the assembler is mechanical, but the rows land under this fold's commit rather than his.

---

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
