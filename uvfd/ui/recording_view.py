# -*- coding: utf-8 -*-
"""
Looking through a saved session recording (REC -> "Save as..."): the chosen
measurements over the whole recording, pauses shaded, events marked, a
cursor that reads every chosen value, and the event list beside it.
"""

from __future__ import annotations

import bisect
import math
import subprocess

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QFontMetricsF, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QHBoxLayout, QHeaderView, QListWidget,
                               QListWidgetItem, QTableWidget, QTableWidgetItem, QWidget)

from .. import drive as D
from .. import i18n
from ..i18n import tr
from ..recorder import LoadedRecording
from . import theme as th
from .common import btn, label
from .dialogs import Dialog, style_table
from .widgets import Card

DEFAULT_SERIES = ["run_hz", "set_hz", "out_a", "dc_bus"]
GAP_S = 3.0                       # no sample for longer than this = a break in the line


def palette() -> list[str]:
    return [th.ACCENT, th.BLUE, th.AMBER, th.VIOLET, th.RED, th.GREEN]


def tfmt(t: float, frac: bool = False) -> str:
    """Seconds since the session start as m:ss / h:mm:ss (with tenths when `frac`)."""
    neg = t < 0
    t = abs(t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    sec = ("%04.1f" % s) if frac else ("%02d" % int(s))
    out = ("%d:%02d:%s" % (h, m, sec)) if h else ("%d:%s" % (m, sec))
    return ("-" if neg else "") + out


def series_title(key: str) -> tuple[str, str, int]:
    """(title, unit, decimals) of a column."""
    m = D.MON_BY_KEY.get(key)
    if m is not None:
        return m.title(i18n.lang()), m.unit, m.dec if key != "out_a" else 2
    if key == "fault":
        return tr("rec_fault_col"), "", 0
    return key, "", 2


def event_color(text: str) -> str:
    if text.startswith("FAULT"):
        return th.RED
    if text.startswith("REC"):
        return th.VIOLET
    if text.startswith(("CMD", "SET HZ")):
        return th.BLUE
    if text.startswith("LINK"):
        return th.AMBER
    if text.startswith("WRITE"):
        return th.AMBER
    return th.MUTED


def axis_text(v: float) -> str:
    return "%g" % round(v, 2)


def lane_scale(vals) -> tuple[float, float]:
    """From zero for most values; zoomed in for a value that sits high (DC bus ~540 V,
    a temperature) so its dips show; symmetric around zero when it goes negative."""
    lo_v, hi_v = min(vals), max(vals)
    if lo_v < 0:
        m = _nice(max(abs(lo_v), abs(hi_v)))
        return -m, m
    if hi_v <= 0:
        return 0.0, 1.0
    if lo_v > 0.4 * hi_v:
        step = _nice(max((hi_v - lo_v) / 2, hi_v * 0.005))
        lo = math.floor(lo_v / step) * step
        hi = math.ceil(hi_v / step) * step
        if hi - lo < 2 * step:
            hi = lo + 2 * step
        return lo, hi
    return 0.0, _nice(hi_v)


def _nice(v: float) -> float:
    if v <= 0:
        return 1.0
    e = 10 ** math.floor(math.log10(v))
    for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if v <= m * e + 1e-12:
            return m * e
    return 10 * e


class RecordingChart(QWidget):
    """The whole recording against t_s. Wheel zooms, drag moves, double-click shows everything."""
    cursor_moved = Signal(float)

    L, R, T, B = 60, 18, 16, 30

    def __init__(self, rec: LoadedRecording, parent=None):
        super().__init__(parent)
        self.rec = rec
        self.keys: list[str] = []
        self.colors: dict[str, str] = {}
        self.x0, self.x1 = rec.span
        self.cursor: float | None = None
        self._drag = None
        self.setMouseTracking(True)
        self.setMinimumHeight(300)
        self.setCursor(Qt.CrossCursor)

    # ------------------------------------------------------------ view
    def set_series(self, keys: list[str], colors: dict[str, str]):
        self.keys, self.colors = list(keys), dict(colors)
        self.update()

    def reset_view(self):
        self.x0, self.x1 = self.rec.span
        self.update()

    def set_cursor(self, t: float, center: bool = True):
        self.cursor = t
        if center and not (self.x0 <= t <= self.x1):
            w = self.x1 - self.x0
            lo, hi = self.rec.span
            self.x0 = max(lo, min(t - w / 2, hi - w))
            self.x1 = self.x0 + w
        self.update()

    def plot_rect(self) -> QRectF:
        return QRectF(self.L, self.T, max(10, self.width() - self.L - self.R), max(10, self.height() - self.T - self.B))

    def x_of(self, t: float, r: QRectF) -> float:
        return r.left() + (t - self.x0) / (self.x1 - self.x0) * r.width()

    def t_of(self, x: float, r: QRectF) -> float:
        return self.x0 + (x - r.left()) / r.width() * (self.x1 - self.x0)

    def nearest(self, t: float) -> int | None:
        ts = self.rec.t
        if not ts:
            return None
        i = bisect.bisect_left(ts, t)
        if i >= len(ts):
            return len(ts) - 1
        if i > 0 and t - ts[i - 1] < ts[i] - t:
            return i - 1
        return i

    # ------------------------------------------------------------ mouse
    def mouseMoveEvent(self, e):
        r = self.plot_rect()
        x = e.position().x()
        if self._drag is not None:
            x_start, a0, a1 = self._drag
            dt = (x - x_start) / r.width() * (a1 - a0)
            lo, hi = self.rec.span
            w = a1 - a0
            self.x0 = max(lo, min(a0 - dt, hi - w))
            self.x1 = self.x0 + w
        self.cursor = max(self.x0, min(self.x1, self.t_of(x, r)))
        self.cursor_moved.emit(self.cursor)
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag = (e.position().x(), self.x0, self.x1)

    def mouseReleaseEvent(self, e):
        self._drag = None

    def mouseDoubleClickEvent(self, e):
        self.reset_view()

    def wheelEvent(self, e):
        r = self.plot_rect()
        steps = e.angleDelta().y() / 120.0
        if not steps:
            return
        f = 0.8 ** steps
        at = self.t_of(e.position().x(), r)
        lo, hi = self.rec.span
        w = min(hi - lo, max(2.0, (self.x1 - self.x0) * f))
        x0 = at - (at - self.x0) * w / (self.x1 - self.x0)
        self.x0 = max(lo, min(x0, hi - w))
        self.x1 = self.x0 + w
        self.update()

    # ------------------------------------------------------------ paint
    def lanes(self) -> list[tuple[str, list[str]]]:
        """Chosen measurements grouped by unit, in the order they were chosen."""
        out: list[tuple[str, list[str]]] = []
        for key in self.keys:
            unit = series_title(key)[1]
            for u, ks in out:
                if unit and u == unit:
                    ks.append(key)
                    break
            else:
                out.append((unit, [key]))
        return out

    def series_path(self, ys, i0, i1, r, y_of, many) -> QPainterPath:
        """Line through the samples; a pause or a missing value breaks it. Dense data is drawn
        as min/max per pixel so a 10-hour recording paints as fast as a minute."""
        rec = self.rec
        path = QPainterPath()
        pen_down = False
        last_t = None
        bucket = None                       # [x, min, max]

        def flush():
            nonlocal pen_down
            if bucket is None:
                return
            bx, bmin, bmax = bucket
            if pen_down:
                path.lineTo(bx, y_of(bmin))
            else:
                path.moveTo(bx, y_of(bmin))
                pen_down = True
            if bmax != bmin:
                path.lineTo(bx, y_of(bmax))

        for i in range(i0, i1):
            v = ys[i] if i < len(ys) else None
            ti = rec.t[i]
            if v is None or (last_t is not None and ti - last_t > GAP_S):
                flush()
                bucket, pen_down = None, False
                last_t = ti
                if v is None:
                    continue
            last_t = ti
            x = self.x_of(ti, r)
            if many:
                bx = float(int(x))
                if bucket is not None and bucket[0] == bx:
                    bucket[1], bucket[2] = min(bucket[1], v), max(bucket[2], v)
                    continue
                flush()
                bucket = [bx, v, v]
            elif pen_down:
                path.lineTo(x, y_of(v))
            else:
                path.moveTo(x, y_of(v))
                pen_down = True
        flush()
        return path

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.plot_rect()
        rec = self.rec
        span = self.x1 - self.x0

        # pauses
        p.setPen(Qt.NoPen)
        p.setBrush(th.qc(th.FAINT, 34))
        p.setFont(th.font(7.5, 600))
        for a, b in rec.pauses:
            if b < self.x0 or a > self.x1:
                continue
            xa, xb = self.x_of(max(a, self.x0), r), self.x_of(min(b, self.x1), r)
            p.setPen(Qt.NoPen)
            p.drawRect(QRectF(xa, r.top(), max(1.0, xb - xa), r.height()))
            if xb - xa > 34:
                p.setPen(th.qc(th.MUTED))
                p.drawText(QRectF(xa, r.top() + 4, xb - xa, 14), Qt.AlignHCenter, tr("rec_pause"))

        # time grid
        step = next((x for x in (0.5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 900, 1800, 3600, 7200, 14400)
                     if span / x <= 9), 28800)
        p.setFont(th.font(7.5, 500, tabular=True))
        t = math.ceil(self.x0 / step) * step
        while t <= self.x1:
            x = self.x_of(t, r)
            p.setPen(QPen(th.qc(th.BORDER_SOFT), 1))
            p.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
            p.setPen(th.qc(th.FAINT))
            txt = tfmt(t, frac=step < 1)
            p.drawText(QPointF(x - QFontMetricsF(p.font()).horizontalAdvance(txt) / 2, r.bottom() + 16), txt)
            t += step

        # events: faults / lost link as lines through every lane, the rest as ticks on top
        for te, _clock, text in rec.events:
            if te < self.x0 or te > self.x1 or text.startswith("PARAM"):
                continue
            x = self.x_of(te, r)
            col = event_color(text)
            if text.startswith(("FAULT", "LINK LOST")):
                p.setPen(QPen(th.qc(col, 200), 1.4, Qt.DashLine))
                p.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
            else:
                p.setPen(QPen(th.qc(col, 210), 2))
                p.drawLine(QPointF(x, r.top() - 8), QPointF(x, r.top() - 2))

        # lanes: one per unit (both Hz together, V, A ...), each on its own scale
        i0 = max(0, bisect.bisect_left(rec.t, self.x0) - 1)
        i1 = min(len(rec.t), bisect.bisect_right(rec.t, self.x1) + 1)
        groups = self.lanes()
        n = max(1, len(groups))
        gap = 16
        lane_h = (r.height() - gap * (n - 1)) / n
        many = (i1 - i0) > r.width() * 2
        for li, (unit, keys) in enumerate(groups):
            lr = QRectF(r.left(), r.top() + li * (lane_h + gap), r.width(), lane_h)
            vis = [v for key in keys for v in (rec.series.get(key) or [])[i0:i1] if v is not None]
            lo, hi = lane_scale(vis) if vis else (0.0, 1.0)
            p.setFont(th.font(7.5, 600, tabular=True))
            for k in range(3):
                y = lr.top() + lr.height() * k / 2
                p.setPen(QPen(th.qc(th.BORDER if k == 2 else th.BORDER_SOFT), 1))
                p.drawLine(QPointF(lr.left(), y), QPointF(lr.right(), y))
                p.setPen(th.qc(th.FAINT))
                p.drawText(QRectF(0, y - 8, self.L - 8, 16), Qt.AlignRight | Qt.AlignVCenter,
                           axis_text(hi - (hi - lo) * k / 2))

            def y_of(v, lr=lr, lo=lo, hi=hi):
                return lr.bottom() - (v - lo) / (hi - lo) * lr.height()

            for key in keys:
                path = self.series_path(rec.series.get(key) or [], i0, i1, r, y_of, many)
                p.save()
                p.setClipRect(lr.adjusted(-1, -3, 1, 3))
                p.setBrush(Qt.NoBrush)
                p.setPen(QPen(th.qc(self.colors.get(key, th.ACCENT)), 1.7))
                p.drawPath(path)
                p.restore()

            # lane name, top left, readable over the lines
            p.setFont(th.font(8, 700))
            fm = QFontMetricsF(p.font())
            x = lr.left() + 6
            names = [(series_title(k)[0], self.colors.get(k, th.ACCENT)) for k in keys]
            if unit:
                names.append((unit, th.FAINT))
            for txt, col in names:
                w = fm.horizontalAdvance(txt)
                p.fillRect(QRectF(x - 4, lr.top() + 3, w + 8, 17), th.qc(th.SURFACE, 225))
                p.setPen(th.qc(col))
                p.drawText(QPointF(x, lr.top() + 16), txt)
                x += w + 12

        # cursor + readout
        if self.cursor is not None and self.x0 <= self.cursor <= self.x1:
            x = self.x_of(self.cursor, r)
            p.setPen(QPen(th.qc(th.TEXT, 120), 1))
            p.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
            i = self.nearest(self.cursor)
            if i is not None:
                lines = [("%s  ·  %s  ·  %s" % (tfmt(rec.t[i], True), rec.clock[i], rec.status[i] or "—"), th.TEXT)]
                for key in self.keys:
                    v = (rec.series.get(key) or [None] * (i + 1))[i]
                    title, unit, dec = series_title(key)
                    val = "—" if v is None else ("%.*f" % (dec, v)) + (" " + unit if unit else "")
                    lines.append(("%s: %s" % (title, val), self.colors.get(key, th.TEXT)))
                p.setFont(th.font(8.5, 600, tabular=True))
                fm = QFontMetricsF(p.font())
                w = max(fm.horizontalAdvance(t_) for t_, _ in lines) + 20
                h = len(lines) * 17 + 10
                bx = x + 12 if x + 12 + w < r.right() else x - 12 - w
                box = QRectF(bx, r.top() + 8, w, h)
                p.setPen(QPen(th.qc(th.BORDER), 1))
                p.setBrush(th.qc(th.SURFACE, 240))
                p.drawRoundedRect(box, 8, 8)
                for k, (t_, col) in enumerate(lines):
                    p.setPen(th.qc(col))
                    p.drawText(QPointF(box.left() + 10, box.top() + 19 + k * 17), t_)
        p.end()


class RecordingDialog(Dialog):
    def __init__(self, parent, rec: LoadedRecording):
        super().__init__(parent, tr("rec_view_title", rec.path.name), 1320, 820)
        self.rec = rec
        self.want_other = False
        m = rec.meta
        summary = "  ·  ".join(x for x in (m.get("drive", ""), m.get("link", ""), m.get("recorded", ""),
                                           m.get("app", "")) if x)
        s = label(summary, "Muted", th.font(9.5), wrap=True)
        s.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.lay.addWidget(s)

        body = QHBoxLayout()
        body.setSpacing(12)

        # measurements to show
        left = Card(tr("rec_series"))
        left.setFixedWidth(250)
        self.pick = QListWidget()
        self.pick.setObjectName("Nav")
        self.pick.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.pick.setTextElideMode(Qt.ElideRight)
        keys = [c for c in rec.columns if c in rec.series and any(v is not None for v in rec.series[c])]
        keys.sort(key=lambda c: c == "fault")              # the fault number last, measurements first
        for key in keys:
            title, unit, _ = series_title(key)
            it = QListWidgetItem("%s%s" % (title, " (%s)" % unit if unit else ""))
            it.setData(Qt.UserRole, key)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Checked if key in DEFAULT_SERIES else Qt.Unchecked)
            it.setToolTip(key)
            self.pick.addItem(it)
        self.pick.itemChanged.connect(self.apply_series)
        left.lay.addWidget(self.pick, 1)
        body.addWidget(left)

        # chart
        mid = Card()
        self.chart = RecordingChart(rec)
        mid.lay.addWidget(self.chart, 1)
        hint = label(tr("rec_hint"), "Faint", th.font(8.5))
        mid.lay.addWidget(hint)
        body.addWidget(mid, 1)

        # events
        right = Card(tr("rec_events"))
        right.setFixedWidth(360)
        self.cb_params = QCheckBox(tr("rec_show_params"))
        self.cb_params.toggled.connect(self.fill_events)
        right.head.addWidget(self.cb_params)
        self.events = QTableWidget(0, 2)
        style_table(self.events)
        self.events.verticalHeader().setVisible(False)
        self.events.verticalHeader().setDefaultSectionSize(26)
        self.events.horizontalHeader().setVisible(False)
        self.events.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.events.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.events.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.events.setWordWrap(False)
        self.events.cellClicked.connect(self.goto_event)
        right.lay.addWidget(self.events, 1)
        body.addWidget(right)
        self.lay.addLayout(body, 1)

        if not rec.t:
            self.lay.addWidget(label(tr("rec_empty"), "Muted"))

        b_full = btn(tr("rec_full"), "small")
        b_full.clicked.connect(self.chart.reset_view)
        b_folder = btn(tr("rec_folder"), "small")
        b_folder.clicked.connect(self.show_in_folder)
        b_other = btn(tr("rec_open_other"), "small")
        b_other.clicked.connect(self.open_other)
        b_close = btn(tr("close"))
        b_close.clicked.connect(self.accept)
        row = QHBoxLayout()
        for b in (b_full, b_folder, b_other):
            row.addWidget(b)
        row.addStretch(1)
        row.addWidget(b_close)
        self.lay.addLayout(row)

        self.apply_series()
        self.fill_events()

    def apply_series(self, *_):
        keys = []
        for k in range(self.pick.count()):
            it = self.pick.item(k)
            if it.checkState() == Qt.Checked:
                keys.append(it.data(Qt.UserRole))
        pal = palette()
        colors = {key: pal[n % len(pal)] for n, key in enumerate(keys)}
        self.pick.blockSignals(True)
        for k in range(self.pick.count()):
            it = self.pick.item(k)
            key = it.data(Qt.UserRole)
            it.setForeground(th.qc(colors[key]) if key in colors else th.qc(th.MUTED))
        self.pick.blockSignals(False)
        self.chart.set_series(keys, colors)

    def fill_events(self, *_):
        show_params = self.cb_params.isChecked()
        rows = [e for e in self.rec.events if show_params or not e[2].startswith("PARAM")]
        self.events.setRowCount(len(rows))
        self.event_t = []
        for n, (t, clock, text) in enumerate(rows):
            a = QTableWidgetItem(tfmt(t))
            a.setToolTip(clock)
            a.setForeground(th.qc(th.FAINT))
            a.setFont(th.font(8.5, 600, tabular=True))
            b = QTableWidgetItem(text)
            b.setToolTip("%s  ·  %s\n%s" % (tfmt(t, True), clock, text))
            b.setForeground(th.qc(event_color(text)))
            b.setFont(th.font(8.5, 600 if not text.startswith("PARAM") else 400))
            self.events.setItem(n, 0, a)
            self.events.setItem(n, 1, b)
            self.event_t.append(t)

    def goto_event(self, row: int, _col: int = 0):
        if 0 <= row < len(self.event_t):
            self.chart.set_cursor(self.event_t[row], center=True)

    def show_in_folder(self):
        try:
            subprocess.Popen('explorer /select,"%s"' % str(self.rec.path))
        except OSError:
            pass

    def open_other(self):
        self.want_other = True
        self.accept()
