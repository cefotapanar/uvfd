# -*- coding: utf-8 -*-
"""
Session recording: everything the program reads from the drive, kept in
MEMORY only, for one connection session.

    connect      -> a new, empty session (nothing is recorded yet)
    REC          -> samples are added; again REC -> paused ("REC STOP" mark)
    REC again    -> continues in the SAME session ("REC START" mark), the
                    gap shows in t_s
    Save as...   -> the whole session so far into one CSV file
    disconnect   -> the session is thrown away

The file is meant to be read by a person or handed over for analysis: plain
CSV (comma, decimal point, UTF-8), a commented header that says what every
column is, one row per monitoring poll, and events (REC marks, commands, the
setpoint, parameter values as they were read or written, faults, link loss)
as rows of their own. `pandas.read_csv(path, comment="#")` reads it.
"""

from __future__ import annotations

import csv
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from . import drive as D

STATUS_TEXT = {D.ST_FWD: "FWD", D.ST_REV: "REV", D.ST_STOP: "STOP"}
MAX_LINES = 2_000_000          # ~ 2 days at 4 samples/s - then recording stops by itself
FIXED = ["t_s", "time", "event", "status", "fault"]


def _field(v) -> str:
    s = "" if v is None else str(v)
    if any(c in s for c in ',"\n\r'):
        s = '"' + s.replace('"', '""') + '"'
    return s


def csv_line(fields) -> str:
    return ",".join(_field(f) for f in fields)


def hms(seconds: float) -> str:
    s = int(round(seconds))
    return "%02d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)


