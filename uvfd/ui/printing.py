# -*- coding: utf-8 -*-
"""
The parameter sheet for the cabinet door: a small slip, not a report.

    Параметри:                       model · BIOS · date
    Параметар | Фабрички | Подесено | Опис
    P0-10     | 50.00 Hz | 400.0 Hz | Maximum frequency
    ...

Drawn straight onto the printer (no HTML layout - Qt's rich text paginated a
32-row table into 33 pages), about 12 cm wide at the top of the page with a
dashed line to cut along. Before printing, a small window lets the user untick
what does not belong on the slip. "Microsoft Print to PDF" gives a PDF.
"""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QFont, QFontMetricsF, QPainter, QPen
from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QHeaderView, QTableWidget, QTableWidgetItem)

from ..catalog import Param
from ..i18n import tr
from . import theme as th
from .common import btn, label

SHEET_MM = 124.0                          # width of the slip
COLS_MM = (17.0, 22.0, 22.0)              # parameter, factory, set - the description takes the rest
PAD_MM = 3.0


def to_signed(p: Param, raw):
    return raw - 65536 if raw is not None and p.signed and raw > 32767 else raw


def changed_rows(cat, values: dict, factory_of) -> list[tuple[Param, int, int]]:
    """(param, value, factory) for every readable setting that differs from factory.

    `values` are raw numbers as the drive holds them, with its own P0-22; `factory_of(p)`
    gives the factory raw number in the manual's resolution (P0-22 = 2)."""
    p022 = values.get("P0-22", 2)
    out = []
    for p in cat.params:
        raw = values.get(p.code)
        if raw is None or p.ro or p.composite or p.g == 0x0D:
            continue
        f = factory_of(p)
        if f is None:
            continue
        f = p.factory_at(f, p022)
        if to_signed(p, raw) != to_signed(p, f):
            out.append((p, raw, f))
    return out


# Settings whose factory value depends on the drive size, so "changed" cannot be told - but they
# belong on a slip whatever they are: the motor nameplate, the carrier and the ramps.
ALWAYS = ("P0-15", "P0-17", "P0-18", "P1-01", "P1-02", "P1-03", "P1-04", "P1-05")


def slip_rows(cat, values: dict, factory_of) -> list[tuple[Param, int, int | None, str]]:
    """What can go on the slip: (param, value, factory or None, kind).

    kind "changed" - differs from factory; "always" - factory depends on the model (see ALWAYS);
    "p022" - the same number as the factory, only P0-22 = 1 moved its decimal point (5.00 Hz now
    reads 50.0 Hz) - nobody set it, so it starts unticked."""
    p022 = values.get("P0-22", 2)
    out = []
    for p in cat.params:
        raw = values.get(p.code)
        if raw is None or p.ro or p.composite or p.g == 0x0D:
            continue
        f0 = factory_of(p)
        if f0 is None:
            if p.code in ALWAYS:
                out.append((p, raw, None, "always"))
            continue
        f = p.factory_at(f0, p022)
        if to_signed(p, raw) == to_signed(p, f):
            continue
        shifted = p022 == 1 and p.follows_p022 and raw == f0
        out.append((p, raw, f, "p022" if shifted else "changed"))
    return out


def value_text(p: Param, raw, dec: int) -> str:
    if raw is None:
        return "—"
    if p.options:
        return str(raw)
    return p.fmt(raw, True, dec)


def describe(p: Param, raw) -> str:
    """Name, and for a choice what the set number means: 'Control mode — V/F control'."""
    opt = p.option_text(raw) if p.options else ""
    return "%s — %s" % (p.name, opt) if opt else p.name


def sheet_rows(rows, values: dict) -> list[tuple[str, str, str, str]]:
    """(parameter, factory, set, description) as printed."""
    p022 = values.get("P0-22", 2)
    out = []
    for row in rows:
        p, raw, f = row[:3]
        dec = p.dec_at(p022)
        out.append((p.code, value_text(p, f, dec), value_text(p, raw, dec), describe(p, raw)))
    return out


