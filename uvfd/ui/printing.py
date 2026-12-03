# -*- coding: utf-8 -*-
"""
Printing the parameters that differ from factory: code, name, the value set,
the factory value beside it, and what it means (option text + the manual's
description). Print preview first, then any printer - "Microsoft Print to
PDF" gives a PDF.
"""

from __future__ import annotations

import html
import re
from datetime import datetime

from ..catalog import Param
from ..i18n import tr
from ..version import VERSION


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


def value_text(p: Param, raw, dec: int) -> str:
    if p.options:
        t = p.option_text(raw)
        return "%d · %s" % (raw, t) if t else str(raw)
    return p.fmt(raw, True, dec)


def short_help(p: Param, limit: int = 260) -> str:
    """The first sentences of the manual's text, without the option table repeated."""
    t = re.sub(r"\s+", " ", p.help or "").strip()
    if not t:
        return ""
    if len(t) > limit:
        cut = t[:limit]
        stop = max(cut.rfind(". "), cut.rfind("; "))
        t = (cut[:stop + 1] if stop > limit * 0.5 else cut.rstrip() + "…")
    return t


def build_html(title: str, meta: list[str], rows, values: dict) -> str:
    p022 = values.get("P0-22", 2)
    e = html.escape
    out = ["""<html><head><style>
      body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 8.5pt; color: #111; }
      h1 { font-size: 14pt; margin: 0 0 2px 0; }
      .meta { color: #444; font-size: 8.5pt; margin-bottom: 8px; }
      table { border-collapse: collapse; width: 100%; }
      th { text-align: left; font-size: 8pt; color: #333; border-bottom: 1.2px solid #333; padding: 4px 5px; }
      td { vertical-align: top; padding: 4px 5px; border-bottom: 0.6px solid #bbb; }
      .code { font-weight: bold; white-space: nowrap; }
      .val { font-weight: bold; white-space: nowrap; }
      .fac { color: #555; white-space: nowrap; }
      .desc { color: #333; font-size: 7.5pt; }
      .opt { font-weight: bold; color: #111; }
      .foot { color: #666; font-size: 7.5pt; margin-top: 8px; }
    </style></head><body>"""]
    out.append("<h1>%s</h1>" % e(title))
    out.append("<div class='meta'>%s</div>" % "<br>".join(e(m) for m in meta if m))
    if not rows:
        out.append("<p>%s</p>" % e(tr("print_none")))
    else:
        out.append("<table><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % tuple(
            e(tr(k)) for k in ("col_code", "col_name", "print_value", "col_factory", "print_desc")))
        for p, raw, f in rows:
            dec = p.dec_at(p022)
            desc = []
            if p.options:
                opt = p.option_text(raw)
                if opt:
                    desc.append("<span class='opt'>%d = %s</span>" % (raw, e(opt)))
            h = short_help(p)
            if h:
                desc.append(e(h))
            out.append("<tr><td class='code'>%s</td><td>%s</td><td class='val'>%s</td><td class='fac'>%s</td>"
                       "<td class='desc'>%s</td></tr>" % (
                           e(p.code), e(p.name), e(value_text(p, raw, dec)), e(value_text(p, f, dec)),
                           "<br>".join(desc)))
        out.append("</table>")
    out.append("<div class='foot'>%s</div>" % e(tr("print_foot", len(rows), VERSION,
                                                   datetime.now().strftime("%Y-%m-%d %H:%M"))))
    out.append("</body></html>")
    return "".join(out)


def preview(parent, title: str, meta: list[str], rows, values: dict):
    """Print preview window; its printer button prints (or makes a PDF)."""
    from PySide6.QtGui import QPageLayout, QPageSize, QTextDocument
    from PySide6.QtCore import QMarginsF
    from PySide6.QtPrintSupport import QPrinter, QPrintPreviewDialog
    doc = QTextDocument()
    doc.setHtml(build_html(title, meta, rows, values))
    printer = QPrinter(QPrinter.HighResolution)
    printer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(10, 10, 10, 10),
                                      QPageLayout.Millimeter))
    dlg = QPrintPreviewDialog(printer, parent)
    dlg.setWindowTitle(title)
    dlg.resize(1100, 820)
    dlg.paintRequested.connect(lambda pr: doc.print_(pr))
    dlg.exec()
    return doc