class SessionRecorder:
    """One connection session. GUI thread only."""

    def __init__(self, cat, meta: dict | None = None, t0: float | None = None):
        self.cat = cat
        self.meta = dict(meta or {})
        self.t0 = time.time() if t0 is None else t0
        self.lines: list[str] = []
        self.recording = False
        self.parts = 0
        self.n_samples = 0
        self.saved_samples = 0
        self.saved_path: Path | None = None
        self.u0: dict[int, int] = {}            # latest raw U0 values (fast + slow)
        self.known: dict[str, int] = {}         # latest parameter values
        self.logged: dict[str, int] = {}        # parameter values already written as events
        self.fault = 0
        self._rec_from = 0.0
        self._rec_total = 0.0
        self.columns = FIXED + [m.key for m in D.MONITOR]

    # ------------------------------------------------------------ state
    @property
    def has_data(self) -> bool:
        return self.n_samples > 0

    @property
    def unsaved(self) -> bool:
        return self.n_samples > self.saved_samples

    def recorded_seconds(self, now: float | None = None) -> float:
        extra = ((time.time() if now is None else now) - self._rec_from) if self.recording else 0.0
        return self._rec_total + max(0.0, extra)

    def _t(self, t: float | None) -> tuple[str, str]:
        t = time.time() if t is None else t
        return "%.3f" % (t - self.t0), datetime.fromtimestamp(t).strftime("%H:%M:%S.%f")[:-3]

    def _add(self, fields) -> None:
        self.lines.append(csv_line(fields))
        if len(self.lines) >= MAX_LINES and self.recording:
            self.stop(reason="memory limit")

    # ------------------------------------------------------------ REC button
    def start(self, t: float | None = None) -> None:
        if self.recording:
            return
        self.recording = True
        self.parts += 1
        t = time.time() if t is None else t
        self._rec_from = t
        self.event("REC START (part %d)" % self.parts, t)
        self._log_params(self.known, "PARAM", t)

    def stop(self, t: float | None = None, reason: str = "") -> None:
        if not self.recording:
            return
        t = time.time() if t is None else t
        self.event("REC STOP" + (" (%s)" % reason if reason else ""), t)
        self._rec_total += max(0.0, t - self._rec_from)
        self.recording = False

    def toggle(self) -> bool:
        if self.recording:
            self.stop()
        else:
            self.start()
        return self.recording

    # ------------------------------------------------------------ what was read
    def event(self, text: str, t: float | None = None) -> None:
        if self.recording:
            ts, clock = self._t(t)
            self._add([ts, clock, text] + [""] * (len(self.columns) - 3))

    def sample(self, snap: D.Snapshot) -> None:
        """A fast poll (U0-00..11, status, fault). Slow polls go to `slow`."""
        if not snap.ok:
            return
        self.u0.update(snap.u0)
        if snap.fault != self.fault:
            if snap.fault:
                self.event("FAULT %s %s" % (D.fault_code_label(snap.fault), D.fault_text(snap.fault, "en")), snap.t)
            else:
                self.event("FAULT CLEARED (was %s)" % D.fault_code_label(self.fault), snap.t)
            self.fault = snap.fault
        if not self.recording or snap.t < self._rec_from:      # a poll taken just before REC
            return
        ts, clock = self._t(snap.t)
        row = [ts, clock, "", STATUS_TEXT.get(snap.status, snap.status), snap.fault]
        p022, pd06 = self.known.get("P0-22", 2), self.known.get("PD-06", 0)
        for m in D.MONITOR:
            raw = self.u0.get(m.idx)
            if raw is None:
                row.append("")
                continue
            if m.signed and raw > 32767:
                raw -= 65536
            dec = D.mon_dec(m, p022, pd06)
            row.append(("%.*f" % (dec, raw / 10 ** dec)) if dec else str(raw))
        self._add(row)
        self.n_samples += 1

    def slow(self, u0: dict) -> None:
        """Slow poll (U0-12 and up): kept and carried into the next samples."""
        self.u0.update(u0)

    def values(self, vals: dict, why: str = "") -> None:
        """Parameter values as the bus read (or wrote) them."""
        got = {k: v for k, v in vals.items() if v is not None}
        self.known.update(got)
        self._log_params(got, "WRITE" if why == "write" else "PARAM")

    def _log_params(self, vals: dict, kind: str, t: float | None = None) -> None:
        if not self.recording:
            return
        for code in sorted(vals):
            raw = vals[code]
            if self.logged.get(code) == raw:
                continue
            self.logged[code] = raw
            self.event("%s %s" % (kind, self.describe(code, raw)), t)

    def describe(self, code: str, raw: int) -> str:
        p = self.cat.get(code) if self.cat is not None else None
        if p is None:
            return "%s=%s" % (code, raw)
        text = "%s=%s" % (code, p.fmt(raw, True))
        opt = p.option_text(raw)
        if opt:
            text += " (%s)" % opt
        if p.name and p.name != code:
            text += " | " + p.name
        return text

    # ------------------------------------------------------------ file
    def header(self, saved: datetime | None = None) -> list[str]:
        m = self.meta
        saved = saved or datetime.now()
        out = [
            "UVFD session recording - one file per connection session",
            "app: UVFD %s" % m.get("app", "?"),
            "saved: %s" % saved.strftime("%Y-%m-%d %H:%M:%S"),
            "session start: %s (t_s = 0)" % datetime.fromtimestamp(self.t0).strftime("%Y-%m-%d %H:%M:%S"),
            "link: %s" % m.get("link", "?"),
            "drive: %s" % m.get("drive", "?"),
            "recorded: %s in %d part(s), %d samples" % (hms(self.recorded_seconds()), self.parts, self.n_samples),
            "sampling: one row per fast poll (every ~%s ms, slower while a long job runs): U0-00..U0-11, "
            "status (0x3000) and fault (0x8000); U0-12 and up are read every ~1.5 s and carried forward "
            "until the next read" % m.get("poll_ms", "250"),
            "events: REC START / REC STOP mark pauses (the gap shows in t_s); CMD / SET HZ = what this "
            "program sent; PARAM = parameter value as read from the drive (logged when first seen or "
            "changed); WRITE = value written and read back; FAULT; LINK",
            "status: FWD / REV / STOP; fault: 0 = none, else the E-xx number (see FAULT events)",
            "columns:",
            "  t_s           seconds since the session started (connect)",
            "  time          wall clock HH:MM:SS.mmm",
            "  event         text of an event row (empty on sample rows)",
            "  status        drive status",
            "  fault         active fault number",
        ]
        for mon in D.MONITOR:
            unit = " [%s]" % mon.unit if mon.unit else ""
            extra = ""
            if mon.key == "di":
                extra = " - bit0 = %s ... bit%d = %s" % (D.DI_BITS[0], len(D.DI_BITS) - 1, D.DI_BITS[-1])
            elif mon.key == "do":
                extra = " - bits: " + ", ".join("bit%d = %s" % (k, n) for k, n in enumerate(D.DO_BITS))
            out.append("  %-13s U0-%02d %s%s%s" % (mon.key, mon.idx, mon.en, unit, extra))
        return ["# " + line for line in out]

    def write(self, path, saved: datetime | None = None) -> Path:
        path = Path(path)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            for line in self.header(saved):
                f.write(line + "\n")
            f.write(csv_line(self.columns) + "\n")
            for line in self.lines:
                f.write(line + "\n")
        self.saved_samples = self.n_samples
        self.saved_path = path
        return path

    def default_name(self) -> str:
        tag = self.meta.get("file_tag") or "drive"
        return "uvfd_%s_%s.csv" % (tag, datetime.fromtimestamp(self.t0).strftime("%Y%m%d_%H%M"))