def draw_sheet(painter: QPainter, page_w: float, page_h: float, dpmm: float, title: str, sub: str,
               rows: list[tuple[str, str, str, str]], new_page=None) -> int:
    """Draws the slip from the top-left of the page. Returns the number of pages used."""
    def mm(v: float) -> float:
        return v * dpmm

    f_title = QFont("Segoe UI")
    f_title.setPointSizeF(11)
    f_title.setBold(True)
    f_sub = QFont("Segoe UI")
    f_sub.setPointSizeF(7)
    f_head = QFont("Segoe UI")
    f_head.setPointSizeF(7.5)
    f_head.setBold(True)
    f_cell = QFont("Segoe UI")
    f_cell.setPointSizeF(7.5)
    f_code = QFont(f_cell)
    f_code.setBold(True)
    painter.setFont(f_cell)
    fm = QFontMetricsF(f_cell, painter.device())
    row_h = fm.height() * 1.45
    width = min(mm(SHEET_MM), page_w)
    cols = [mm(c) for c in COLS_MM]
    cols.append(width - sum(cols) - 2 * mm(PAD_MM))
    pages = 1

    def header(y: float) -> float:
        painter.setPen(QPen(Qt.black))
        painter.setFont(f_title)
        fmt = QFontMetricsF(f_title, painter.device())
        painter.drawText(QRectF(mm(PAD_MM), y, width / 2, fmt.height()), Qt.AlignLeft | Qt.AlignVCenter, title)
        painter.setFont(f_sub)
        painter.setPen(QPen(Qt.darkGray))
        painter.drawText(QRectF(width / 2, y, width / 2 - mm(PAD_MM), fmt.height()),
                         Qt.AlignRight | Qt.AlignVCenter, sub)
        y += fmt.height() + mm(1.2)
        painter.setFont(f_head)
        painter.setPen(QPen(Qt.black))
        x = mm(PAD_MM)
        for k, name in enumerate((tr("sheet_param"), tr("sheet_factory"), tr("sheet_set"), tr("sheet_desc"))):
            painter.drawText(QRectF(x, y, cols[k] - mm(1), row_h), Qt.AlignLeft | Qt.AlignVCenter, name)
            x += cols[k]
        y += row_h
        painter.setPen(QPen(Qt.black, mm(0.3)))
        painter.drawLine(int(mm(PAD_MM)), int(y), int(width - mm(PAD_MM)), int(y))
        return y + mm(0.6)

    def cut_line(top: float, bottom: float):
        pen = QPen(Qt.gray, mm(0.2), Qt.DashLine)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(QRectF(0, top, width, bottom - top))

    top = 0.0
    y = header(mm(PAD_MM))
    for code, fac, val, desc in rows:
        if y + row_h > page_h - mm(PAD_MM) and new_page is not None:
            cut_line(top, y + mm(PAD_MM))
            new_page()
            pages += 1
            top = 0.0
            y = header(mm(PAD_MM))
        x = mm(PAD_MM)
        cells = (code, fac, val, desc)
        for k, text in enumerate(cells):
            painter.setFont(f_code if k in (0, 2) else f_cell)
            painter.setPen(QPen(Qt.black if k != 1 else Qt.darkGray))
            fmk = QFontMetricsF(painter.font(), painter.device())
            t = fmk.elidedText(text, Qt.ElideRight, cols[k] - mm(1.2))
            painter.drawText(QRectF(x, y, cols[k] - mm(1), row_h), Qt.AlignLeft | Qt.AlignVCenter, t)
            x += cols[k]
        y += row_h
        painter.setPen(QPen(Qt.lightGray, mm(0.15)))
        painter.drawLine(int(mm(PAD_MM)), int(y), int(width - mm(PAD_MM)), int(y))
    if not rows:
        painter.setFont(f_cell)
        painter.setPen(QPen(Qt.black))
        painter.drawText(QRectF(mm(PAD_MM), y, width - 2 * mm(PAD_MM), row_h), Qt.AlignLeft | Qt.AlignVCenter,
                         tr("print_none"))
        y += row_h
    cut_line(top, y + mm(PAD_MM))
    return pages


