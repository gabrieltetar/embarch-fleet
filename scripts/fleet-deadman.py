#!/usr/bin/env python3
"""Notice, from outside Claude, that the fleet can no longer run.

Why this exists: every other liveness check in this repo was itself a Claude
session. `/fleet-watch` read `.fleet/tick` and alerted when it went stale --
but it ran on the same OAuth credential as the thing it watched, so **the one
failure it could not see is the one that logs the machine out.** That window
was retired on 2026-11-23, and this is now the fleet's only watchdog. On 2026-09-07
that happened: all three windows died mid-leg at 02:06, the watchdog died with
them, and the fleet sat down for seven hours until the owner opened a laptop.
Two units were in flight; one had landed in `embarch-api` and not in
`embarch-doc`, which is the expensive shape.

So this file is deliberately not a Claude anything. It is a cron job. It reads
mtimes and one JSON file, and it reaches Slack through `fleet-post.py`'s bot
token -- a separate credential an expired Claude session does not touch.

**It never reads a token.** From the credentials file it takes exactly two
integers, `expiresAt` and `refreshTokenExpiresAt`, and ignores every other
field. Nothing it prints or posts can contain a secret.

What it watches, and why each is separate:

  logged_out       the credentials file is gone, empty or unparseable. Claude
                   Code clears it when the OAuth service rejects a refresh, so
                   this is the logout itself, caught within one tick.
  refresh_failing  the access token is past its expiry and nothing rewrote the
                   file. The refresh is not happening: the session is dead and
                   the processes have not found out yet.
  silent           `.fleet/tick` is stale while the pump is latched, a claude
                   process **older than the fleet's last sign of life** is
                   still alive, **and the usage gate says the fleet could be
                   running**. Alive-with-no-progress is the auth-death shape;
                   processes *gone* is the owner closing VS Code, which is the
                   kill switch and must stay silent (`ops.md` section 3). That
                   is the whole reason this check looks at the process table at
                   all -- and why it counts only processes that could be the
                   listener: one started after the last tick or arm cannot be.
  stopped_on_budget
                   the same four facts, except the gate says HOLD -- so the
                   fleet stopped because it was told to, not because anything
                   broke. Split out of `silent` on 2026-09-09, after the first
                   burndown ended correctly at its own 97% cap at 01:51 and
                   this file called it auth death at 02:30. Two costs, not one:
                   an alert that sent the owner to re-login a healthy session,
                   and a spent `silent` episode, so when the weekly reset at
                   06:59 and the fleet did not come back there was nothing left
                   to raise it with.
  expiry_soon      the refresh token is near its own end. The only one of these
                   that can be seen coming, so it is the only one that gets a
                   nudge before rather than an alarm after.

**The first three need the fleet meant to run: the pump latched *and* the
listener armed.** The latch alone is not that. `/fleet stop` in the listener's
window disarms it -- drops its cron job, its stamp and the login the stamp
records -- and leaves the latch, which only the channel's `fleet stop` or
`fleet-pump.py --stop` deletes. A window that dies keeps its stamp, so the
stamp is the owner's word, and its absence is the owner having stopped the
fleet. On 2026-11-27 the owner disarmed at 11:05 and left the latch. With no
login recorded, this file read `~/.claude`'s credentials -- a folder no login
here uses -- and reported a logout five minutes later; then every Claude window
the owner opened for other work read as the fleet's windows still open, so
`silent` went out each time VS Code came back: five alerts in three days, all
for a fleet the owner had stopped on purpose.

**One alert per stoppage.** `silent` and `stopped_on_budget` are keyed by the
tick, and their stamp now outlives a pass that does not fire them until the
tick moves. Before, the count of claude processes dropping to zero cleared it,
so closing and reopening VS Code over one stale tick re-sent the same alert.

**It can alert and do nothing else.** It cannot start a leg, write a repo file,
or delete the pump latch. The retired `/fleet-watch` unlatched on a declared
wedge; this does not, because a cron job that can stop the fleet is a cron job that stops
the fleet at 3am for a reason nobody is awake to read.

It also keeps `credential-history.tsv`: one line per credential change **and
one per window opening or closing**, so the question "how often does this
machine actually get logged out, and after what" stops being answered from
memory. A refresh moves the access expiry; a login moves the refresh expiry
too; the window rows are there because the binary's own text names a process
that "exited mid-refresh" as a way to poison the stored token, and that failure
only surfaces at the *next* refresh, hours later. Without the window timeline
underneath, the kill and the logout cannot be told apart from coincidence.

Install (the owner's, once):
    scripts/fleet-deadman.py --install-cron

Usage:
    scripts/fleet-deadman.py              one pass; alerts if anything is wrong
    scripts/fleet-deadman.py --check      print the state table, send nothing
    scripts/fleet-deadman.py --dry-run    print what would be sent, send nothing
Exit status: 0 nothing to do or alert sent - 1 a send failed - 2 not configured.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fleetconf import ARMED_PROMPTS, CONF, armed_stamp, login_dir  # noqa: E402

import argparse  # noqa: E402
import datetime  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

HERE = Path(__file__).resolve().parent
CREDENTIAL_FILE = ".credentials.json"
STATE = CONF.state_dir / "deadman-state.json"
PUMP = CONF.state_dir / "pump"
HISTORY = CONF.state_dir / "credential-history.tsv"
TICK = CONF.state_dir / "tick"
# Written by `/fleet start` and `/fleet arm`, deleted by `/fleet stop` in the
# listener's window, left in place by a window that dies.
LISTENER_STAMP = armed_stamp(ARMED_PROMPTS[0])
# The conditions whose stamp is the tick's mtime: an episode is one stale tick.
TICK_EPISODES = ("silent", "stopped_on_budget")

# 50 minutes, the retired `/fleet-watch`'s number: 35 was re-derived 2026-09-06
# from a max gap of 29.6 over six legs, and raised 2026-09-28 after a healthy
# single-unit dispatch ran 38.
STALE_MIN = 50
# How far past `expiresAt` the file may sit before a missing refresh is real
# rather than a clock skew or a slow renewal.
REFRESH_GRACE_MIN = 15
# Lead times on the refresh token's own expiry: one to plan around, one last
# call. Each fires once per token, because the stamp is keyed by the expiry.
LEAD_HOURS = (48, 6)


def now() -> datetime.datetime:
    return datetime.datetime.now().astimezone()


def hhmm(t: datetime.datetime) -> str:
    return t.strftime("%H:%M")


def mtime(p: Path) -> float | None:
    try:
        return p.stat().st_mtime
    except OSError:
        return None


def age_min(p: Path) -> float | None:
    m = mtime(p)
    return None if m is None else (time.time() - m) / 60


def expiries() -> tuple[int | None, int | None, float | None]:
    """The two expiry stamps, in ms, and the credential file's own mtime.

    Every other field -- both tokens above all -- is dropped on the floor here
    and never reaches a caller, a log line or a Slack post.
    """
    credentials = login_dir() / CREDENTIAL_FILE
    try:
        raw = json.loads(credentials.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, None, None
    oauth = raw.get("claudeAiOauth")
    if not isinstance(oauth, dict):
        return None, None, None
    acc = oauth.get("expiresAt")
    ref = oauth.get("refreshTokenExpiresAt")
    mt = credentials.stat().st_mtime
    return (acc if isinstance(acc, int) else None,
            ref if isinstance(ref, int) else None, mt)


def claude_alive() -> list[int]:
    """PIDs of live Claude Code processes.

    The distinction this buys is the whole design: a stale tick with these
    still running is an auth death, and a stale tick with none is the owner
    having closed VS Code on purpose.
    """
    pids = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            argv = (entry / "cmdline").read_bytes().split(b"\0")
        except OSError:
            continue
        for a in argv[:2]:
            name = os.path.basename(a.decode("utf-8", "replace"))
            if name == "claude":
                pids.append(int(entry.name))
                break
    return sorted(pids)


def started_at(pid: int) -> float | None:
    """When a process started, in epoch seconds, or None if it cannot be read.

    Field 22 of `/proc/<pid>/stat` is the start in clock ticks since boot. The
    command name, field 2, can hold spaces and parentheses, so the fields are
    counted from after its closing `)`, where field 3 is index 0.
    """
    try:
        boot = next(float(ln.split()[1]) for ln in
                    Path("/proc/stat").read_text().splitlines()
                    if ln.startswith("btime "))
        fields = (Path("/proc") / str(pid) / "stat").read_text().rsplit(")", 1)[1].split()
        return boot + int(fields[19]) / os.sysconf("SC_CLK_TCK")
    except (OSError, ValueError, IndexError, StopIteration):
        return None


def could_be_listener(pids: list[int], last_sign: float) -> list[int]:
    """The live claude processes that started before the fleet last showed life.

    The listener touched the tick, or armed, from inside its own process, so
    that process is older than whichever came last. One started afterwards is
    a window opened since -- the owner back at work after closing VS Code, the
    kill switch -- and it says nothing about the fleet. Until 2026-11-30 every
    claude process counted, so reopening VS Code over a stale tick read as the
    fleet's windows still open. A start that cannot be read counts: this file
    fails toward alerting.
    """
    out = []
    for pid in pids:
        t = started_at(pid)
        if t is None or t < last_sign:
            out.append(pid)
    return out


def claims_standing() -> list[str]:
    """Tasks a dead leg left `claimed`, named so the alert can count them."""
    out = []
    tasks = CONF.doc_repo / "tasks"
    for f in sorted(tasks.glob("*/*.md")):
        if f.name == "README.md":
            continue
        try:
            head = f.read_text(encoding="utf-8", errors="replace")[:4000]
        except OSError:
            continue
        for line in head.splitlines():
            if line.lstrip("*").lower().startswith("state:") and "claimed" in line:
                out.append(f"{f.parent.name}/{f.name.split('-')[0]}")
                break
    return out


def budget_verdict() -> tuple[str, str]:
    """`usage-budget.py`'s verdict, for telling an expected stop from a wedge.

    Exit `0` PROCEED, `1` HOLD, `2` DEGRADED, and anything else means the gate
    itself could not answer. **Only HOLD is treated as an expected stop.**
    DEGRADED is not: `budget.md` is explicit that reading it as HOLD would mean
    the fleet never starts, and here it would mean a genuinely wedged fleet
    went unreported whenever the cache happened to be stale -- the failure this
    check exists to catch, silenced by the failure of the thing that measures
    it. When the gate cannot answer at all, the answer is the same: alert.

    It shells out rather than importing, so a broken `usage-budget.py` costs
    this file nothing. That matters more here than anywhere: the deadman is the
    one liveness check that is not a Claude session, and it is worth very
    little if a traceback somewhere else can stop it running.
    """
    try:
        p = subprocess.run([sys.executable, str(HERE / "usage-budget.py")],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        return "UNKNOWN", f"could not run usage-budget.py ({e})"
    verdict = {0: "PROCEED", 1: "HOLD", 2: "DEGRADED"}.get(p.returncode)
    if verdict is None:
        return "UNKNOWN", f"usage-budget.py exited {p.returncode}"
    head = next((ln.strip() for ln in (p.stdout or "").splitlines() if ln.strip()), "")
    return verdict, head


def record(acc_ms: int | None, ref_ms: int | None, mt: float | None,
           pids: int) -> None:
    """Append one line whenever the credential or the window count changes.

    Nobody can currently say how often this machine is actually logged out.
    Transcripts are kept 30 days and a `/login` is not a transcript message;
    the extension logs carry no auth lines; the credentials file keeps only its
    last write. So the cadence in `risks.md` is a guess drawn from the two
    failures that happened to land while a session was recording.

    This makes it measurable, and the events are distinguishable: **a refresh
    moves `expiresAt` alone, a login also pushes `refreshTokenExpiresAt` a
    month out.** The window rows are here because the client's own text names a
    process that "exited mid-refresh" as a way to poison the stored token, and
    that failure surfaces only at the *next* refresh, hours later — without a
    window timeline underneath, a kill and a logout cannot be told apart from
    coincidence.

    **Rows are compared field by field, never by a packed key.** The first
    version of this packed the two expiries into a trailing stamp, and the
    first edit to that stamp's shape made an unchanged credential read as a
    refresh — a fabricated event in the one file whose whole job is to say what
    really happened. Two integers, a count, no token.
    """
    def iso(ms: float | None) -> str:
        if not ms:
            return "-"
        return datetime.datetime.fromtimestamp(ms / 1000).astimezone().isoformat(
            timespec="seconds")

    vals = (iso(mt * 1000 if mt else None), iso(acc_ms), iso(ref_ms), str(pids))
    try:
        last = HISTORY.read_text(encoding="utf-8").rstrip("\n").rsplit("\n", 1)[-1]
    except OSError:
        last = ""
    cols = last.split("\t")
    prev = tuple(cols[2:6]) if len(cols) >= 6 else None
    if prev == vals:
        return

    if prev is None:
        kind = "first-seen"
    elif prev[1:3] == vals[1:3]:
        kind = ("window-opened" if int(vals[3]) > int(prev[3])
                else "window-closed" if int(vals[3]) < int(prev[3])
                else "rewritten")
    elif mt is None:
        kind = "cleared"
    elif prev[2] != vals[2]:
        kind = "login"
    else:
        kind = "refresh"

    with HISTORY.open("a", encoding="utf-8") as f:
        f.write("\t".join((now().isoformat(timespec="seconds"), kind, *vals)) + "\n")


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_state(st: dict) -> None:
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, indent=2, sort_keys=True), encoding="utf-8")
    tmp.replace(STATE)


def post(message: str, action: str | None, detail: str, dry: bool) -> int:
    """One alert, through the fleet's own voice.

    `fleet-post.py` owns the identity and the thread; `--action` is the only
    thing that notifies, and almost every condition here is by definition one
    the owner must act on.

    **`action=None` is the exception, and it is deliberate.**
    `stopped_on_budget` reports a fleet that stopped correctly and needs
    nothing done before the window resets. Paging someone at 02:30 to tell them
    a safety worked is how a notification channel becomes a feed nobody reads
    -- which `fleet-post.py`'s own header names as the thing to avoid, and
    which would blunt the three conditions here that genuinely cannot wait.
    """
    cmd = [sys.executable, str(HERE / "fleet-post.py"), message,
           "--detail", detail]
    if action:
        cmd += ["--action", action]
    if dry:
        cmd.append("--dry-run")
    return subprocess.run(cmd).returncode


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true",
                    help="print what this pass sees and exit, sending nothing")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the alerts that would be sent, send nothing")
    ap.add_argument("--force", action="store_true",
                    help="ignore the once-per-episode stamps and re-send")
    ap.add_argument("--stale-after", type=int, default=STALE_MIN, metavar="MIN")
    ap.add_argument("--install-cron", action="store_true",
                    help="add the every-5-minutes crontab line and exit")
    args = ap.parse_args()

    if args.install_cron:
        return install_cron()

    latched = PUMP.exists()
    armed = LISTENER_STAMP.exists()
    # The latch and the listener's stamp together are the owner wanting the
    # fleet to run; the header says why the latch alone is not.
    meant = latched and armed
    tick = age_min(TICK)
    acc_ms, ref_ms, cred_mt = expiries()
    pids = claude_alive()
    last_sign = max((m for m in (mtime(TICK), mtime(LISTENER_STAMP)) if m is not None),
                    default=None)
    listener = pids if last_sign is None else could_be_listener(pids, last_sign)

    if not args.check and not args.dry_run:
        record(acc_ms, ref_ms, cred_mt, len(pids))

    conds: list[tuple[str, str, str, str, str]] = []  # key, id, msg, action, detail

    relogin = "run /login in a Claude Code window, then /fleet start"
    cred_state = "present" if cred_mt else "MISSING or unreadable"
    base = (f"pump latch: {'present' if latched else 'absent'}\n"
            f"listener: {'armed' if armed else 'not armed'}\n"
            f"tick: {'never' if tick is None else f'{tick:.0f} min old'}\n"
            f"claude processes: {len(pids)} {pids if pids else ''}\n"
            f"older than the last tick or arm: {len(listener)} "
            f"{listener if listener else ''}\n"
            f"credentials file: {cred_state}")

    # 1. The logout itself. Claude Code clears the file when a refresh is
    #    rejected, so an absent file while the fleet is meant to be running is
    #    not a missing config -- it is the moment the session died.
    if meant and cred_mt is None:
        conds.append((
            "logged_out", "missing",
            "Claude Code is logged out on this machine, so the fleet has stopped.",
            relogin, base))

    # 2. The refresh that did not happen. Nothing rewrote the file after the
    #    access token's own expiry passed, which is what "could not be
    #    refreshed" looks like from outside the process.
    elif meant and pids and acc_ms and cred_mt:
        acc = datetime.datetime.fromtimestamp(acc_ms / 1000).astimezone()
        overdue = (now() - acc).total_seconds() / 60
        if overdue > REFRESH_GRACE_MIN and cred_mt < acc_ms / 1000:
            conds.append((
                "refresh_failing", str(acc_ms),
                "Claude Code's login expired and did not renew itself, so the "
                "fleet is about to stop.",
                relogin,
                base + f"\naccess token expired {hhmm(acc)}, "
                       f"{overdue:.0f} min ago, and nothing rewrote the file"))

    # 3. The deadman proper. Stale tick, latch on, listener armed, and a
    #    window old enough to be the listener still open --
    #    SPLIT BY THE BUDGET, because those four facts describe two opposite
    #    situations and until 2026-09-09 this reported both as auth death.
    #
    #    The first burndown ended at 01:51 that morning by reaching its own 97%
    #    weekly cap, which is the mode working. This check fired "silent" at
    #    02:30 anyway -- a false positive, and the alert it sent told the owner
    #    to go re-login a session that was fine. Then the weekly reset at 06:59
    #    and the fleet did NOT come back: a leg's death wakes the listener, but
    #    nothing wakes a listener that stopped ticking, so five hours of a fresh
    #    week went by with 43 tasks queued and no alarm left to raise, because
    #    the one condition that covers this had already been spent on the
    #    expected stop half an hour after midnight.
    #
    #    So ask the gate. HOLD means the fleet stopped because it was told to;
    #    say so once, calmly, and note that it will not restart itself.
    #    PROCEED -- or DEGRADED, which `budget.md` is explicit must never be
    #    read as HOLD -- means the fleet could be running and is not, which is
    #    the wedge this file was written for. Neither branch starts anything:
    #    this alerts and does nothing else, and when the fleet runs is the
    #    owner's call.
    if meant and listener and tick is not None and tick >= args.stale_after:
        last = datetime.datetime.fromtimestamp(TICK.stat().st_mtime).astimezone()
        claims = claims_standing()
        held = (f"\nclaims standing: {len(claims)}"
                + (f" ({', '.join(claims)})" if claims else ""))
        verdict, why = budget_verdict()
        held += f"\nbudget: {verdict}" + (f" -- {why}" if why else "")
        if verdict == "HOLD":
            conds.append((
                "stopped_on_budget", f"{TICK.stat().st_mtime:.0f}",
                f"The fleet stopped at {hhmm(last)} because the usage gate says "
                f"HOLD. Nothing is wrong, and nothing will restart it by itself.",
                None,
                base + held))
        else:
            conds.append((
                "silent", f"{TICK.stat().st_mtime:.0f}",
                f"The fleet has made no progress since {hhmm(last)}, its windows "
                f"are still open, and the usage gate says {verdict} — so it "
                f"could be running and is not.",
                "look at the listener window; if it is logged out, run /login and "
                "/fleet start",
                base + held))

    # 4. The one that can be seen coming.
    if ref_ms:
        ref = datetime.datetime.fromtimestamp(ref_ms / 1000).astimezone()
        left_h = (ref - now()).total_seconds() / 3600
        for lead in LEAD_HOURS:
            if 0 < left_h <= lead:
                conds.append((
                    "expiry_soon", f"{ref_ms}:{lead}",
                    f"Claude Code's login expires in {left_h:.0f} hours, on "
                    f"{ref:%A %d %B at %H:%M}.",
                    "run /login before then, so the fleet does not stop while "
                    "you are not watching",
                    base + f"\nrefresh token expires {ref:%Y-%m-%d %H:%M %Z}"))
                break

    if args.check:
        print(f"latched={latched} armed={armed} tick={tick and round(tick)}min "
              f"claude_pids={pids} could_be_listener={listener}")
        if acc_ms:
            a = datetime.datetime.fromtimestamp(acc_ms / 1000).astimezone()
            print(f"access token expires {a:%Y-%m-%d %H:%M %Z}")
        if ref_ms:
            r = datetime.datetime.fromtimestamp(ref_ms / 1000).astimezone()
            print(f"refresh token expires {r:%Y-%m-%d %H:%M %Z} "
                  f"({(r - now()).days}d away)")
        print("would alert:", [c[0] for c in conds] or "nothing")
        return 0

    st = load_state()
    fired = {c[0] for c in conds}
    tick_id = None if mtime(TICK) is None else f"{mtime(TICK):.0f}"
    for gone in [k for k in st if k not in fired]:
        if gone in TICK_EPISODES and st[gone].get("id") == tick_id:
            continue  # the same stale tick is the same stoppage, already told
        del st[gone]  # the episode ended; let the next one speak

    rc = 0
    for key, ident, msg, action, detail in conds:
        if not args.force and st.get(key, {}).get("id") == ident:
            continue
        r = post(msg, action, detail, args.dry_run)
        if r == 2:
            print("fleet-deadman: no Slack credential configured; "
                  "nothing was sent", file=sys.stderr)
            return 2
        if r not in (0, 3):
            rc = 1
            continue
        if not args.dry_run:
            st[key] = {"id": ident, "at": now().isoformat(timespec="seconds")}
    if not args.dry_run:
        save_state(st)
    return rc


def install_cron() -> int:
    """Add the crontab line, idempotently.

    Every five minutes: the checks are four stat calls and one small JSON
    parse, and five minutes is the difference between finding out at breakfast
    and finding out seven hours late.
    """
    line = (f"*/5 * * * * {sys.executable} {Path(__file__).resolve()} "
            f">> {CONF.state_dir / 'deadman.log'} 2>&1")
    cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    existing = cur.stdout if cur.returncode == 0 else ""
    if str(Path(__file__).resolve()) in existing:
        print("fleet-deadman: already in the crontab")
        return 0
    block = existing.rstrip("\n")
    block += ("\n\n# The fleet's out-of-process deadman. Not a Claude session on\n"
              "# purpose: it has to survive the credential that everything else\n"
              "# shares. See embarch-fleet/scripts/fleet-deadman.py.\n" + line + "\n")
    p = subprocess.run(["crontab", "-"], input=block.lstrip("\n"), text=True)
    if p.returncode != 0:
        return 1
    print("fleet-deadman: installed\n  " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
