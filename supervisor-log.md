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

## 2026-12-04 17:24 — umbrella/141 ci-runs-the-tests-and-clippy

**Decided:** not to land it. The worker added `Test` (`cargo test --locked`) and `Clippy` (`cargo clippy --all-targets -- -D warnings`) steps to `build-check.yml`'s Linux x86_64 leg only; both pass locally (507 tests). Its branch run (https://github.com/gabrieltetar/embarch-umbrella/actions/runs/47452460819) is red on the tree: `setup::tests::token_path_translates_for_a_windows_core_seen_from_wsl2` reads the real Windows host's `%ProgramData%` through `embarch_topology::machine_data_dir`, which a Linux runner lacks (506 passed, 1 failed), and Clippy was skipped behind it. The task's Done-when requires a green branch run, and landing would turn every `main` push red, so the task is `blocked` with `Unparks when: EMB-672 lands and a build-check run on the branch is green`; the worker filed EMB-672 (Fleet Ready, umbrella) for the test. **Filed by me:** EMB-674 (Backlog, the owner's): the `aarch64-apple-darwin` leg on `macos-14` ends `cancelled` on every `main` push (umbrella/138, 139, 140) and failed in one second on the branch with "configuration 'macos-14-arm64-us-default' is not supported", so this repo's Build check never completes green; cause unknown, so not a fleet task.
**Merged:** nothing. Kept: `agent/umbrella/141-ci-runs-the-tests-and-clippy` pushed in `embarch-umbrella` (`d39ed86`) and `embarch-doc` (`d7c1f81c`, with the `status.d/umbrella-ci-tests.md` and `changelog.d` fragments, unfolded and not on `main`); the task file's Blocked section says how to resume. Worktrees removed. Only the task file's `blocked` state lands, in this fold.
**Blocked:** `agent/umbrella/141-ci-runs-the-tests-and-clippy` — CI red on a host-dependent test (EMB-672); task `blocked`, branches kept for the resume.
**Reviewer:** skipped (nothing merged; the unit is blocked).
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 66%, weekly 53%, wave 6).
**Least sure about:** whether the right call was to land the workflow red, since the task also says a tree red is "reported, not papered over"; I read its Done-when (a green branch run) as the bar, and a red `main` on every umbrella push as the larger cost.

---

## 2026-12-04 17:22 — ui/149 open-md-records-that-setup-installs-the-service

**Decided:** nothing; the call is the owner's (EMB-632, option 1), built by `umbrella/140`. **This unit:** `embarch-ui/open.md` loses "nothing installs `embarch-ui.service` but a hand-run install" and the release-archive question; one bullet replaces both, stating the settled fact (the archive stays at three binaries, so setup installs the UI's service only where the binary is already found, `embarch-umbrella` decision 14, never run on a real machine) and keeping the first-non-owner walk of the studies guide as its trigger. Decision 101 (`decisions/launcher.md`, 73 B of per-decision headroom before the edit, trimmed to fit) and `spec.md`'s service paragraph now say `embarch setup` runs `service install` when it finds the binary, and 101 names `setup --uninstall`. The worker's edit pushed `spec.md` into reserve (9,077 of 10,240 B) and it filed `tasks/ui/152` (due 2026-12-18, `In flux: no`); `ui` now holds two compaction debts, `151` and `152`. Docs only.
**Merged:** `agent/ui/149-open-md-records-that-setup-installs-the-service` (no code commit, the pushed `embarch-ui` branch is empty at `3f432a9`; doc `53550d06`, rebased in its unit worktree onto the `promptu/031` fold, then ff). `check-docs.py` 12/12 on the merge result; ownership green on both branches (the worker could not run `--code-repo`; I did, 0 paths); client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 66%, weekly 53%, wave 6).
**Least sure about:** the open.md bullet and the spec sentence omit decision 14's "not Linux" skip (the reviewer's note, an omission rather than a contradiction); left as is, since the service is a systemd user unit and the UI runs nowhere else today.

---

## 2026-12-04 17:21 — promptu/031 forks-f6-to-f10-are-decided

**Decided:** nothing suite-wide; the decisions are the owner's (EMB-629, option (a) for each). **This unit:** `embarch-promptu` decision 49 (`decisions/memory.md`) records F6 to F10 as decided on 2026-12-04, each as built (auto memory only; labels checked on every write; warnings to Claude only; one menu entry per `## ` section; 24-bit ids accepted). `docs/forks.md` heads F6 to F10 "decided: (a)" with a dated line each, the section is renamed "Decided on 2026-12-04 (F6–F10)", and the header says no step 1 fork is open. `open/steps-1-3.md` loses the "six forks wait" bullet (F5 with it), `open.md`'s index and `spec/status.md` follow. `docs/contract.md`'s three "forks L1–L22" cites now read L2–L17, L20 and L22 (the `promptu/030` reviewer's carry-over). **Corrected at the fold, on the reviewer's finding EMB-673:** the worker's edit stripped "— *provisional default.*" from 29 option lines in `docs/forks.md`, 24 of them in forks still open (W, S and P forks), against the file's own rule that an open fork's default is marked, and left broken sentences on the F5 to F10 lines. I restored the file from `6de0dc3` and reapplied only the decided headings and lines (supervisor commit `7ea575a`, 32 marks back); F6 to F10 keep their marks as F5 already did. EMB-673 closed to Done with that SHA.
**Merged:** `agent/promptu/031-forks-f6-to-f10-are-decided` (code `f69714d` then the supervisor's `7ea575a`, both ff to `embarch-promptu` main, the owner's checkout fast-forwarded; doc `dba5c278`, rebased in its unit worktree onto the `topology/079` fold, then ff). On the code tip: `cargo build`, `cargo test`, `cargo clippy --all-targets -- -D warnings` green (the code change is two Markdown files); `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree after `7ea575a`.
**Blocked:** nothing.
**Reviewer:** 1 finding — EMB-673
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 66%, weekly 53%, wave 6).
**Least sure about:** keeping the marks on F6 to F10 follows F5's precedent in the same file rather than the worker's reading of the task ("marked decided"); the decided heading and the dated line carry the decision either way.

---

## 2026-12-04 17:18 — topology/079 declared-link-messages-name-the-clear

**Decided:** nothing suite-wide; no new decision. **At leg start, at `c4fd1a2a`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 66%, weekly 53%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. Ledger: nothing overdue (`ui/151`, `umbrella/142` both due 2026-12-18). **Fleet Ready held 12 unsplit issues**, the 11 the last leg named plus EMB-598; none split before dispatch, because the queue already held four scopes for a four-unit leg. Refill not owed (7 dispatchable across 4 scopes, wave 4), so no sweep. Claimed four (`93a498c6`, `0799ed14`, `257db3dc`, `4ba8f41b`), one foreground wave of four (`promptu/031`, `topology/079`, `ui/149`, `umbrella/141`), all reported. **This unit:** the `DeclaredSerial` and `DeclaredInterface` arms of `NotFound`'s `Display` (`src/hardware/port.rs`) no longer say Core has no clear; each names `embarch-api dev-bench-link --clear-serial`/`--clear-interface` (MCP `dev_bench_link` `clear_serial`/`clear_interface`) while Core runs and `embarch-topology set-dev-bench-link` with the same flag while it does not. The two pinning tests assert both commands and drop `assert_no_core_blocked_fix`, which forbids any `set-dev-bench-link` text; the helper still guards the other message tests. Decision 27 (`decisions/link-declares.md`) amended; decision 28 (`decisions/enrollment.md`) loses its stale "no Core-side equivalent" sentence. Last task of EMB-641; its landing lets EMB-298 (blocked by EMB-641) split.
**Merged:** `agent/topology/079-declared-link-messages-name-the-clear` (code `b30181d`, ff to `embarch-topology` main, the owner's checkout fast-forwarded; doc `86eaf179`, ff). Shared crate, diff read before merging (message text and two tests only). On the code tip: `cargo build`, `cargo test`, `cargo clippy --all-targets -- -D warnings` green under default features, `--no-default-features --features software,wire` (core-client's set) and `--features hardware` (Core's set; 135 tests); `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start and dispatch (5-hour 66%, weekly 53%, wave 6).
**Least sure about:** the reviewer notes decision 28's 2026-11-24 amendment has the topology CLI refuse every store write while a registered Core service exists, running or not, so "while it does not [run]" can point at a command that refuses when Core is registered but stopped; judged an imprecision, not filed.

---

## 2026-12-04 17:03 — umbrella/140 setup-installs-the-ui-service