def print_sheet(printer, title: str, sub: str, rows) -> int:
    from PySide6.QtPrintSupport import QPrinter
    painter = QPainter(printer)
    try:
        r = printer.pageRect(QPrinter.DevicePixel)
        dpmm = printer.resolution() / 25.4
        return draw_sheet(painter, r.width(), r.height(), dpmm, title, sub, rows, new_page=printer.newPage)
    finally:
        painter.end()


class PickDialog:
    """Which of the changed parameters go on the slip (all ticked)."""

    def __init__(self, parent, rows, values):
        from .dialogs import Dialog, style_table
        self.rows = rows
        self.values = values
        d = Dialog(parent, tr("print_pick_title"), 760, 620)
        self.d = d
        d.lay.addWidget(label(tr("print_pick_info"), "Muted", wrap=True))
        t = QTableWidget(len(rows), 4)
        style_table(t)
        t.verticalHeader().setVisible(False)
        t.verticalHeader().setDefaultSectionSize(28)
        t.setHorizontalHeaderLabels([tr("sheet_param"), tr("sheet_factory"), tr("sheet_set"), tr("sheet_desc")])
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        for n, (code, fac, val, desc) in enumerate(sheet_rows(rows, values)):
            kind = rows[n][3] if len(rows[n]) > 3 else "changed"
            a = QTableWidgetItem(code)
            a.setFlags(a.flags() | Qt.ItemIsUserCheckable)
            a.setCheckState(Qt.Unchecked if kind == "p022" else Qt.Checked)
            a.setFont(th.font(9, 700, tabular=True))
            t.setItem(n, 0, a)
            note = {"p022": tr("pick_p022"), "always": tr("pick_always")}.get(kind, "")
            for k, txt in enumerate((fac, val, desc + (("   · " + note) if note else "")), start=1):
                it = QTableWidgetItem(txt)
                if k == 2:
                    it.setForeground(th.qc(th.AMBER if kind != "p022" else th.FAINT))
                    it.setFont(th.font(9, 700, tabular=True))
                elif k == 3 and note:
                    it.setToolTip(note)
                t.setItem(n, k, it)
        h = t.horizontalHeader()
        for k in range(3):
            h.setSectionResizeMode(k, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(3, QHeaderView.Stretch)
        d.lay.addWidget(t, 1)
        self.table = t
        b_all = btn(tr("pick_all"), "small")
        b_none = btn(tr("pick_none"), "small")
        b_all.clicked.connect(lambda: self.tick(True))
        b_none.clicked.connect(lambda: self.tick(False))
        cancel = btn(tr("cancel"))
        cancel.clicked.connect(d.reject)
        go = btn("⎙  " + tr("print_go"), "primary")
        go.clicked.connect(d.accept)
        row = QHBoxLayout()
        row.addWidget(b_all)
        row.addWidget(b_none)
        row.addStretch(1)
        row.addWidget(cancel)
        row.addWidget(go)
        d.lay.addLayout(row)

    def tick(self, on: bool):
        for n in range(self.table.rowCount()):
            self.table.item(n, 0).setCheckState(Qt.Checked if on else Qt.Unchecked)

    def chosen(self):
        return [r for n, r in enumerate(self.rows) if self.table.item(n, 0).checkState() == Qt.Checked]

    def exec(self) -> bool:
        return bool(self.d.exec())


def preview(parent, title: str, meta: list[str], rows, values: dict):
    """Pick the rows, then the print preview of the slip; its printer button prints (or makes a PDF)."""
    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QPageLayout, QPageSize
    from PySide6.QtPrintSupport import QPrinter, QPrintPreviewDialog
    pick = PickDialog(parent, rows, values)
    if not pick.exec():
        return
    lines = sheet_rows(pick.chosen(), values)
    sub = "  ·  ".join([m for m in meta if m][:1] + [datetime.now().strftime("%d.%m.%Y")])
    printer = QPrinter(QPrinter.HighResolution)
    printer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(10, 10, 10, 10),
                                      QPageLayout.Millimeter))
    dlg = QPrintPreviewDialog(printer, parent)
    dlg.setWindowTitle(title)
    dlg.resize(1000, 800)
    dlg.paintRequested.connect(lambda pr: print_sheet(pr, tr("sheet_title"), sub, lines))
    dlg.exec()