# ================================================================ reading a saved file

@dataclass
class LoadedRecording:
    """A saved session file, ready to look at."""
    path: Path
    header: list = field(default_factory=list)       # header lines, without "# "
    meta: dict = field(default_factory=dict)         # "drive", "link", "recorded", "saved", ...
    columns: list = field(default_factory=list)
    t: list = field(default_factory=list)            # t_s of every sample row
    clock: list = field(default_factory=list)
    status: list = field(default_factory=list)
    series: dict = field(default_factory=dict)       # column -> [float | None] per sample
    events: list = field(default_factory=list)       # (t_s, clock, text)
    pauses: list = field(default_factory=list)       # (REC STOP t_s, next REC START t_s)

    @property
    def span(self) -> tuple[float, float]:
        if not self.t:
            return 0.0, 1.0
        return self.t[0], max(self.t[-1], self.t[0] + 1.0)


def _num(s: str):
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def load_recording(path) -> LoadedRecording:
    """Reads a file written by SessionRecorder.write. ValueError if it is something else."""
    path = Path(path)
    rec = LoadedRecording(path=path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        body = []
        for line in f:
            if line.startswith("#"):
                text = line[1:].rstrip("\r\n")
                rec.header.append(text[1:] if text.startswith(" ") else text)
            elif line.strip():
                body.append(line)
    rows = csv.reader(body)
    try:
        rec.columns = next(rows)
    except StopIteration:
        raise ValueError("empty file")
    if rec.columns[:3] != ["t_s", "time", "event"]:
        raise ValueError("no t_s / time / event columns")
    for h in rec.header:
        k, sep, v = h.partition(": ")
        if sep and k and not k.startswith(" "):
            rec.meta[k.strip()] = v.strip()
    numeric = [c for c in rec.columns[3:] if c != "status"]
    idx = {c: rec.columns.index(c) for c in rec.columns}
    for c in numeric:
        rec.series[c] = []
    stop_at = None
    for row in rows:
        if len(row) < 3:
            continue
        t = _num(row[0])
        if t is None:
            continue
        if row[2]:
            rec.events.append((t, row[1], row[2]))
            if row[2].startswith("REC STOP"):
                stop_at = t
            elif row[2].startswith("REC START") and stop_at is not None:
                rec.pauses.append((stop_at, t))
                stop_at = None
            continue
        row = row + [""] * (len(rec.columns) - len(row))
        rec.t.append(t)
        rec.clock.append(row[1])
        rec.status.append(row[idx["status"]] if "status" in idx else "")
        for c in numeric:
            rec.series[c].append(_num(row[idx[c]]))
    return rec