**Decided:** nothing suite-wide; the direction is the owner's (EMB-632, option 1). **This unit:** `embarch setup` locates `embarch-ui` as decision 58 locates the desk (`EMBARCH_UI_BIN`, `PATH`, the install directory) and runs `embarch-ui service install` as a named step after the desk's, skipped by name when the binary is not found or the host is not Linux (the worker's addition: the UI's service is a systemd user unit), nothing under `--dry-run`; a failed step makes setup exit 1. `--uninstall` runs `service uninstall` after the desk's and before the binary is deleted. `SUITE_BINARIES` stays three. Six unit tests through the mock `Runner`; nothing ran on the real machine. Decision 14 (`decisions/install.md`) amended, `spec/commands.md` rows, a `features.d` row. The worker spent the reserve on `decisions/install.md` (11,106 of 12,288 B) and filed `tasks/umbrella/142` (due 2026-12-18, `In flux: no`). Its landing unparks `ui/149` in this fold.
**Merged:** `agent/umbrella/140-setup-installs-the-ui-service` (code `26881a4`, ff to `embarch-umbrella` main, the owner's checkout fast-forwarded; doc `9b40ca1b`, rebased in its unit worktree onto the `promptu/030` fold, then ff). On the code tip: `cargo build`, `cargo test`, `cargo clippy --all-targets -- -D warnings` green; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** on a machine with `embarch-ui` installed, `embarch setup` leaves `embarch-ui.service` enabled and running, and `embarch setup --uninstall` removes it. Not a board; the owner's machine.
**Budget:** PROCEED at dispatch (5-hour 55%, weekly 52%); PROCEED at this fold (5-hour 64%, weekly 53%), wave 6.
**Leg end, to carry:** four units, the cap, all landed: `api/254`, `ui/148`, `promptu/030`, `umbrella/140`. EMB-671 and EMB-618 Done. Dispatchable for the next leg, one per scope: `topology/079` (EMB-641's last step), `promptu/031` (EMB-629, now also carrying `docs/contract.md`'s three "L1–L22" cites), `ui/149` or `ui/150` or `ui/151` (one per wave), `umbrella/141` or `umbrella/142`. `ui/150` and `umbrella/141` each drop a `status.d` fragment for `suite/decisions/tooling.md` decision 2, which is the supervisor's to fold; they can land in either order. **Fleet Ready still holds 11 unsplit issues** from this leg's read (EMB-398 ui, EMB-296 study-designer, EMB-631 dev-bench, EMB-313 core, EMB-300 api, EMB-616/614/612 desk, EMB-623/621/619 chat) plus EMB-598 (api) that arrived during the leg; EMB-301, EMB-298 and EMB-309 wait on blockers. Still parked, unchanged: bench `api/059`, `dev-bench/038` (neither role attached at 16:24); `core/119`, `dev-bench/039` on hardware; `api/029`, `outpost/002`, `study-designer/007`, `ui/007` on the owner's word; `api/188` on the ET54 command; `atlas/097` to `099` on the owner. The 07:48 dream (ts `1796395744.967759`) is still unanswered. `status.d/os-roadmap-embarch-os.md` (the owner's) still unfolded. `check-ownership.py --supervisor` names `embarch-analog-capture-proposal.md` as unclassified; it predates this leg, and classifying it is the owner's.
**Least sure about:** `api/254`'s compatibility fix was my own code on a worker's branch, judged trivial and in scope; it is gated and reviewed, but it is the one place this leg wrote code.

---

## 2026-12-04 17:01 — promptu/030 step-5-plan-choices-1-18-19-21-are-withdrawn

**Decided:** nothing; the withdrawal is the owner's (EMB-618, option 2). **This unit:** `embarch-promptu/docs/forks.md` drops the four placeholder forks L1, L18, L19 and L21 for one line in the step 5 intro saying they were withdrawn on 2026-12-04 and nothing is built on them; its step list reads L2–L17, L20, L22. `embarch-promptu/open.md` loses the step 5 bullet; `spec.md` and `spec/status.md` now cite L2–L17, L20 and L22 (18 choices). Docs only in both repos. **Carried at the fold:** the reviewer found `docs/contract.md` still cites "forks L1–L22" three times; not a contradiction, so I added it to `tasks/promptu/031`, which edits the same file set next.
**Merged:** `agent/promptu/030-step-5-plan-choices-1-18-19-21-are-withdrawn` (code `6de0dc3`, ff to `embarch-promptu` main, the owner's checkout fast-forwarded; doc `156f6164`, rebased in its unit worktree onto the `ui/148` fold, then ff). On the code tip: `cargo build`, `cargo test`, `cargo clippy --all-targets -- -D warnings` green; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 55%, weekly 52%, wave 6).
**Least sure about:** nothing specific; the worker's spec edits went one step past the task's two files, and they are what keeps `embarch-promptu/` from citing the withdrawn forks as open.

---

## 2026-12-04 16:59 — ui/148 live-study-re-reads-when-a-snapshot-arrives-finished

**Decided:** nothing suite-wide; the worker's `embarch-ui` decision 117 (`decisions/live-study.md`). **This unit:** when `lsOpenStudy`'s record read sees the job running, it sets `lsRecordReadMidRun`; `lsApplySnapshot` then calls `lsOnFinished` for a snapshot carrying `finished: true`, so a run that ended between the record read and the attach gets the post-run re-read a `status` frame already gave. `tests/browser/drive_snapshot_finished.py` delays the browser's own `EventSource` until the stub's run has ended and counts record reads: 2 with the fix, 1 without. **Corrected at the fold:** the reviewer found decision 117 claimed a finished `status` frame after the snapshot does not read again; the `status` path calls `lsOnFinished` ungated, so it does, idempotently under decisions 60 and 33. I rewrote that clause to say so (shorter, the file is in reserve). The worker spent the reserve on `decisions/live-study.md` (326 B left) and filed `tasks/ui/151` (due 2026-12-18, `In flux: no`, the worker's read).
**Merged:** `agent/ui/148-live-study-re-reads-when-a-snapshot-arrives-finished` (code `3f432a9`, ff to `embarch-ui` main, the owner's checkout fast-forwarded; doc `d67b6f0c`, rebased in its unit worktree onto the `api/254` fold, then ff). On the code tip, built against `embarch-api` `8b8eb3d`: `cargo build`, `cargo test`, `cargo clippy --all-targets -- -D warnings` green, which also proves `api/254`'s compatibility wrapper from the consumer side; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 55%, weekly 52%, wave 6).
**Least sure about:** I did not re-run the browser script myself (`gate.md` does not include them); the fix-fails-without claim rests on the worker's run.

---

## 2026-12-04 16:56 — api/254 dev-bench-link-clears-a-declared-serial-or-interface

**Decided:** nothing suite-wide. **At landing, on the worker's behalf:** the worker widened the shared crate `embarch-core-client`'s `set_dev_bench_link` from four arguments to six, and `embarch-ui` calls it with four in two places (`src/topology.rs`, `src/bench/live.rs`), so ui's `main` would have stopped compiling the moment `embarch-api` moved. I kept the four-argument `set_dev_bench_link` as a wrapper and put the six-argument form under `set_dev_bench_link_facts` (supervisor commit `8b8eb3d` on the worker's branch; the bearer-token sweep test now calls the new name), and amended decision 131's sentence to say so. **At leg start, at `8b573381`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 50%, weekly 51%, wave 6). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. Ledger empty, no file in reserve. **Fleet Ready held 15 issues**, all owner-answered or long-standing; this leg split four (`ff51823f`, announced ts `1796426828.528839`): EMB-618 as `promptu/030`, EMB-629 as `promptu/031`, EMB-632 as `umbrella/140` plus `ui/149` (blocked on it), EMB-633 as `umbrella/141` plus `ui/150`, each CI task dropping a `status.d` fragment for `suite/decisions/tooling.md` decision 2 (every sibling repo is public, checked with `gh repo view`). Refill not owed after the split (7 dispatchable across 4 scopes), so no sweep. One foreground wave of four (`api/254`, `ui/148`, `promptu/030`, `umbrella/140`), claims `5bc651d7` to `9d1d7af4`, all reported. **This unit:** `dev-bench-link --clear-serial`/`--clear-interface` and the MCP tool's `clear_serial`/`clear_interface` send Core's clears (decision 171); a fact both set and cleared is refused locally; the success JSON reports all three clears. Its landing unparks `topology/079` in this fold.
**Merged:** `agent/api/254-dev-bench-link-clears-a-declared-serial-or-interface` (code `8b8eb3d`, ff to `embarch-api` main, the owner's checkout fast-forwarded; doc `804e3747`, ff). On the code tip: `cargo build`, `cargo test` (58 suites ok), `cargo clippy --all-targets -- -D warnings` and the same for `-p embarch-core-client` green; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 50%, weekly 51%) and dispatch (5-hour 55%, weekly 52%), wave 6.
**Least sure about:** the wrapper leaves `embarch-core-client` with two methods for one route; the cleaner end state is `embarch-ui` moving to `set_dev_bench_link_facts` and the wrapper going, which is a `ui` unit, not filed.

---

## 2026-12-04 16:21 — suite/068 analog-start-header-carries-samples-per-block

**Decided:** **suite-wide, on the owner's behalf: the analog start header's wire format moves to `EAH2`**, announced 14:42 (ts `1796420550.151299`) by the 15:20 leg, window closed 15:12 with no reply, thread polled again at 15:36, 15:55 and 16:18, still silent. `EAH2` = the `EAH1` fields, then `samples_per_block` u16 at offset 71, then the CRC over 73 bytes (77 total); `EAH1` (75) still decodes with `samples_per_block: None`. The magic is the version, so no wire schema version moved (the samples link is not the postcard wire). The shared crate's constants are renamed per magic (`START_MAGIC_EAH2`/`_EAH1`, `START_HEADER_EAH1_BYTES`/`_EAH2_BYTES`, `MAX_START_HEADER_BYTES`, plus `start_header_len`), so any consumer slicing by the old length fails to compile rather than misreading. **A header that disagrees with the study's declared samples per block is refused wherever a channel mismatch already was**: `verify_blocks`, Core's tap (`refused_header`, blocks after it still decode), `export-audio` (new `HeaderFrames` error naming both). The UI's post-run trace takes an `EAH2` capture's value with no scan and reports `layout_verified: true`; `EAH1` keeps the scan and the 256 fallback. Study-designer decision 114; consumer lines in core `decisions/streams.md`, api `decisions/audio-export.md`, dev-bench `spec/analog.md`. Done by the supervisor's own hands per protocol §8, sequenced shared crate first, every consumer gated against the new crate (sibling links pointed at the study-designer unit worktree during the pass, restored after) before any landed, then all five landed within a minute; the owner's five main checkouts fast-forwarded with them.
**Merged:** `agent/suite/068-analog-start-header-carries-samples-per-block` in six repos, ff each: `embarch-study-designer` `935a7c1`, `embarch-core` `87be7c9`, `embarch-api` `4a344cd`, `embarch-ui` `9494a4a`, `embarch-dev-bench` `a9b7379`, doc `26cee0b7`. Gates: study-designer `cargo build`/`test`/`clippy --all-targets -D warnings` under default, `--all-features` and each consumer's feature set (alloc; alloc,reducers,hil-test; std,reducers,hil-image,hil-test; study-ui,gatt-extract,eap-parse), green; core 705 passed (2 new), api and ui green with clippy, ui 383 passed (1 new); dev-bench native_sim `app/tests/analog_stream` 11/11 via twister (fixtures regenerated by running study-designer's `encode_start_header`); `check-docs.py` 12/12 on the merge result; client names clean in all five code worktrees.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** one analog session on a dev bench flashed with a build after `a9b7379`: Core's tap shows a `Header` event (no `refused_header`), and the UI's post-run trace for it reports `samples_per_block` 256 with `layout_verified: true`; `export-audio` on it succeeds. The nRF build of `embarch-dev-bench` was not made, only the native_sim test build. Native Windows build of `embarch-core` (per `gate.md`).
**Budget:** PROCEED at the unit's start (5-hour 42%, weekly 50%).
**Leg end, to carry:** four units, the cap: `api/253`, `desk/050`, `ui/147`, `suite/068`; EMB-657 and EMB-603 Done, EMB-651 should move to Done at this fold's `finish`. Dispatchable for the next leg: `api/254` (EMB-641; its landing unparks `topology/079`) and `ui/148` (EMB-671, split this leg). Refill will fire on depth and spread; this leg's delta sweep is the `Spread sweep` line in the `api/253` entry. Still parked, unchanged: bench `api/059`, `dev-bench/038` (neither role attached at 15:36); `core/119`, `dev-bench/039` on hardware; `api/029`, `outpost/002`, `study-designer/007`, `ui/007` on the owner's word; `api/188` on the ET54 command; `atlas/097` to `099` on the owner. The 07:48 dream (ts `1796395744.967759`) is still unanswered. `status.d/os-roadmap-embarch-os.md` (the owner's) still unfolded. `check-ownership.py --supervisor` names `embarch-analog-capture-proposal.md` as a top-level doc in neither `fleet.toml` list; it predates this leg, and classifying it is the owner's.
**Least sure about:** twister ran under the Python venv an earlier dev-bench build recorded in its own CMake cache, which lives in a client workspace; I only executed its interpreter, wrote nothing there, but it is outside the suite and the dev-bench `CLAUDE.md` names no venv. Also, I applied the study-designer edit with an inline Python heredoc that wrote the file, which `.claude/leg.md` forbids (Edit/Write only); it ran without a prompt, and I used Edit for everything after.

