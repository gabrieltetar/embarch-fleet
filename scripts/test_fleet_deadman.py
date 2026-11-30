#!/usr/bin/env python3
"""fleet-deadman.py's conditions against a scratch state dir.

    python3 scripts/test_fleet_deadman.py

The process table, the budget gate and the Slack post are stubbed; the latch,
the listener's stamp, the tick and the credentials are real files.
"""
import json
import os
import re
import sys
import tempfile
import time
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

HERE = Path(__file__).resolve().parent

TMP = tempfile.TemporaryDirectory()
ROOT = Path(TMP.name)
_toml = re.sub(r'^root = ".*"$', f'root = "{ROOT}"',
               (HERE.parent / "fleet.toml").read_text(), flags=re.M)
(ROOT / "fleet.toml").write_text(_toml)
LOGIN = ROOT / "login"
os.environ["EMBARCH_FLEET_CONF"] = str(ROOT / "fleet.toml")
os.environ["CLAUDE_CONFIG_DIR"] = str(LOGIN)
dm = SourceFileLoader("fleet_deadman", str(HERE / "fleet-deadman.py")).load_module()

HOUR = 3600


class Deadman(unittest.TestCase):
    def setUp(self):
        self.now = time.time()
        for d in (dm.CONF.state_dir, LOGIN):
            d.mkdir(parents=True, exist_ok=True)
            for f in d.rglob("*"):
                if f.is_file():
                    f.unlink()
        self.sent = []
        self.procs = {}  # pid -> start, epoch seconds
        dm.post = lambda msg, action, detail, dry: self.sent.append(msg) or 0
        dm.budget_verdict = lambda: ("PROCEED", "")
        dm.claude_alive = lambda: sorted(self.procs)
        dm.started_at = lambda pid: self.procs.get(pid)
        sys.argv = ["fleet-deadman.py"]

    def touch(self, path: Path, ago_s: float) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        os.utime(path, (self.now - ago_s, self.now - ago_s))

    def fleet(self, latched=True, armed=True, tick_ago=3 * HOUR):
        if latched:
            dm.PUMP.write_text("mode=normal\n")
        if armed:
            self.touch(dm.LISTENER_STAMP, 2 * 24 * HOUR)
        self.touch(dm.TICK, tick_ago)

    def logged_in(self):
        ms = int((self.now + 8 * HOUR) * 1000)
        (LOGIN / ".credentials.json").write_text(json.dumps({"claudeAiOauth": {
            "expiresAt": ms, "refreshTokenExpiresAt": ms + 30 * 24 * HOUR * 1000}}))

    def pass_(self):
        self.assertEqual(dm.main(), 0)
        sent, self.sent = self.sent, []
        return sent

    def test_a_wedged_listener_still_alerts(self):
        self.fleet()
        self.logged_in()
        self.procs = {100: self.now - 30 * 24 * HOUR}
        sent = self.pass_()
        self.assertEqual(len(sent), 1)
        self.assertIn("could be running and is not", sent[0])

    def test_a_latch_left_by_a_disarm_is_silent(self):
        # 2026-11-27: /fleet stop in the listener window cleared the stamp and
        # its login, kept the latch; no login recorded reads as logged out.
        self.fleet(armed=False)
        self.procs = {100: self.now - 30 * 24 * HOUR}
        self.assertEqual(self.pass_(), [])

    def test_a_logout_alerts_while_armed(self):
        self.fleet(tick_ago=60)
        sent = self.pass_()
        self.assertEqual(len(sent), 1)
        self.assertIn("logged out", sent[0])

    def test_a_window_opened_after_the_last_tick_is_not_the_listener(self):
        self.fleet()
        self.logged_in()
        self.procs = {200: self.now - 10 * 60}
        self.assertEqual(self.pass_(), [])

    def test_a_listener_armed_after_the_last_tick_counts(self):
        # Armed an hour ago, never ticked since: the process that armed it
        # started before the stamp, so it is the listener and the fleet is wedged.
        self.fleet(tick_ago=3 * 24 * HOUR)
        self.touch(dm.LISTENER_STAMP, HOUR)
        self.logged_in()
        self.procs = {100: self.now - 2 * HOUR}
        self.assertEqual(len(self.pass_()), 1)

    def test_an_unreadable_start_counts(self):
        self.fleet()
        self.logged_in()
        self.procs = {100: None}
        self.assertEqual(len(self.pass_()), 1)

    def test_one_alert_per_stale_tick_across_vs_code_closing(self):
        self.fleet()
        self.logged_in()
        old = {100: self.now - 30 * 24 * HOUR}
        self.procs = dict(old)
        self.assertEqual(len(self.pass_()), 1)
        self.procs = {}
        self.assertEqual(self.pass_(), [])
        self.procs = dict(old)
        self.assertEqual(self.pass_(), [], "same stale tick, already reported")
        # The fleet ran again and stopped again: a new stoppage speaks.
        self.touch(dm.TICK, 2 * HOUR)
        self.assertEqual(len(self.pass_()), 1)

    def test_a_logout_after_a_relogin_alerts_again(self):
        self.fleet(tick_ago=60)
        self.assertEqual(len(self.pass_()), 1)
        self.logged_in()
        self.assertEqual(self.pass_(), [])
        (LOGIN / ".credentials.json").unlink()
        self.assertEqual(len(self.pass_()), 1)


if __name__ == "__main__":
    try:
        unittest.main()
    finally:
        TMP.cleanup()