---

## 2026-12-04 15:54 — ui/147 decision-101-names-the-wsl-keep-alive-task

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-ui` decision 101 (`decisions/launcher.md`) now says lingering keeps the user manager up only while something holds the WSL instance, and that on WSL the `EmbArch WSL keep-alive` logon task `embarch setup` registers is what holds it, citing `embarch-umbrella` decision 78. `spec.md`'s service paragraph gains "(WSL: keep-alive task, umbrella 78)"; the worker's longer wording pushed `spec.md` into the size reserve, so it kept the short form (about 1,230 B left). With `desk/050` landed this closes EMB-603's two doc tasks. Docs only.
**Merged:** `agent/ui/147-decision-101-names-the-wsl-keep-alive-task` (no code commit, the pushed `embarch-ui` branch is empty at `765c72c`; doc `51eea210`, rebased in its unit worktree onto the `desk/050` fold, then ff). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 37%, weekly 50%, wave 6).
**Least sure about:** the spec's one-line parenthetical is terse enough that a reader may need decision 101 to understand it; that is the size reserve's trade, not a defect.

---

## 2026-12-04 15:53 — desk/050 decision-27-names-the-wsl-keep-alive-task

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-desk` decision 27 (`decisions/service.md`) now says that under WSL the instance stops once no Windows process holds a `wsl.exe` session, that lingering cannot prevent it (measured 2026-12-01), and that the `EmbArch WSL keep-alive` logon task `embarch setup` registers is what keeps the desk's user service up, citing `embarch-umbrella` decision 78. `access-point#56` (15 B over its per-decision limit) not touched. Docs only.
**Merged:** `agent/desk/050-decision-27-names-the-wsl-keep-alive-task` (no code commit, the pushed `embarch-desk` branch is empty at `7923ab6e`; doc `a1fba16c`, rebased in its unit worktree onto the `api/253` fold, then ff). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 37%, weekly 50%, wave 6).
**Least sure about:** nothing specific to this unit; the "lingering cannot prevent it" claim is the owner's 2026-12-01 measurement as umbrella decision 78 records it, not re-measured.

---

## 2026-12-04 15:51 — api/253 flash-output-names-reset-when-the-image-is-not-started

**Decided:** nothing suite-wide; the remedy (output names `reset`, Core unchanged) was decided by the 15:20 leg and carried in the task. **At leg start, at `dc53f826`:** no claims, no unit worktrees, nothing mid-merge, no stop marker; fresh leg worktree. Budget PROCEED (5-hour 37%, weekly 50%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. Ledger empty, no file in reserve. **Fleet Ready held EMB-671**, split as `ui/148` (`654b68ea`), `filed`, announced (ts `1796423862.118619`); not dispatched this leg. **`suite/068`'s thread (ts `1796420550.151299`) had no reply at 15:36, 54 minutes after the announcement**, so this leg runs it as its last unit. Refill fired spread-only (3 scopes: api, desk, ui). The newest `Spread sweep: nothing filed` line is 2026-12-03 14:58 and sources moved since, so I swept the delta: the 07:48 leg read every source in full, and the only source commits since are `4c8bb3ed` (umbrella/139's owner hardware debt in `embarch-umbrella/open.md`) and `54fb49a9` (core/218's own edit); roadmap and reversals unchanged. Neither is fleet work.
Spread sweep: nothing filed (2026-12-04 15:36)
Claimed three (`dff1a935`, `580f624b`, `f2661465`), one foreground wave of three, all reported. **This unit:** `flash` and `build-and-flash`, CLI and MCP, add `"next_step": "reset"` and a text line naming `reset <project>` when the target chip starts with `nrf54l`, the family Core routes to the vendor tool. Core's flash response names no programmer, so the chip prefix stands in; decision 164 (`decisions/flash-address.md`) says a `programmer` field in Core's response would make it exact and names the rejected Core-side reset. Other chips' output unchanged, pinned by `tests/flash_next_step.rs` against a mock Core.
**Merged:** `agent/api/253-flash-output-names-reset-when-the-image-is-not-started` (code `dd32da6`, ff to `embarch-api` main; doc `50a3a83b`, ff). On the code tip: `cargo build`, `cargo test`, `cargo clippy --all-targets -- -D warnings` green; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** on an nRF54L15 board, `embarch-api flash <project>` prints the `reset` line and `next_step`, then `reset <project>` starts the image (BLE advertiser seen within 5 s); once more with `build-and-flash`; a non-nRF54L board shows neither.
**Budget:** PROCEED at leg start and dispatch (5-hour 37%, weekly 50%, wave 6).
**Least sure about:** the reviewer notes decision 164 cites `embarch-core` decision 32 for Core resetting an STM32 after a probe-rs flash, and decision 32 is about `erase`; a loose citation, no behaviour change, left for the next api unit that touches that file.

---

## 2026-12-04 15:34 — ui/146 live-study-post-run-browser-checks-pass-on-the-stub

**Decided:** nothing; no decision in any sub-project. **This unit:** the break was in the test stub, not the tab. embarch-ui follows every running study from its own start, so the stub's timer-driven run finished (about 2 s) and reset (about 7 s) before the scripts clicked it (6 to 8 s); the tab then attached to a session already `finished` and no `status` frame reached `lsOnFinished`. `tests/browser/stub_core.py` now holds the running study's last step and terminal status until the UI first reads that study's `/log` (what opening it in the tab does), then finishes; 120 s if nothing opens it. `tests/browser/README.md`'s example config gains `person_token`, without which the UI gets 401 from the stub and every list is empty. No UI code change, no spec or decision change. The worker reports `drive_table_refresh.py`, `drive_race.py`, `drive.py`, `drive_prompt.py`, `drive_live_analog.py`, `drive_time_chart_caps.py` and `drive_payload_mode.py` passing on their own ports against a fresh stub and UI. **Follow-on filed by the worker:** EMB-671 (Fleet Ready), a real race in `lsApplySnapshot`: a record read while `running` and a session finished by attach leaves the tab on mid-run cards with no re-read. It also notes `drive_prompt_bench.py` writes a config without `person_token`, unrun and unchanged.
**Merged:** `agent/ui/146-live-study-post-run-browser-checks-pass-on-the-stub` (code `765c72c`, ff to `embarch-ui` main; doc `578df157`, rebased in its unit worktree onto the `umbrella/139` fold, then ff). On the code tip: `cargo build`, `cargo test`, `cargo clippy --all-targets -- -D warnings` green; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 13%, weekly 47%, wave 6); PROCEED at the last unit boundary (5-hour 32%, weekly 49%). Four units, the cap, all landed.
**Least sure about:** I did not re-run the browser scripts myself; `gate.md` does not include them, so the two checks passing rests on the worker's run, the reviewer judged the stub's hold cannot make them pass on its own, since without the UI's open the run ends at 120 s and the checks time out.
**Leg end, to carry:** Fleet Ready now holds EMB-671 (the worker's filing, unsplit; a natural `ui` unit). **`suite/068` (EMB-651, analog start header `EAH2` with `samples_per_block`) is announced and parked, ts `1796420550.151299`; its 30-minute window closed at 15:12 with no reply** as of 15:4x, so the next leg polls the thread once more and may run it as a unit of its own (cross-repo: study-designer, then dev-bench, then the readers). Dispatchable for the next leg: `api/253` (EMB-657, flash output names `reset`), `api/254` (EMB-641 api flags; same scope as 253, one per wave), `ui/147` and `desk/050` (EMB-603 doc lines). `topology/079` stays blocked on `api/254`. Still parked: bench `api/059`, `dev-bench/038` (neither role attached); `core/119`, `dev-bench/039` on hardware; `api/029`, `outpost/002`, `study-designer/007`, `ui/007` on the owner's word; `api/188` on the ET54 command; `atlas/097` to `099` on the owner. The 07:48 dream (ts `1796395744.967759`) is still unanswered; this leg's landings moved `origin/main`. `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded.

---

## 2026-12-04 15:32 — umbrella/139 setup-registers-the-wsl-keep-alive-task

**Decided:** nothing beyond the worker's decision 78; no suite-wide decision. The remedy is the owner's own (2026-12-01, in EMB-603). **This unit:** under WSL, `embarch setup` registers a Windows logon task `EmbArch WSL keep-alive` running `conhost.exe --headless wsl.exe -d <WSL_DISTRO_NAME> -e sleep infinity` for this user only, interactive and unelevated, no execution time limit, a second instance ignored, and starts a fresh registration at once; a task already present under that name (the owner's hand install) is adopted as it is. The script goes to `powershell.exe -NoProfile -NonInteractive -Command -` on stdin, so no quoting crosses a command line; query and delete use `schtasks.exe`. `--uninstall` ends then deletes it; `doctor` gains check 21, emitted under WSL only (warn `missing` with a fix naming `setup`, warn `unreadable` when `schtasks.exe` cannot run). Off WSL nothing runs and `doctor` still shows 20 checks. All command text is pinned by exact-text tests against a mock `Host`; nothing ran against the real machine. Decision 78 in `decisions/setup-reversal.md`; `spec.md`, `spec/commands.md`, doctor-chain row 21, `open.md` debt, a `features.d` row. Its landing unparked `ui/147` and `desk/050` in this fold.
**Merged:** `agent/umbrella/139-setup-registers-the-wsl-keep-alive-task` (code `690dfd6`, ff to `embarch-umbrella` main; doc `4c8bb3ed`, rebased in its unit worktree onto the `api/252` fold, then ff). On the code tip: `cargo build`, `cargo test` (501 passed), `cargo clippy --all-targets -- -D warnings` green; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** on the owner's Windows machine: native Windows build of `embarch-umbrella`; an unelevated `embarch setup` registers or adopts the task (unelevated `Register-ScheduledTask` for a logon trigger is assumed, not measured; if it needs elevation, setup exits 1); with the task running, every VS Code window closed for 2 minutes then reopened gives the same WSL boot id, `embarch-ui` not restarted and no `claude` process older than the reopen; `doctor` check 21 passes with the task and warns `missing` without it; `setup --uninstall` removes it.
**Budget:** PROCEED at dispatch (5-hour 13%, weekly 47%, wave 6).
**Least sure about:** the fleet's kill switch is closing VS Code, and once this task runs on the owner's machine WSL no longer stops with the last window, so cron jobs and user services keep running after it; the ops doc's kill-switch paragraph is the owner's and has not been re-measured. The owner's hand-installed task already has that effect today.

---

## 2026-12-04 15:29 — api/252 flash-resolves-a-relative-firmware-path

**Decided:** nothing beyond the worker's decision 163; no suite-wide decision. **This unit:** `flash --firmware-path` and `flash-dev-bench --firmware-path`, CLI and MCP, join a relative path onto the caller's working directory before the request leaves (`src/firmware_path.rs`); an absolute path is left alone. No existence check on the api side, since Core's refusal already names the file. No path translation was added: under `WslHost` and `Remote` the client already reads the bytes itself (decision 15), so a relative path only ever failed against a `Local` Core. Decision 163 in `decisions/flash-address.md`; `interfaces/tools-build-flash.md`'s `flash` row. `flash-dev-bench` had the same defect and was fixed with it. The decision notes that the MCP server's working directory is whatever the harness started it in, so an MCP caller should still prefer an absolute path.
**Merged:** `agent/api/252-flash-resolves-a-relative-firmware-path` (code `b85df1e`, ff to `embarch-api` main; doc `b9a78bf8`, rebased in its unit worktree onto the `core/219` fold, then ff). On the code tip: `cargo build`, `cargo test`, `cargo clippy --all-targets -- -D warnings` green; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** on a bench board, from a project's `source_path`, `embarch-api flash <project> --firmware-path <relative>` against a `Local` Core flashes instead of `Firmware does not exist`; once more with `flash-dev-bench --firmware-path <relative>`, and once against a WSL-host Core.
**Budget:** PROCEED at dispatch (5-hour 13%, weekly 47%, wave 6).
**Least sure about:** the MCP tool resolves against its server's working directory, which a caller does not choose; the remedy matches the issue's ask, but an MCP caller passing a relative path can still get a file it did not mean.

---

## 2026-12-04 15:20 — core/219 dev-bench-link-clears-a-declared-serial-or-interface

**Decided:** two remedies on the owner's behalf, no suite-wide decision. (1) EMB-657: `flash` output names `reset` on nrfutil-programmed targets; a Core-side reset after every flash is the rejected alternative (`api/253`). (2) EMB-651: the analog start header gains `samples_per_block` under a new magic `EAH2`, written by the firmware; rejected: Core serving the study's declared framing. That one is a cross-repo wire bump, filed as `suite/068`, **announced and parked at 14:42, ts `1796420550.151299`; its window closed 15:12** and no reply had arrived at 15:14; not run this leg (4-unit cap), so the next leg polls the thread and runs it. **At leg start, at `fc440e0d`:** no claims, no unit worktrees, nothing mid-merge, no stop marker, the 07:48 dream (ts `1796395744.967759`) unanswered, a 14:00 leg posted the quiet repeat and wrote no entry; fresh leg worktree. Budget PROCEED (5-hour 5%, weekly 46%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059`, `dev-bench/038` stay `open`. Ledger empty, no file in reserve. **Fleet Ready held seven issues**, split in `01715130` and announced (ts `1796420540.669719`): EMB-650 to `ui/146`; EMB-656 to `api/252`; EMB-657 to `api/253`; EMB-641 to `core/219`, then `api/254`, then `topology/079`; EMB-603 to `umbrella/139`, then `ui/147` and `desk/050` (the ops doc's kill-switch paragraph the issue names is the owner's; said so on the issue); EMB-651 to `suite/068`. **EMB-645 sent back to Backlog:** its fix already landed as `dev-bench/056` (`357264d`, under EMB-566); what is left is the owner's multimeter check on an nRF52840 DK. Refill fired spread-only; **sweep skipped**: the 07:48 leg's full sweep read every source and the only source change since is `core/218`'s own edit, and this leg's four slots were filled by four scopes. Claimed four (`a5b49e68`, `e39fffca`, `d8e99cec`, `10c54d61`), one foreground wave of four, all reported. **This unit:** `POST /dev-bench/link` takes `clear_serial` and `clear_interface` (`#[serde(default)]`), calling topology's clears under the same `hw_lock`; set-and-clear of one fact is a 400. Decision 171 (`decisions/probes.md`); `interfaces/topology.md` names the fields. Its landing unparked `api/254` in this fold.
**Merged:** `agent/core/219-dev-bench-link-clears-a-declared-serial-or-interface` (code `aef7c3a`, ff to `embarch-core` main; doc `120b8b6f`, ff). On the code tip: `cargo build`, `cargo test` (703 passed, 2 ignored), `cargo clippy --all-targets -- -D warnings` green; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** native Windows build of `embarch-core` (per `gate.md`); one live `POST /dev-bench/link` clear against a running Core, then a detection falling back to the probe's own serial.
**Budget:** PROCEED at leg start (5-hour 5%, weekly 46%, wave 6) and at dispatch (5-hour 13%, weekly 47%).
**Least sure about:** skipping the spread sweep on the 07:48 sweep rather than on a `Spread sweep: nothing filed` line, which is the letter of the rule; the reasoning is in this entry.

---

## 2026-12-04 07:48 — core/218 open-schema-key-item-names-the-one-condition-left

**Decided:** nothing; no decision in any sub-project. **At leg start, at `6c7efb7b`:** no claims, no unit worktrees, nothing mid-merge, no stop marker, no reply to the 2026-12-03 dream (ts `1796349511.082899`); fresh leg worktree. Budget PROCEED (5-hour 16%, weekly 44%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. Ledger empty, no file in reserve. Fleet Ready empty; `finish` moved nothing (EMB-334, EMB-136 still have open tasks). Refill owed on depth (0 dispatchable). **Sweep:** `collect-open-questions.py` read in full (204 items), roadmap Now/Next, the reversals index, looking for a class the 07:28 leg's sweep did not: an open item whose own trigger has partly fired. Found one and filed it (`7cbee7f2`): `embarch-core/open.md`'s old `/status` schema-key bullet listed three conditions, two of which already hold. Checked and not filed: `embarch-promptu/open.md`'s missing feature section is EMB-292 (Todo, the owner's, `scripts/`); its step-5 bullet's four choices are EMB-618 (Backlog); `embarch-topology/open.md`'s last bullet is a known limitation, which `DOC-COMPACTION.md` §2 says `open.md` holds; `suite/roadmap.md`'s rustfmt line still points at protocol §10, which moved to `gate.md` (one hop, left). **The 07:34 entry's least-sure item is settled:** the four `HelloAck.firmware_version` comments in `embarch-umbrella` are true, because the wire field in `embarch-study-designer/src/protocol.rs` is still named `firmware_version`; only Core's JSON key was renamed. **This unit:** the bullet now says the old key goes once a released Core serves `host_type_schema_version` (newest tag `v0.1.4`, 2026-08-23, predates decision 162), and that `embarch-core-client`'s `status()` and `embarch doctor` already read the new key with a fallback. Claimed `df0bb0bb`, one foreground worker.
**Merged:** `agent/core/218-open-schema-key-item-names-the-one-condition-left` (no code commit, the pushed `embarch-core` branch is empty at `3b0d7139`; doc `54fb49a9`, ff). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start and dispatch (5-hour 16%, weekly 44%, wave 6).
**Least sure about:** the worker ran `git add -A` in its doc worktree; its tree held only its three files and the diff confirms that, but it is the habit the fold rules warn against.
**Leg end, to carry:** the leg ended at one unit on an empty queue: after this fold, Fleet Ready empty, `queue-status.py --root` 0 dispatchable against the 12 task files, refill still owed on depth; the sweep above was this leg's, so nothing was re-read. `--dream-check` said ASK (18 commits since the 01:06 quiet repeat), so **dream posted** (ts `1796395744.967759`, `crystal_ball`, `--action`), posted after this fold, so `origin/main` has not moved since it. Its three asks: (1) EMB-633, a `cargo test` + clippy CI step for `embarch-ui` and `embarch-umbrella` (two units and a line in suite decision 2); (2) EMB-632, `embarch setup` installs the UI's service the way it installs the desk's, archive unchanged (one umbrella unit); (3) study-designer keeps or drops the `no_std`, allocator-free shape (one unit, one numbered decision). The 2026-12-03 dream's PD-shield connector kinds (needs his yes for a web read) and desk measurement asks are named in its thread as still standing. Still parked, unchanged: bench `api/059`, `dev-bench/038` (neither role attached); `core/119`, `dev-bench/039` on hardware; `api/029`, `outpost/002`, `study-designer/007`, `ui/007` on the owner's word; `api/188` on the ET54 command; `atlas/097` to `099` on the owner. `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded. Expect the next leg's `--dream-check` to say QUIET unless he answers or something lands.

---

## 2026-12-04 07:34 — umbrella/138 check-13-messages-name-dev-bench-version

**Decided:** nothing; no decision in any sub-project. **This unit:** `doctor` check 13's four verdicts built from the bench's reported build (pass, dirty checkout, stale, unresolvable) now say `dev_bench_version`, the key the check reads, where they said `firmware_version`. The rename Warn is unchanged and still names both keys. Function, check name and number unchanged. One new test drives all four verdicts and fails if any names `firmware_version`; no existing test needed an edit. The worker reworded two existing doc comments that named `firmware_version` as the key read rather than deleting them; the reviewer found nothing that parses these strings and judged the comments not worth a finding. Filed from `umbrella/137`'s worker report (`7d6e7ed7`), claimed `467f1f70`, one foreground worker.
**Merged:** `agent/umbrella/138-check-13-messages-name-dev-bench-version` (code `999cae5`, ff to `embarch-umbrella` main; doc `f3f74b04`, ff). On the code tip: `cargo build`, `cargo test` (483 passed), `cargo clippy --all-targets -- -D warnings` green; `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none new; check 13's bench run stays owed (see `umbrella/137`).
**Budget:** PROCEED at dispatch (5-hour 15%, weekly 44%, wave 6); PROCEED at leg end (5-hour 16%, weekly 44%). Four units, the cap, all landed.
**Least sure about:** the owner's no-comments rule says a false comment is deleted; the worker reworded two that were false before its change, and the reviewer lists four more `firmware_version` mentions left in comments (`doctor.rs` 1949, 2406, 2424; `state.rs` 41) describing the old wire name. Whether those should go is a cleanup I did not file.
**Leg end, to carry:** Fleet Ready empty all leg. **Nothing dispatchable is left**; the next leg's refill is owed on depth. This leg's full sweep (205 items, plus a pass over every task reference in the open docs) found one class, an open item answered elsewhere in the suite, and filed all of it; since then the sources moved only by these four units' own edits. Expect the next sweep to find nothing and the leg to reach `--dream-check`: the 2026-12-03 dream (ts `1796349511.082899`) is still unanswered, and this leg's four landings move `origin/main`, so the check may say ASK rather than QUIET; its three candidates stand (study-designer's `no_std` shape, the PD shields' connector kinds, the desk's 2026-10-22 measurement). Bench `api/059`, `dev-bench/038` stay `open` (neither role attached). Still parked: `core/119`, `dev-bench/039` on hardware; `api/029`, `outpost/002`, `study-designer/007`, `ui/007` on the owner's word; `api/188` on the ET54 command; `atlas/097` to `099` on the owner. `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded. An untracked symlink `embarch-fleet -> ../../embarch-fleet` has sat in the `embarch-fleet` repo's root since 2026-11-29; not this leg's, left alone.

---

## 2026-12-04 07:30 — umbrella/137 check-13-debt-names-the-key-doctor-reads

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-umbrella/open.md`'s check 13 hardware debt now names `dev_bench_version`, the key check 13 has read since `47feb0f` (2026-11-10), and splits the run: the unconfigured fail needs no key, so it runs against today's Core; the `unresolvable` half waits on `embarch-core` decision 108 reaching the installed Core, which today sends no `dev_bench_version` and gets check 13's rename Warn. Decision 47's body (`decisions/dev-bench-firmware.md`) says `dev_bench_version` where it said `firmware_version`; decision 19 in the same file already records the rename. `interfaces/doctor-chain.md` row 13 was already right; `spec.md` never names the key. The reviewer confirmed in `check_firmware_version` that the not-configured return comes before the key is read. **Follow-on filed:** the worker found check 13's own messages still say "firmware_version '…'" for the value read from `dev_bench_version` (pass, dirty, stale and unresolvable), a code change it rightly left alone; filed as `umbrella/138`.
**Merged:** `agent/umbrella/137-check-13-debt-names-the-key-doctor-reads` (no code commit, the pushed `embarch-umbrella` branch is empty; doc `4252608e`, cherry-picked from `318ac336`). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** unchanged and still owed: one `doctor` run on the primary bench for check 13, its `unresolvable` half only after Core decision 108 is deployed.
**Budget:** PROCEED at dispatch (5-hour 11%, weekly 43%, wave 6).
**Least sure about:** rewording decision 47 in place loses that it was written under the old key name; the reviewer judged that acceptable because decision 19 records the rename beside it. **Process note:** I landed all three doc branches before folding the first, so `api/251`'s fold push carried `110`'s and `137`'s merges to `main` minutes ahead of their folds; a kill in that window would have left two landed units unlogged. Fold each before landing the next.

---

## 2026-12-04 07:29 — study-designer/110 open-cites-the-bench-picks-dev-bench-records

**Decided:** nothing; no decision in any sub-project. **This unit:** `embarch-study-designer/open.md`'s first bullet no longer says "No decision records this pick". It now reads "Power hardware and DUT connector": the radio is the nRF54L15 DK (dev-bench decisions 4, 10, 43), the PPK2 is provisional (24), and the rest is in dev-bench's `open.md`. Decision 26, the ESP32-C5 interim, is left uncited because 43 supersedes it. The worker chose a short bullet over a bare pointer because it still says which picks are settled. "Form factor" no longer appears in either scope's open list; the reviewer judged that a small loss, not a contradiction, since decision 24 makes the PPK2 an external USB instrument. 3,857 to 3,917 B, 3 B under the reserve line; no debt filed.
**Merged:** `agent/study-designer/110-open-cites-the-bench-picks-dev-bench-records` (no code commit, the pushed `embarch-study-designer` branch is empty; doc `f0dc03b3`, cherry-picked from `3adad40a`). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at dispatch (5-hour 11%, weekly 43%, wave 6).
**Least sure about:** whether the bench's form factor was still a live question for anyone; if it is, it belongs in `embarch-dev-bench/open.md`, and I did not add it there without anything saying it is still open.

---

## 2026-12-04 07:28 — api/251 open-drops-three-items-already-answered

**Decided:** nothing suite-wide, no new numbered decision. **At leg start, at `314bc120`:** no claims, no unit worktrees, nothing mid-merge, no stop marker, no reply to the 2026-12-03 dream (ts `1796349511.082899`); fresh leg worktree. A leg at 01:06 (lock to 01:14) swept all 205 items, filed nothing, posted "Still nothing to do" and wrote no entry; no repo's `main` moved between it and this leg. Budget PROCEED (5-hour 8%, weekly 43%, wave 6; normal caps). Bench: `fleet-hardware.py --refresh` found neither `dev-bench` nor `dut` attached, so `api/059` and `dev-bench/038` stay `open`. Ledger empty, no file in reserve. Fleet Ready empty; `finish` moved nothing (EMB-334, EMB-136 still have open tasks). Refill owed on depth and spread (0 dispatchable). **Sweep:** `collect-open-questions.py` read in full (205 items), plus a mechanical pass over every task reference in the open docs. **Found one class in three scopes: an open item whose answer already exists elsewhere in the suite**, and filed one task each (`712a69e9`): `api/251`, `study-designer/110` (its "physical bench design" bullet said no decision records the pick; dev-bench decisions 4, 10, 43 and 24 do), `umbrella/137` (check 13's hardware debt named `firmware_version`, which check 13 has not read since `47feb0f`, 2026-11-10). Claimed three, one pushed commit each; one foreground wave of three plus the day-fold agent; all reported. **Day fold:** an `embarch-log-folder` folded 2026-12-03's 81 unit entries into one (22,679 B; the log 248,031 to 62,294 B), keeping 269 SHAs, 81 reviewer lines, 20 debts and the dream's carry-over; `--status` says 2026-11-27 is rollable but the file is not over the line, so no roll. `check-client-names.py --suite --history`: every repo clean. **This unit:** `embarch-api/open.md` drops the PATH/toolchain preflight bullet (umbrella's `doctor` check 7 has resolved `build_command[0]` or `west_binary` on `PATH` since 2026-08-10, before the bullet was migrated), rewrites `serial_log`'s to say a streamed console goes through the capture tools (decision 88), which reach a declared direct signal only, and replaces a pointer to a `compact-api` task that does not exist with `check-doc-size.py --pressure`. 3,866 to 3,834 B.
**Merged:** `agent/api/251-open-drops-three-items-already-answered` (no code commit, the pushed `embarch-api` branch is empty; doc `980afae6`, ff). `check-docs.py` 12/12 on the merge result; ownership green on both branches; client names clean on the code worktree.
**Blocked:** nothing.
**Reviewer:** no findings.
**Hardware debts:** none.
**Budget:** PROCEED at leg start (5-hour 8%, weekly 43%, wave 6); PROCEED at dispatch (5-hour 11%, weekly 43%).
**Least sure about:** the reviewer notes that "toolchain" in the deleted bullet could be read as the compiler or SDK, which nothing preflights; the suite's own usage (build-claims.md) means the build tool, so I took check 7 as answering it.

---

## 2026-12-03 — 81 units

*Folded by the 2026-12-04 leg 011 log-folder agent: the narrative, gate transcripts, budget lines and per-unit "least sure about" notes went (git holds them); every SHA, every `**Reviewer:**` line and the 20 owing hardware debts stay. The day was 81 unit entries across about 12 legs; 80 landed, 1 blocked then re-run and landed.*

**Carry forward (read this, not the units):**
- **Last leg's handoff (18:57, "Leg end, to carry"):** the leg ended at two units on an empty queue. `queue-status.py --root` confirmed 0 dispatchable against the 12 task files. **Dream posted** (ts `1796349511.082899`, `crystal_ball`, `--action`; `--dream-check` said ASK, the last dream `1795783735.351089` unanswered for 157 h): (1) study-designer decides whether to keep the `no_std`, allocator-free shape with no such consumer (`embarch-study-designer/open.md`; a numbered decision); (2) ui corrects the two PD shields' connector kinds from ST's UM2891 and the SNK1M1 manual (`embarch-ui/open/bench.md`; needs his yes for the web read); (3) he says whether a desk draft has been sent and a tile reached Harvest since 2026-10-22, and a desk unit rewrites `embarch-desk/open.md`'s stale items. Dropped from the 18:47 entry's candidates: promptu's L1, L18, L19, L21, which `docs/forks.md` already ties to EMB-403. **Still parked, nothing in reserve:** bench `api/059`, `dev-bench/038` (neither role attached); `core/119`, `dev-bench/039` need hardware; `api/029`, `outpost/002`, `study-designer/007`, `ui/007` wait on the owner's word; `api/188` on the ET54 command; `atlas/097` to `099` on the owner. `status.d/os-roadmap-embarch-os.md` (the owner's) is still unfolded. The 18:57 leg also unparked `dev-bench/052` and `umbrella/127` early as verbatim splits (`34f66d96`; `In flux:` set to "no, for the remedy this task now takes", the `dev-bench/040` precedent); no file in the suite is in reserve now.
- **Suite-wide decision made on the owner's behalf (14:50 `core/211` + 14:51 `api/244`):** EMB-454's attestation rule, one rule text copied verbatim into both and landed together. With `observed.release` in the signed record the attestation gains `statement` (`{agent_in_container, date}`, `null` when none stated, absent for a record sealed before `core/202`); a person's act is labelled "person-scoped token, agent in a container (the engineer's statement)" only when the Core is a service, the statement says container, `changed_during_run` is empty and the last `statement` entry before the publish is the one the record names, else "person's acts not protected" with the first failure's reason. No `schema` bump; a zip published between `core/202` and this pair fails check 6 on `attestation.statement`. The owner may strike it (plan choice 14). New `embarch-core` decision 170, replacing 119's `[Assumed]` line. Core's half is tested on synthetic log lines and api's on its own fixtures: a real published zip through `verify` is the first time both read the same bytes.
- **New numbered decisions today (all worker-authored, none suite-wide):** core 169, 170; api 157-162; chat 126; dev-bench 70; promptu 48; ui 116; umbrella 74-77.
- **Spread sweep:** the newest, carried verbatim for the refill gate: `Spread sweep: nothing filed (2026-12-03 14:58)`. Refill was owed on depth and spread at the last leg start (0 dispatchable); expect the next sweep to find little unless sources move.
- **Open filings:** EMB-669 (reviewer, `umbrella/136`; closes at `finish`), EMB-666 (reviewer, `umbrella/133`: PowerShell-to-`wsl.exe` quoting has never run anywhere, likeliest failure of the owner's first install), EMB-658 (chat `test:webview` font check red on `main`, fixed by `chat/057`), EMB-659 (chat handoff line's desk choice, natural next chat unit), EMB-662, EMB-664 (landed as `api/238`), EMB-670 (Backlog, the owner's: add a rolled `history/archive/` file to a fold's `--path` until `fold-commit.py` does), EMB-668 (landed as `umbrella/136`). `embarch-analog-capture-proposal.md` is a top-level doc neither of `fleet.toml`'s lists classifies; classifying it is the owner's.
- **Failure likely to recur:** gates run beside each other flake under load (`npm test` exit 1 at 03:30, `study::tests::a_stop_that_races_the_studys_own_end_is_harmless` at 03:26); each passed alone. Run `cargo`/`npm` gates one at a time. A leg that stopped at step 0 on a budget HOLD (5-hour 91%) at 17:36 wrote no entry.
- **Blocked then landed:** `ui/142` blocked at 11:58 (`embarch-core-client` lacked the discard and log calls, a split the supervisor got wrong) and landed at 12:51 after `api/238`.
- **Hardware debts owed to the owner (full text under the units):** J-Link WinUSB on nRF54 DKs; one elevated `revoke-grant` per platform; native Windows build of `embarch-core` and `embarch-umbrella`; first container-topology run and first container session; a real service Core publish then `verify`; nRF52840 analog session (VDD, P0.03 not P0.04; recordings before `357264d` may be from P0.04); first sysbuild/MCUboot flash and a two-board `build-dev-bench`; native-USB dev-bench study with probe unplugged; real `k_panic()` through `log_backend_sink`; unwritable call log mid-study.

### Units (SHAs, reviewer line, owing debts)

#### 18:57 umbrella/127 compact-umbrella
**Merged:** `34f66d96` `e2742446` `594926aa` `1796349511` `1795783735`
**Reviewer:** no findings.

#### 18:57 dev-bench/052 compact-dev-bench
**Merged:** `34f66d96` `c8b17d99` `c24a7b6d` `7f08a503` `c9347a9c`
**Reviewer:** no findings.

#### 18:47 dev-bench/057 open-links-its-analog-open-file
**Merged:** `e79b2f1f` `b4e633a5`
**Reviewer:** no findings.

#### 18:46 promptu/029 steps-1-3-states-block-mode-once
**Merged:** `1a97fe23` `2e4bb016`
**Reviewer:** no findings.

#### 18:46 core/217 open-indexes-what-its-open-files-hold
**Merged:** `f585e62e` `f650bc41`
**Reviewer:** no findings.

#### 18:45 api/250 open-indexes-every-bench-verification-item
**Merged:** `db97bef8` `56ee7ea7` `e1cb9be1`
**Reviewer:** no findings.

#### 16:34 promptu/028 docs-say-steps-2-and-3-are-installed
**Merged:** `f8145aea` `fe9fe73c`
**Reviewer:** no findings.

#### 16:33 ui/145 trace-open-drops-a-pointer-to-a-compaction-task
**Merged:** `fc08de8f` `5fae56d9` `c4137c2c`
**Reviewer:** no findings.

#### 16:33 core/216 compact-core
**Merged:** `63fc7d30` `c475a134` `f58c0ae` `6deee4e8`
**Reviewer:** no findings.

#### 16:23 api/249 compact-api
**Merged:** `6fe520ca`
**Reviewer:** no findings.

#### 16:21 study-designer/109 compact-study-designer
**Merged:** `f85dbc08` `73837970` `60cb644`
**Reviewer:** no findings.

#### 16:20 core/215 open-says-what-holds-a-test-runs-study-from-a-discard
**Merged:** `c0f2c3b9` `9a0aad03`
**Reviewer:** no findings.

#### 16:20 api/248 open-drops-the-step-targets-core-now-records
**Merged:** `ba72e9eb` `0b8fe7e1` `e0924f83`
**Reviewer:** no findings.

#### 16:12 ui/141 compact-ui
**Merged:** `fca2d963` `6c52d2a4`
**Reviewer:** no findings.

#### 16:11 study-designer/107 compact-study-designer
**Merged:** `2deb21c9` `18a94ec7`
**Reviewer:** no findings.

#### 16:11 core/210 compact-core
**Merged:** `a02674fd` `62d5d948`
**Reviewer:** no findings.

#### 16:10 api/247 pinned-hil-guide-takes-the-linkless-container-sentence
**Merged:** `819ea5af` `95315580` `19363e32` `60cb644` `ab5f1cab`
**Reviewer:** no findings.

#### 15:49 suite/067 compact-suite-guides
**Merged:** `1796335974` `c506ea51`
**Reviewer:** no findings.

#### 15:45 doc/106 hil-guide-container-sentence-reads-without-a-link
**Merged:** `88025a90`
**Reviewer:** no findings.

#### 15:39 core/214 a-test-restores-a-swept-resumed-pair
**Merged:** `3b0d713` `5f13b094` `17fb455a`
**Reviewer:** no findings.

#### 15:38 api/246 pinned-hil-guide-takes-the-container-sentence
**Merged:** `c637b0c8` `c0adff0` `6ff8f326`
**Reviewer:** no findings.

#### 15:19 core/213 designed-not-built-drops-the-restart-reconcile
**Merged:** `3ed585dd` `1796335974`
**Reviewer:** no findings.

#### 15:18 promptu/027 open-says-what-step-4-has-built
**Merged:** `58c9bf74` `f0dadaba` `5e50227f`
**Reviewer:** no findings.

#### 15:16 api/245 decision-162-says-what-a-test-run-record-carries
**Merged:** `ba12b6d2` `6275c455`
**Reviewer:** no findings.

#### 15:16 core/212 compact-core
**Merged:** `f8cb4650` `1796335974` `401a50a5`
**Reviewer:** no findings.

#### 15:07 doc/105 guides-say-a-j-link-needs-winusb-for-probe-rs
**Merged:** `5e9f48dd` `556a605f`
**Reviewer:** no findings.
**Hardware debts:** whether an nRF54L or nRF54H DK's J-Link on Windows also needs WinUSB for the identity gate, and what each switch does to J-Link Commander and a J-Link `west flash`; a Windows machine with each DK, owner's.

#### 15:03 doc/104 studies-guide-analog-section-matches-what-is-built
**Merged:** `ac613c95` `a29838d8`
**Reviewer:** no findings.

#### 15:01 core/207 compact-core
**Merged:** `44e15559` `b3575c23`
**Reviewer:** no findings.

#### 15:01 api/241 compact-api
**Merged:** `4296d72e` `1796335058` `cf207c55`
**Reviewer:** no findings.

#### 14:54 doc/103 agent-guide-says-what-an-agent-in-its-container-has
**Merged:** `6612caf4` `ec09a457`
**Reviewer:** no findings.

#### 14:52 umbrella/136 install-core-revokes-the-start-and-stop-grant
**Merged:** `f6e8e58` `fc5b0eeb` `fdf848d6` `ea97d10`
**Reviewer:** 1 finding — EMB-669
**Hardware debts:** one elevated `embarch revoke-grant` per platform after an install with `--agent-in-container`: Windows, `sc sdshow` loses that ACE alone and an unelevated `sc stop` is refused; Linux as root, the rule file is gone and `systemctl stop` prompts again; on both, the record is cleared and `doctor` check 20 reads `agree`. Unverified: the Windows path is compiled only on Windows (the `whoami` SID lookup, the record write under `%ProgramData%` from the unelevated process), and that polkit rereads `rules.d` without a restart. Owner's machine, no board. Recorded in `open.md` (grant entry, item e) and decision 77.

#### 14:51 api/244 verify-checks-the-container-attestation
**Merged:** `ea97d10` `0b6333fc` `0300b30a`
**Reviewer:** no findings.

#### 14:50 core/211 publish-labels-the-container-attestation
**Merged:** `0350a11c` `86626930` `1796333358` `b0434c9` `173e42b0` `3c0a7b76`
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core`; a real service Core's publish after a container statement, then `embarch-api verify` on that zip (the pair has only met synthetic fixtures on each side); any machine with a service Core, no board.

#### 14:19 dev-bench/056 nrf52-analog-source-reads-vdd
**Merged:** `357264d` `6ae54c71`
**Reviewer:** no findings.
**Hardware debts:** an analog session on an nRF52840 DK dev bench: the start header's `vdd_mv` against the front end's VDD measured with a multimeter (3.3 V on 2026-11-25), and the samples coming from P0.03 (Arduino A0), not P0.04; dev-bench board. Any recording made on that bench before `357264d` may be from P0.04. Recorded in decision 70 and `open/analog.md`.

#### 14:18 chat/060 memory-menu-shows-enforced-rules
**Merged:** `0afd916` `385037cd`
**Reviewer:** no findings.

#### 14:17 umbrella/135 doctor-check-20-fix-clears-its-warning
**Merged:** `0032e61` `8bbec563` `c316f6f0` `efbf71e`
**Reviewer:** no findings.

#### 14:16 api/243 flash-dev-bench-flashes-each-sysbuild-image
**Merged:** `d91d65c8` `9de83019` `1796330843` `efbf71e` `ff63f05` `34184637` `30efd681` `38152ef8`
**Reviewer:** no findings.
**Hardware debts:** a real first flash of an nRF52840 DK dev bench with MCUboot from a sysbuild build (`build-dev-bench`, then `flash-dev-bench` with no `--firmware-path`): MCUboot first, the board boots, then an SMP update; dev-bench board. Recorded in decision 161 and the task.

#### 13:41 api/242 dev-bench-builds-a-folder-per-board
**Merged:** `168b169` `bdfd2141` `07ccd612`
**Reviewer:** no findings.
**Hardware debts:** a real `build-dev-bench` for two boards in the Nordic workspace (nRF54L15 DK, then nRF52840 DK, then back), with a pre-change `build/` folder still present: west accepts `-d build/<board>` nested under it, and the sysbuild image lands at `build/<board>/app/zephyr/zephyr.hex` where the flash reads it; any machine with the dev-bench workspace, flashing needs the dev-bench board. Recorded in decision 160.

#### 13:40 promptu/026 memory-inventory-lists-hook-enforced-rules
**Merged:** `0dd044b` `e678cb84` `b7bc4d3a`
**Reviewer:** no findings.

#### 13:39 umbrella/134 init-and-install-core-record-the-container-statement
**Merged:** `3383b86` `9dc0f40` `de0ae1b1` `7ae2038d`
**Reviewer:** no findings.
**Hardware debts:** the owner's first container-topology run: `init --container` offers and yes records the statement; `install-core --agent-in-container` prints `STEP 8 OK statement`; `doctor` check 20 warns on a grant with no statement; `down` stops unelevated only with a container stated. Also whether root, running the install script, can reach the person token, which decision 75 lists as assumed (if not, step 8 prints its NOTE and the install still succeeds). Plus the native Windows build of `embarch-umbrella`. Recorded in `open.md` and decision 75.

#### 13:38 dev-bench/055 compact-dev-bench
**Merged:** `31bb6ff4` `9107b0d8` `1796329535` `627385a8` `119e12e6`
**Reviewer:** no findings.

#### 13:18 api/240 agent-and-person-discard-a-study
**Merged:** `6534f91` `5f9d6bc0` `294b1904`
**Reviewer:** no findings.

#### 13:16 core/209 a-native-usb-dev-bench-study-starts-without-its-probe
**Merged:** `cc10305` `5554230d` `b7bb502f`
**Reviewer:** no findings.
**Hardware debts:** a study on a real native-USB nRF52840 DK dev bench with its probe unplugged, and one with a board whose self-reported ID differs from the recorded one, which must still be refused; dev-bench board. Recorded in 169. Also the native Windows build of `embarch-core` (`gate.md`), owner's to run.

#### 13:15 umbrella/133 install-writes-every-fingerprint-copy
**Merged:** `245c0fb` `984a99ff` `d26a061b`
**Reviewer:** 1 finding — EMB-666
**Hardware debts:** the owner's first container-topology run, after `install-core` and `embarch fingerprints --refresh`: each repo's `embarch/core-fingerprint` and the container definition folder's copy exist and equal the host file; Windows ACL Administrators and SYSTEM full, Users read; a WSL repo's and Linux's copies `root` `0644`; unelevated Linux `--refresh` refuses and prints its line. Plus the native Windows build of `embarch-umbrella`, which would also type-check `windows_half`. Recorded in `open.md` and decision 74.

#### 13:14 ui/144 compact-ui
**Merged:** `9057bbeb` `0223c68a` `1796327884` `a1404ff9` `170624ab`
**Reviewer:** no findings.

#### 12:51 ui/142 study-card-discards-captures-and-shows-the-discard
**Merged:** `4ea3034` `d5484bcb` `edb1f18f` `95158af`
**Reviewer:** no findings.

#### 12:50 api/239 test-run-verify-checks-a-resumed-pairs-zip
**Merged:** `31b5ab5` `ac16ae8` `9b7ad7a1` `ca7a36f7` `91a5867`
**Reviewer:** no findings.

#### 12:47 dev-bench/054 log-backend-test-drives-log-panic
**Merged:** `c1ec111` `9de94d63` `41c35b5d`
**Reviewer:** no findings.
**Hardware debts:** a dev-bench run that provokes a real `k_panic()` (`CONFIG_EMBARCH_DEV_BENCH_PANIC_AT_HANDSHAKE`) with Core attached, confirming the fatal dump arrives as `LogLine`s through `log_backend_sink`'s panic path, which skips `link_tx_mutex`; dev-bench board. Recorded in `open.md`.

#### 12:46 core/201 compact-core
**Merged:** `188d95e4` `cb5f7afc` `1796326284` `7517a382` `65d75594` `4eab3855`
**Reviewer:** no findings.

#### 12:26 ui/143 signals-form-takes-a-direct-signals-baud
**Merged:** `76964b2` `11805dd6` `8d687675` `95158af`
**Reviewer:** no findings.

#### 12:24 core/208 a-device-study-stops-when-core-cannot-log
**Merged:** `085fbe7` `b94422f7` `35229e76`
**Reviewer:** no findings.
**Hardware debts:** a real dev-bench device study, with and without a session, whose call log is made unwritable mid-run (a full disk or an enforced quota): the bench gets `StudyStop(Cancel)` and answers `StudyDone`, the job fails with the call-log reason, and `session.json` shows `ended_by: call_log`; dev-bench and DUT. Decision 158's "Not run" list carries it. Also the native Windows build of `embarch-core` (`gate.md`), owner's to run.

#### 12:22 api/238 core-client-discards-a-study-and-reads-its-log
**Merged:** `95158af` `566bff3a` `8e58c229`
**Reviewer:** no findings.

#### 12:20 outpost/032 two-decisions-count-three-host-only-test-legs
**Merged:** `f32b98a8` `529e40f9` `1796324748` `3f41ff8` `67e6eaa` `efe9224e` `7dd0e356`
**Reviewer:** no findings.

#### 11:58 ui/142 study-card-discards-captures-and-shows-the-discard
**Merged:** `7517a382` `3ecf074d`
**Blocked:** unit blocked, task left `blocked` (see carry-forward); both branches stayed pushed.
**Reviewer:** skipped (blocked unit, nothing landed to review).

#### 11:56 core/206 earlier-run-of-a-published-pair-publishes-alone
**Merged:** `91a5867` `a951735c` `360d7e2a`
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run. No real resumed pair has been published, then had its earlier run published alone; the test runs fixture runs through the router.

#### 11:55 api/237 report-pdf-calls-the-shared-plot-ticks
**Merged:** `b3c6066` `4ae5756` `c1730884` `4f2beb0a` `3855ef0`
**Reviewer:** no findings.

#### 11:45 study-designer/108 plot-ticks-refuses-a-step-past-u64
**Merged:** `7fc05749` `5fc9f385` `1796322307` `3855ef0` `aa77c95e` `0efee193`
**Reviewer:** no findings.

#### 11:18 chat/059 container-chat-passes-the-two-switches
**Merged:** `4278a3d` `841338e6` `6562a632` `7923ab6e`
**Reviewer:** no findings.

#### 11:16 core/205 a-resumed-pair-publishes-as-one-zip
**Merged:** `68140f6` `6538dde8` `52921fc6`
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run. No real resumed Test run has been published; the tests seal fixture runs through the router, and no test covers a chain of three runs, which the code follows.

#### 11:12 api/236 test-run-publish-restores-a-swept-run
**Merged:** `bfe3e2c` `c8710a0` `ba917d55` `5cf5af47`
**Reviewer:** no findings.

#### 11:06 study-designer/106 plot-ticks-lives-in-the-shared-crate
**Merged:** `bae6bbf3` `5dcac0ce` `1796319094` `7068e61` `69fefa95` `dda2674f`
**Reviewer:** no findings.

#### 10:25 chat/058 handoff-line-uses-the-folders-desk
**Merged:** `b6c363a` `36ac10df` `5475e26d`
**Reviewer:** no findings.

#### 10:23 core/204 a-swept-test-run-can-be-restored-and-republished
**Merged:** `ba2f7cd` `3b1afabd` `69645fc7`
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run. No real Test run swept by retention has been restored; the tests delete `result.json` and the record by hand to reach the write path, since the sweep normally takes only the studies.

#### 10:21 api/235 person-mirror-fills-embarch-from-cores-copies
**Merged:** `dfba98d` `5c93b38` `3aa1e58b` `4f455dff`
**Reviewer:** no findings.

#### 10:19 atlas/111 a-measured-fact-can-come-from-a-study-or-test
**Merged:** `63f94b4f` `1b04b554` `1796294212` `2fdddb3` `b3b2b7d6` `2b11580d`
**Reviewer:** no findings.

#### 03:30 chat/057 webview-font-check-accepts-either-serialization
**Merged:** `ae7a7ad` `d90c46eb` `d4a563e7` `9d4991c` `8dbc04c`
**Reviewer:** no findings.

#### 03:28 ui/140 cards-show-and-take-the-container-statement
**Merged:** `685d93b` `dc76f987` `b73aaaa7` `9d4991c`
**Reviewer:** no findings.

#### 03:26 core/203 core-lists-what-it-keeps-and-keeps-studies
**Merged:** `8dbc04c` `d6336a1` `ed0cf28a` `6b7d3be3`
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file. No dev-bench study in a run folder is covered by a test, only host studies; the code path is shared.

#### 03:23 api/234 verify-and-status-read-the-core-fingerprint-and-statement
**Merged:** `8c718e19` `b987fd48` `1796291171` `9d4991c` `8531b58` `7c5fcb02` `3ea90271`
**Reviewer:** no findings.
**Hardware debts:** the first container session: `verify` run inside the container reads attested from `embarch/core-fingerprint`; decision 154 records the file's read-only mount as assumed, not measured.

#### 02:39 chat/055 last-session-can-leave-a-handoff-line
**Merged:** `fa7a35c` `899f125` `a4abaf2f` `b0b2495e`
**Reviewer:** no findings.

#### 02:30 ui/139 desk-sign-in-wait-is-served-by-the-binary
**Merged:** `1e54e95` `e759bd2e` `971e5229` `8e57a32`
**Reviewer:** no findings.

#### 02:28 core/202 a-runs-signed-record-names-the-container-statement
**Merged:** `171951f` `01ca6f13` `50799c4e`
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file. No real run has sealed a statement yet.

#### 02:26 api/233 person-statement-makes-or-clears-the-container-statement
**Merged:** `a1478493` `b00a2da6` `1796287643` `8e57a32` `5d298571`
**Reviewer:** no findings.

#### 01:41 suite/066 compact-suite
**Merged:** `1796283092` `6eca02bb`
**Reviewer:** no findings.

#### 01:38 ui/138 bench-banner-names-running-studies-and-the-lease
**Merged:** `0de500e` `267d342` `a79edeed` `f110b2d2` `5a6b3b0`
**Reviewer:** no findings.

#### 01:35 core/200 core-keeps-the-container-statement
**Merged:** `e12706b` `9d33d330` `3d422ecb`
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file. No client calls the routes yet.

#### 01:32 api/232 container-mode-finds-core-from-its-mounts
**Merged:** `1e396121` `cad15a16` `1796283092` `5a6b3b0` `bddadb94`
**Reviewer:** no findings.
**Hardware debts:** the first container session: `status` shows `container: <name>` with token mode `matched`, a real flash goes out as multipart, `person` refuses (recorded in the task file).

#### 00:57 umbrella/132 doctor-check-19-tails-cores-log
**Merged:** `dcfb7553` `4331ece9` `f965c10c`
**Reviewer:** no findings.

#### 00:56 ui/137 struct-tap-chart-values-reach-the-feed-rate-limited
**Merged:** `f4d82bd4` `5bee14cc` `d2a77e82`
**Reviewer:** no findings.

#### 00:55 core/199 a-session-waiting-for-start-is-listed
**Merged:** `4310d406` `bbc5a59b` `1ac697c9`
**Reviewer:** no findings.
**Hardware debts:** the native Windows build of `embarch-core` (`gate.md`), owner's to run; recorded in the task file. The UI's prompt opening on its own for a real session study has not been watched live.

#### 00:53 api/231 bundle-packages-a-partition-manager-build
**Merged:** `770ecede` `10cb7781` `1796283092` `0bc81559` `9702949b` `f7a198a3` `0b291c00`
**Reviewer:** no findings.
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
