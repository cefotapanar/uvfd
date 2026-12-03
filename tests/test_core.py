# -*- coding: utf-8 -*-
"""
Core self-test - no drive, no window. Runs with pytest or on its own:

    python -m pytest tests -q
    python tests/test_core.py
"""

from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from uvfd import drive as D                               # noqa: E402
from uvfd import paths, store                             # noqa: E402
from uvfd.catalog import Catalog, parse_code              # noqa: E402
from uvfd.modbus import Link, MbBlocked, MbError, crc16   # noqa: E402
from uvfd.sim import SimDrive, SimSerial                  # noqa: E402

CAT = Catalog.load()


def sim_link(variant="21"):
    sim = SimDrive(CAT, variant)
    link = Link()
    link.open("DEMO", 9600, "N", 2, 1, serial_obj=SimSerial(sim, latency=0))
    return sim, link


# ---------------------------------------------------------------- protocol
def test_crc_known_vector():
    # 01 03 00 00 00 01 -> CRC 84 0A (Modbus reference frame)
    assert crc16(bytes([1, 3, 0, 0, 0, 1])) == (0x84, 0x0A)


def test_catalog_integrity():
    codes = [p.code for p in CAT.params]
    assert len(codes) == len(set(codes)) > 300
    for p in CAT.params:
        nums = [o[0] for o in p.options]
        assert nums == sorted(nums), p.code
        if p.ro:
            assert p.default is None, p.code
    assert [o[0] for o in CAT.get("P0-02").options] == [0, 1, 2]
    assert CAT.get("P7-11").ro and CAT.get("P0-10").dec == 2


def test_parse_code():
    assert parse_code("P0-10") == (0, 10)
    assert parse_code("pd04") == (13, 4)
    assert parse_code("PA.29") == (10, 29)
    assert parse_code("X0-10") is None


def test_signed_format_roundtrip():
    p = CAT.get("P4-23")
    assert p.signed
    assert p.fmt(64536) == "-10.00"
    assert p.parse("-10.00") == 64536
    assert CAT.get("P0-10").parse("50") == 5000


def test_read_write_through_sim():
    sim, link = sim_link()
    assert link.read_regs(0xF00A, 1) == [5000]                  # P0-10
    assert len(link.read_regs(0xF000, 12)) == 12
    try:
        link.read_regs(0xF428, 1)                               # P4-40 absent? (exists in 21)
    except MbError:
        pass
    try:
        link.read_regs(0xF0FF, 1)
        raise AssertionError("expected exception 2")
    except MbError as e:
        assert e.code == 2
    link.write_reg(0xF011, 123)                                 # P0-17
    assert link.read_strict(0xF011) == 123
    try:
        link.write_reg(0x2000, 1)
        raise AssertionError("control register must be blocked")
    except MbBlocked:
        pass


def test_run_needs_comm_command_source():
    sim, link = sim_link()
    try:
        link.write_control(D.REG_CMD, D.CMD_FWD)
        raise AssertionError("must refuse while P0-02 is not 2")
    except MbError as e:
        assert e.code == 4


def test_run_ramp_and_stop():
    sim, link = sim_link()
    link.write_reg(CAT.get("P0-02").address, 2)
    link.write_reg(CAT.get("P0-03").address, 9)
    link.write_reg(CAT.get("P0-17").address, 10)                # 1.0 s
    link.write_reg(CAT.get("P0-18").address, 10)
    link.write_control(D.REG_SETPOINT, 5000)                    # 50 % of P0-10 = 25 Hz
    link.write_control(D.REG_CMD, D.CMD_FWD)
    time.sleep(0.4)
    link.read_regs(D.REG_STATUS, 1)
    time.sleep(0.4)
    hz = link.read_regs(D.REG_U0, 1)[0] / 100
    assert 5 < hz <= 25.01, hz
    assert link.read_regs(D.REG_STATUS, 1)[0] == D.ST_FWD
    link.write_control(D.REG_CMD, D.CMD_STOP)
    for _ in range(40):
        time.sleep(0.05)
        if link.read_regs(D.REG_STATUS, 1)[0] == D.ST_STOP:
            break
    assert link.read_regs(D.REG_STATUS, 1)[0] == D.ST_STOP


def test_comm_timeout_stops_drive():
    sim, link = sim_link()
    link.write_reg(CAT.get("PD-04").ram_address, 2)             # 0.2 s, RAM only
    time.sleep(0.35)
    assert link.read_regs(D.REG_FAULT, 1)[0] == 16
    sim.power_cycle()
    assert link.read_regs(0xFD04, 1)[0] == 0                    # RAM write did not persist


def test_stop_only_param_refused_while_running():
    sim, link = sim_link()
    link.write_reg(CAT.get("P0-02").address, 2)
    link.write_control(D.REG_SETPOINT, 3000)
    link.write_control(D.REG_CMD, D.CMD_FWD)
    time.sleep(0.1)
    link.read_regs(D.REG_STATUS, 1)
    try:
        link.write_reg(CAT.get("P0-10").address, 6000)          # stop-only
        raise AssertionError("expected exception 5")
    except MbError as e:
        assert e.code == 5


# ---------------------------------------------------------------- bus jobs
def _bus_with(variant):
    from uvfd.bus import Bus
    bus = Bus(CAT)
    bus.shutdown()                                              # drive the generators by hand
    bus.link.abort.clear()
    bus.sim = SimDrive(CAT, variant)
    bus.link.open("DEMO", 9600, "N", 2, 1, serial_obj=SimSerial(bus.sim, latency=0))
    return bus


def _run(gen):
    try:
        while True:
            next(gen)
    except StopIteration as e:
        return e.value


def test_job_read_all_and_write():
    from uvfd.bus import WriteItem, job_read, job_write
    bus = _bus_with("21")
    vals = _run(job_read(bus, [p.code for p in CAT.params]))
    assert vals["P7-11"] == 21 and vals["P1-01"] == 22
    assert vals.get("PA-29") is None                            # absent in BIOS 21
    items = [WriteItem(CAT.get("P0-17"), 150), WriteItem(CAT.get("P0-10"), 6000),
             WriteItem(CAT.get("P0-12"), 6000), WriteItem(CAT.get("P7-11"), 1)]
    res = {r.code: r.status for r in _run(job_write(bus, items))}
    assert res == {"P0-10": "ok", "P0-12": "ok", "P0-17": "ok", "P7-11": "blocked"}
    res2 = {r.code: r.status for r in _run(job_write(bus, items[:1]))}
    assert res2 == {"P0-17": "same"}


def test_bios_scan_and_diff():
    from uvfd.bus import job_scan
    tmp = Path(tempfile.mkdtemp())
    reg = store.FirmwareRegistry(tmp / "fw.json")
    codes = {p.code for p in CAT.params}
    ranges = [(g.g, g.max_index + 4) for g in CAT.groups]
    for variant in ("21", "502"):
        bus = _bus_with(variant)
        found = _run(job_scan(bus, ranges))
        assert reg.seen(variant, "x") is True
        reg.record_scan(variant, found, dict(ranges))
    assert reg.base == "21"
    d = reg.diff("502", codes)
    assert d["P7-15"][0] == "added" and d["PA-29"][0] == "added"
    assert d["P4-40"][0] == "missing"
    assert reg.diff("21", codes) == {}
    assert list(reg.all_diffs(codes)) == ["502"]
    reg2 = store.FirmwareRegistry(tmp / "fw.json")              # survives a reload
    assert reg2.base == "21" and reg2.scanned("502")


def test_snapshot_roundtrip_and_vfdtool_import():
    tmp = Path(tempfile.mkdtemp())
    old = paths.SNAPSHOTS
    store.paths.SNAPSHOTS = tmp
    try:
        s = store.SnapshotFile(name="Пумпа 3 / тест", values={"P0-10": 5000, "P0-17": 100},
                               drive={"sw": 21})
        p = store.save_snapshot(s)
        assert p.exists()
        lst = store.list_snapshots()
        assert lst[0].name == "Пумпа 3 / тест" and lst[0].values["P0-17"] == 100
        store.save_snapshot(store.SnapshotFile(name="Пумпа 3 / тест"))
        assert len(store.list_snapshots()) == 2                 # no silent overwrite
        store.delete_snapshot(lst[0])
        assert len(store.list_snapshots()) == 1
    finally:
        store.paths.SNAPSHOTS = old
    old_profiles = Path(r"C:\Users\cefot\Desktop\Stvari\AI\VFDTool\vfdtool_profiles.txt")
    if old_profiles.exists():
        profs = store.import_vfdtool(old_profiles)
        assert profs and all(len(p.values) > 100 for p in profs)


def test_find_drive_on_other_address():
    from uvfd.bus import ConnectSpec
    bus = _bus_with("21")
    bus.link.close()
    bus.sim = SimDrive(CAT, "21", slave=3)                     # drive at address 3, we start at 1
    got = []
    bus.connected.connect(lambda info: got.append(info))
    bus._do_connect(ConnectSpec(port="DEMO", baud=9600, fmt=0, slave=1, demo="21", scan=True,
                                comm_timeout=0))
    assert got and got[0]["slave"] == 3 and got[0]["identity"].sw == 21


def test_connect_diagnosis():
    from uvfd.bus import ConnectSpec
    bus = _bus_with("21")
    bus.link.close()
    bus.sim = SimDrive(CAT, "21", slave=5)                     # wrong address -> nothing comes back
    fails = []
    bus.connect_failed.connect(fails.append)
    bus._do_connect(ConnectSpec(port="DEMO", baud=9600, fmt=0, slave=1, demo="21", comm_timeout=0))
    assert fails and "НИКАКОВ" in fails[0] and "#1" in fails[0]
    spec = ConnectSpec(port="COM9", baud=9600, fmt=0, slave=1)
    bus.link.stats.update(rx=48, echo=48)                      # only our own frames came back
    assert "ехо" in bus._diagnosis(spec)
    bus.link.stats.update(rx=50, echo=0)                       # bytes, but unreadable
    assert "брзината (PD-00)" in bus._diagnosis(spec)


def test_settings_move_to_factory_link_once():
    import json
    tmp = Path(tempfile.mkdtemp())
    old = paths.DATA
    store.paths.DATA = tmp
    try:
        (tmp / "settings.json").write_text(json.dumps({"lang": "en", "baud": None, "fmt": 3, "slave": 7}),
                                           encoding="utf-8")
        st = store.Settings()
        assert (st["baud"], st["fmt"], st["slave"], st["lang"]) == (9600, 0, 1, "en")
        st["slave"] = 4
        st.save()
        assert store.Settings()["slave"] == 4                    # only once - a later choice stays
    finally:
        store.paths.DATA = old


def test_progress_dialog_closes():
    """1.1.0: the progress window stuck at 100% and ignored X - it must close on all three paths."""
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from uvfd.ui.dialogs import ProgressDialog

    class FakeBus:
        cancelled = 0

        def cancel_job(self):
            FakeBus.cancelled += 1

    for how in ("finish", "x", "cancel_button"):
        d = ProgressDialog(None, "t", FakeBus())
        d.show()
        app.processEvents()
        d.set_progress(10, 10, "P9")
        if how == "finish":
            d.finish()
        elif how == "x":
            d.close()                                   # the window's X goes through close()
        else:
            d.reject()
        app.processEvents()
        assert not d.isVisible(), how
    assert FakeBus.cancelled == 2                       # finish() does not cancel a finished job


def _main_window(tmp):
    """A real MainWindow (offscreen) on a temp data folder, with its own bus."""
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    store.paths.DATA = tmp
    store.paths.SNAPSHOTS = tmp / "snapshots"
    from uvfd.bus import Bus
    from uvfd.ui import theme as th
    from uvfd.ui.common import Ctx
    from uvfd.ui.main_window import MainWindow
    th.init_fonts()
    bus = Bus(CAT)
    ctx = Ctx(cat=CAT, bus=bus, settings=store.Settings(), fw=store.FirmwareRegistry(tmp / "fw.json"))
    ctx.settings["check_updates"] = False
    win = MainWindow(ctx)
    return app, win, bus


def _wait(app, cond, seconds):
    t0 = time.monotonic()
    while time.monotonic() - t0 < seconds:
        app.processEvents()
        if cond():
            return True
        time.sleep(0.01)
    return cond()


def test_search_cancel_closes_and_frees_the_app():
    """The user hit this twice: Cancel / X during "Find drive" left a window nothing could close."""
    old_data, old_snaps = paths.DATA, paths.SNAPSHOTS
    try:
        for how in ("cancel_button", "x"):
            app, win, bus = _main_window(Path(tempfile.mkdtemp()))
            bus.sim = SimDrive(CAT, "21", slave=200)              # never found at 1..10
            win.cb_port.addItem("DEMO 21", "DEMO:21")
            win.cb_port.setCurrentIndex(win.cb_port.count() - 1)
            win.search_drive()
            dlg = win.scan_dlg
            assert _wait(app, lambda: dlg.bar.value() > 3, 10), "search did not start"
            if how == "x":
                dlg.close()
            else:
                dlg.reject()
            assert _wait(app, lambda: not dlg.isVisible(), 3), how + ": window still open"
            assert _wait(app, lambda: win.bt_connect.isEnabled(), 5), how + ": app stuck in connecting"
            assert not bus.is_connected
            assert win.banner.kind == "", "a cancel is not an error"
            win.bus.shutdown()
            win.deleteLater()
            app.processEvents()
    finally:
        store.paths.DATA, store.paths.SNAPSHOTS = old_data, old_snaps


def _pc_scenario(prepare_sim, script):
    """Connect the demo drive in a real MainWindow with scripted answers to the questions."""
    import uvfd.ui.main_window as mw
    old = (mw.ask, mw.choose, paths.DATA, paths.SNAPSHOTS)
    asked = []
    mw.ask = lambda *a, **k: True
    mw.choose = lambda parent, title, text, options, default=0: (asked.append(text), script(text))[1]
    try:
        app, win, bus = _main_window(Path(tempfile.mkdtemp()))
        bus.sim = SimDrive(CAT, "21")
        sim = bus.sim
        sim.ram[(0, 18)] = sim.eeprom[(0, 18)] = 10              # 1.0 s deceleration
        prepare_sim(sim)
        win.connect_now(demo_variant="21")
        assert _wait(app, lambda: win.ctx.connected, 10), "no connection"
        return app, win, bus, sim, asked
    finally:
        mw.ask, mw.choose = old[0], old[1]
        mw._old = old


def _pc_done():
    import uvfd.ui.main_window as mw
    store.paths.DATA, store.paths.SNAPSHOTS = mw._old[2], mw._old[3]


def test_disconnect_restores_mode_uvfd_set():
    import uvfd.ui.main_window as mw
    app, win, bus, sim, asked = _pc_scenario(lambda sim: None, lambda text: 0)
    try:
        assert (sim.ram[(0, 2)], sim.ram[(0, 3)]) == (0, 4)       # BIOS 21 demo: keypad + potentiometer
        mw.ask, mw.choose = (lambda *a, **k: True), (lambda p, t, text, o, d=0: (asked.append(text), 0)[1])
        win.on_pc_toggle(True)
        assert _wait(app, lambda: sim.ram[(0, 2)] == 2 and win.pc_active(), 5)
        assert win.pc_ours()
        win.sp_hz.setValue(20)
        win.do_run(D.CMD_FWD)
        assert _wait(app, lambda: win.ctx.running, 5)
        win.disconnect_now()                                      # restore -> stops the motor first
        assert _wait(app, lambda: not bus.is_connected, 15), "did not disconnect"
        assert len(asked) == 1 and "P0-02" in asked[0]
        assert (sim.ram[(0, 2)], sim.ram[(0, 3)]) == (0, 4), "old mode not restored"
        assert sim.ram[(13, 4)] == 0                              # PD-04 back
        assert win.ctx.settings.get("pc_restore") == {}
        bus.shutdown()
    finally:
        _pc_done()


def test_disconnect_does_not_ask_when_pc_was_already_on():
    def already_pc(sim):
        for k, v in (((0, 2), 2), ((0, 3), 9)):
            sim.ram[k] = sim.eeprom[k] = v

    def must_not_ask(text):
        raise AssertionError("asked although UVFD did not turn PC control on: " + text)
    app, win, bus, sim, asked = _pc_scenario(already_pc, must_not_ask)
    try:
        import uvfd.ui.main_window as mw
        mw.choose = lambda *a, **k: must_not_ask(a[2])
        assert win.pc_active() and not win.pc_ours()
        win.disconnect_now()
        assert _wait(app, lambda: not bus.is_connected, 5)
        assert sim.ram[(0, 2)] == 2                               # left exactly as it was
        bus.shutdown()
    finally:
        _pc_done()


def test_close_can_keep_pc_mode():
    app, win, bus, sim, asked = _pc_scenario(lambda sim: None, lambda text: 1)
    try:
        import uvfd.ui.main_window as mw
        mw.ask, mw.choose = (lambda *a, **k: True), (lambda p, t, text, o, d=0: (asked.append(text), 1)[1])
        win.on_pc_toggle(True)
        assert _wait(app, lambda: sim.ram[(0, 2)] == 2 and win.pc_active(), 5)
        win.close()                                               # "Disconnect, keep PC"
        assert _wait(app, lambda: not bus.is_connected, 5)
        assert len(asked) == 1 and sim.ram[(0, 2)] == 2 and sim.ram[(13, 4)] == 0
    finally:
        _pc_done()


def test_factory_reset_through_1f01():
    from uvfd.bus import JobError, job_factory
    bus = _bus_with("21")
    sim = bus.sim
    sim.ram[(0, 12)] = sim.eeprom[(0, 12)] = 4000             # P0-12 changed (factory 5000)
    sim.ram[(0, 2)] = sim.eeprom[(0, 2)] = 2                  # PC control on
    sim.ram[(9, 14)] = sim.eeprom[(9, 14)] = 11
    try:
        bus.link.write_reg(0x1F01, 1)
        raise AssertionError("0x1F01 must be unreachable through write_reg")
    except MbBlocked:
        pass
    assert _run(job_factory(bus, 1, settle=0)) == 1
    assert (sim.ram[(0, 12)], sim.ram[(0, 2)]) == (5000, 0)
    assert sim.ram[(1, 1)] == 22                              # mode 1 keeps the motor data
    assert sim.ram[(9, 14)] == 11                             # ... and the fault history
    _run(job_factory(bus, 2, settle=0))
    assert sim.ram[(9, 14)] == 0                              # mode 2 = clear fault records


def test_factory_reset_refused_running_and_locked():
    from uvfd.bus import JobError, job_factory
    bus = _bus_with("21")
    sim = bus.sim
    sim.password = 1234
    try:
        _run(job_factory(bus, 1, settle=0))
        raise AssertionError("locked drive must refuse")
    except JobError as e:
        assert "PP-00" in str(e)
    assert _run(job_factory(bus, 1, password=1234, settle=0)) == 1
    bus.link.write_reg(CAT.get("P0-02").address, 2)
    bus.link.write_control(D.REG_CMD, D.CMD_FWD)
    time.sleep(0.05)
    bus.link.read_regs(D.REG_STATUS, 1)
    try:
        _run(job_factory(bus, 1, password=1234, settle=0))
        raise AssertionError("must refuse while running")
    except JobError as e:
        assert "запри" in str(e)


def test_models_table_and_learned_labels():
    import json
    m = json.loads((ROOT / "uvfd/resources/models.json").read_text(encoding="utf-8"))["models"]
    by = {x["model"]: x for x in m}
    assert len(m) == 77 and by["G600-4T45G"]["kw"] == 45 and by["G600-4T45G"]["out_a"] == 90
    assert by["G600-6T30G"]["kw"] == 30                       # the manual's typo (37) corrected by name
    reg = store.FirmwareRegistry(Path(tempfile.mkdtemp()) / "fw.json")
    reg.set_model_label(101, {"model": "G600-4T45G", "kw": 45})
    again = store.FirmwareRegistry(reg.path)
    assert again.model_label(101)["model"] == "G600-4T45G" and again.model_label(209) is None


def test_factory_button_end_to_end():
    import uvfd.ui.drive_panel as dp

    class FakeDialog:
        def __init__(self, parent, ctx):
            self.choice = (D.INIT_FACTORY, True, None)        # mode 1, keep a copy, no password

        def exec(self):
            return 1
    real = dp.FactoryResetDialog
    dp.FactoryResetDialog = FakeDialog

    def prepare(sim):
        sim.ram[(0, 12)] = sim.eeprom[(0, 12)] = 4000
    app, win, bus, sim, asked = _pc_scenario(prepare, lambda text: 0)
    try:
        win.ctx.settings["pc_restore"] = {"P0-02": 0, "P0-03": 4}
        win.open_factory_reset()
        assert _wait(app, lambda: sim.ram[(0, 12)] == 5000, 15), "drive not reset"
        assert _wait(app, lambda: win.ctx.connected and win.ctx.values.get("P0-12") == 5000, 15), \
            "did not reconnect after the reset"
        snaps = store.list_snapshots()
        assert snaps and snaps[0].values.get("P0-12") == 4000, "no copy saved before the reset"
        assert win.ctx.settings.get("pc_restore") == {}
        assert win.drive_panel.vals["model_no"].text() == "209"
        bus.shutdown()
    finally:
        dp.FactoryResetDialog = real
        _pc_done()


def test_spec_packs_every_resource():
    """1.3.0 shipped without models.json - the spec listed resources one by one."""
    import fnmatch
    import re
    spec = (ROOT / "UVFD.spec").read_text(encoding="utf-8")
    patterns = re.findall(r'\("uvfd/resources/([^"]+)", "uvfd/resources"\)', spec)
    for f in (ROOT / "uvfd" / "resources").iterdir():
        if f.is_file():
            assert any(fnmatch.fnmatch(f.name, pat) for pat in patterns), f.name + " is not packed into the exe"


def _seed():
    import json
    return json.loads((ROOT / "uvfd/resources/firmware_seed.json").read_text(encoding="utf-8"))


def test_shipped_bios_are_known_and_demo_502_goes():
    """The user's install: a DEMO '502' became the base; the real 18/712/21/20000 ship with UVFD."""
    import json
    tmp = Path(tempfile.mkdtemp()) / "fw.json"
    tmp.write_text(json.dumps({"schema": "uvfd-firmware/1", "base": "502", "versions": {
        "502": {"sw": "502", "models": ["1.01"], "seen": 1, "scan": None, "factory": {}}}}), encoding="utf-8")
    reg = store.FirmwareRegistry(tmp)
    assert reg.drop_demo_artifacts() == ["502"] and reg.base == ""
    added = reg.merge_seed(_seed())
    assert set(added) >= {"18", "21", "712", "20000"} and reg.base == "18"
    assert not reg.is_new("21")
    assert reg.seen("21", "209") is False                      # known - not "new"
    assert reg.seen("4242", "7") is True                       # a really new one still is
    codes = {p.code for p in CAT.params}
    assert "P6-24" in reg.diff("21", codes)                    # 21 = 18 + P6-24, from the real scans
    reg2 = store.FirmwareRegistry(tmp)
    assert reg2.base == "18" and "502" not in reg2.versions


def test_seed_keeps_the_users_scanned_base():
    import json
    tmp = Path(tempfile.mkdtemp()) / "fw.json"
    tmp.write_text(json.dumps({"base": "21", "versions": {"21": {"sw": "21", "models": ["209"], "seen": 3,
                                                                  "scan": {"date": "", "present": ["P0-00"],
                                                                           "ranges": {}, "values": {}}}}}),
                   encoding="utf-8")
    reg = store.FirmwareRegistry(tmp)
    reg.versions["21"]["seen"] = 1                             # met once here - would be "new"
    reg.merge_seed(_seed())
    assert reg.base == "21" and reg.versions["21"]["scan"]["present"] == ["P0-00"]   # nothing overwritten
    assert not reg.is_new("21")                                # but it ships with UVFD -> known


def test_harvest_reads_only_and_strips_settings():
    import json
    import shutil
    sys.path.insert(0, str(ROOT / "tools"))
    from harvest_bios import harvest
    tmp = Path(tempfile.mkdtemp())
    src = tmp / "installed.json"
    src.write_text(json.dumps({"base": "502", "versions": {
        "502": {"sw": "502", "models": ["101"], "seen": 1, "scan": None},
        "77": {"sw": "77", "models": ["5.55"], "seen": 2, "note": "Клиент X",
               "scan": {"date": "d", "present": ["P0-00", "P1-01", "PE-99"], "ranges": {"0": 5},
                        "values": {"P0-00": 1, "P1-01": 300, "PE-99": 7}}}},
        "models": {"555": {"model": "G600-4T45G", "kw": 45, "note": "кај клиент X"}}}), encoding="utf-8")
    before = src.read_bytes()
    seed = tmp / "seed.json"
    shutil.copy(ROOT / "uvfd/resources/firmware_seed.json", seed)
    r = harvest([src], seed)
    assert src.read_bytes() == before                          # the installation is never changed
    assert "77" in r["added"] and "502" not in r["added"]      # DEMO identity is not a drive
    s = json.loads(seed.read_text(encoding="utf-8"))
    v = s["versions"]["77"]
    assert v["models"] == ["555"] and v["note"] == ""
    assert v["scan"]["values"] == {"PE-99": 7}                 # no ordinary settings in a public repo
    assert "note" not in s["models"]["555"]
    assert harvest([src], seed)["changed"] is False            # second run: nothing new


def test_demo_connection_is_not_recorded():
    old = (paths.DATA, paths.SNAPSHOTS)
    try:
        app, win, bus = _main_window(Path(tempfile.mkdtemp()))
        win.connect_now(demo_variant="502")
        assert _wait(app, lambda: win.ctx.connected, 10)
        assert win.ctx.fw.versions == {} and win.ctx.fw.base == ""
        bus.shutdown()
    finally:
        store.paths.DATA, store.paths.SNAPSHOTS = old


def _read_rec(path):
    import csv
    lines = [ln for ln in Path(path).read_text(encoding="utf-8").splitlines() if not ln.startswith("#")]
    rows = list(csv.reader(lines))
    return rows[0], rows[1:]


def test_recorder_pause_resume_one_file():
    """REC / pause / REC again = one session, pauses marked; nothing recorded while paused."""
    from uvfd.recorder import SessionRecorder
    r = SessionRecorder(CAT, {"app": "x", "link": "COM5 9600 8N2 #1", "drive": "model 209 · BIOS 21"}, t0=1000.0)

    def snap(t, hz, fault=0, status=D.ST_FWD):
        return D.Snapshot(t=t, ok=True, status=status, fault=fault,
                          u0={0: hz, 1: 5000, 2: 5400, 3: 380, 4: 1234, 6: 65036, 7: 5, 11: 41})

    r.values({"P0-17": 100, "PD-06": 0, "P0-03": 9}, "connect")
    r.sample(snap(1000.5, 1000))                       # not recording yet
    r.slow({12: 7, 34: 55})
    assert r.lines == [] and not r.has_data and not r.unsaved
    r.start(t=1001.0)
    r.sample(snap(1000.99, 2400))                      # polled just before REC, handled after: not kept
    r.sample(snap(1001.25, 2500))
    r.sample(snap(1001.5, 2600, fault=4))              # fault appears -> event, then the row
    r.stop(t=1002.0)
    r.sample(snap(1003.0, 9999))                       # paused: ignored
    r.values({"P0-17": 120}, "basics")                 # changed while paused
    r.start(t=1010.0)
    r.sample(snap(1010.25, 3000))
    r.values({"P9-06": 160}, "write")
    assert r.parts == 2 and r.n_samples == 3 and r.unsaved
    assert abs(r.recorded_seconds(now=1011.0) - 2.0) < 1e-6
    out = Path(tempfile.mkdtemp()) / "rec.csv"
    r.write(out)
    assert not r.unsaved and r.saved_path == out
    head = [ln for ln in out.read_text(encoding="utf-8").splitlines() if ln.startswith("#")]
    assert any("model 209" in ln for ln in head) and any("U0-04 Output current [A]" in ln for ln in head)
    cols, rows = _read_rec(out)
    assert cols[:5] == ["t_s", "time", "event", "status", "fault"] and "pid_fb" in cols
    ev = [x[2] for x in rows if x[2]]
    assert ev[0] == "REC START (part 1)"
    assert any(e.startswith("PARAM P0-03=9 (") for e in ev)            # option text with the value
    assert any(e.startswith("PARAM P0-17=10.0 s") for e in ev)
    assert any(e.startswith("FAULT E-04") for e in ev)
    assert ev.count("REC STOP") == 1 and "REC START (part 2)" in ev
    assert any(e.startswith("PARAM P0-17=12.0 s") for e in ev)         # change made during the pause
    assert any(e.startswith("WRITE P9-06=160") for e in ev)
    assert sum(1 for e in ev if e.startswith("PARAM P0-03")) == 1      # not repeated at part 2
    data = [x for x in rows if not x[2]]
    assert len(data) == 3 and "99.99" not in [x[cols.index("run_hz")] for x in data]
    first = dict(zip(cols, data[0]))
    assert first["t_s"] == "1.250" and first["run_hz"] == "25.00" and first["status"] == "FWD"
    assert first["out_a"] == "12.34" and first["torque"] == "-50.0" and first["count"] == "7"
    assert first["motor_temp"] == "55"                                 # slow value carried forward
    t_part2 = float(data[2][0])
    assert t_part2 - float(data[1][0]) > 8                             # the pause shows in t_s
    r.sample(snap(1010.5, 3100))
    assert r.unsaved                                                   # new samples after a save


def test_rec_button_session_end_to_end():
    """REC in the window: pause and continue in one recording, Save as, disconnect throws it away."""
    import PySide6.QtWidgets as qw
    import uvfd.ui.main_window as mw
    old = (paths.DATA, paths.SNAPSHOTS, qw.QFileDialog.getSaveFileName, mw.choose)
    tmp = Path(tempfile.mkdtemp())
    asked = []
    try:
        app, win, bus = _main_window(tmp)
        assert not win.bt_rec.isEnabled()                              # nothing to record offline
        win.connect_now(demo_variant="21")
        assert _wait(app, lambda: win.ctx.connected and win.rec is not None, 10)
        assert win.bt_rec.isEnabled() and not win.bt_rec_save.isEnabled() and not win.rec.recording
        win.toggle_record()
        assert _wait(app, lambda: win.rec.n_samples >= 4, 10)
        assert win.bt_rec.property("active") == "true" and "REC" in win.bt_rec.text()
        win.do_stop()
        win.toggle_record()                                            # pause
        n = win.rec.n_samples
        _wait(app, lambda: False, 0.8)
        assert win.rec.n_samples == n and win.bt_rec_save.isEnabled()
        win.toggle_record()                                            # continue, same session
        assert _wait(app, lambda: win.rec.n_samples > n + 2, 10)
        target = tmp / "out" / "s.csv"
        target.parent.mkdir()
        qw.QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (str(target), ""))
        assert win.save_recording() and target.exists() and not win.rec.unsaved
        cols, rows = _read_rec(target)
        ev = [x[2] for x in rows if x[2]]
        assert ev.count("REC STOP") == 1 and "REC START (part 2)" in ev and "CMD STOP (decelerate)" in ev
        assert win.ctx.settings["rec_dir"] == str(target.parent)
        assert _wait(app, lambda: win.rec.unsaved, 5)                  # still recording -> unsaved again
        mw.choose = lambda p, t, text, o, d=0: (asked.append(text), 2)[1]      # Cancel
        win.disconnect_now()
        assert bus.is_connected and win.rec is not None and len(asked) == 1
        mw.choose = lambda p, t, text, o, d=0: (asked.append(text), 1)[1]      # Throw it away
        win.disconnect_now()
        assert _wait(app, lambda: not bus.is_connected and win.rec is None, 5), "recording kept after disconnect"
        assert not win.bt_rec.isEnabled() and len(asked) == 2
        bus.shutdown()
    finally:
        paths.DATA, paths.SNAPSHOTS, qw.QFileDialog.getSaveFileName, mw.choose = old


def test_light_theme_switch():
    """Light theme: no dark colour left in the stylesheet, and the window rebuilds both ways."""
    from uvfd.ui import theme as th
    old = (paths.DATA, paths.SNAPSHOTS)
    try:
        th.apply("light")
        css = th.stylesheet()
        for dark in set(th.DARK.values()) - set(th.LIGHT.values()):
            assert dark.lower() not in css.lower(), dark
        th.apply("dark")
        app, win, bus = _main_window(Path(tempfile.mkdtemp()))
        win.switch_theme()
        assert th.name() == "light" and win.ctx.settings["theme"] == "light"
        assert th.LIGHT["BG"] in app.styleSheet() and win.bt_theme.toolTip() == "Темна тема"
        win.connect_now(demo_variant="21")
        assert _wait(app, lambda: win.ctx.connected, 10)
        win.switch_theme()
        assert th.name() == "dark" and win.bt_rec.isEnabled() and win.ctx.connected
        bus.shutdown()
    finally:
        th.apply("dark")
        paths.DATA, paths.SNAPSHOTS = old


def test_mk_texts_have_no_russian_or_bulgarian_letters():
    """1.5.0 showed "Нова верзия" - the Macedonian texts must use the Macedonian alphabet only."""
    import re
    from uvfd import i18n
    bad = re.compile("[яющъыэёйьіїєўћђЯЮЩЪЫЭЁЙЬІЇЄЎЋЂ]")
    wrong = {k: v[0] for k, v in i18n.T.items() if bad.search(v[0])}
    assert not wrong, wrong
    for f in list((ROOT / "uvfd").rglob("*.py")) + [ROOT / "README.md"]:
        found = bad.findall(f.read_text(encoding="utf-8"))
        assert not found, (f.name, found)


def _saved_session():
    from uvfd.recorder import SessionRecorder
    r = SessionRecorder(CAT, {"app": "1.5.1", "link": "COM5 9600 8N2 #1", "drive": "model 209 · BIOS 21"}, t0=1000.0)
    r.values({"P0-17": 100}, "connect")
    r.start(t=1000.5)
    for k in range(40):
        r.sample(D.Snapshot(t=1001.0 + k * 0.25, ok=True, status=D.ST_FWD, fault=4 if k == 20 else 0,
                            u0={0: 100 * k, 1: 5000, 2: 5400 - k, 4: 1000 + k, 6: 65036}))
    r.stop(t=1011.0)
    r.start(t=1030.0)
    for k in range(4):
        r.sample(D.Snapshot(t=1030.25 + k * 0.25, ok=True, status=D.ST_STOP, u0={0: 0, 2: 5400}))
    out = Path(tempfile.mkdtemp()) / "uvfd_m209_bios21.csv"
    r.write(out)
    return out


def test_load_recording_roundtrip():
    from uvfd.recorder import load_recording
    rec = load_recording(_saved_session())
    assert rec.meta["drive"] == "model 209 · BIOS 21" and rec.meta["app"] == "UVFD 1.5.1"
    assert len(rec.t) == 44 and rec.t[0] == 1.0 and rec.status[0] == "FWD" and rec.status[-1] == "STOP"
    assert rec.series["run_hz"][4] == 4.0 and rec.series["out_a"][0] == 10.0 and rec.series["torque"][0] == -50.0
    assert rec.series["fault"][20] == 4.0 and rec.series["pid_fb"][0] is None
    assert len(rec.pauses) == 1 and abs(rec.pauses[0][0] - 11.0) < 1e-6 and abs(rec.pauses[0][1] - 30.0) < 1e-6
    texts = [e[2] for e in rec.events]
    assert texts[0] == "REC START (part 1)" and any(x.startswith("FAULT E-04") for x in texts)
    assert any(x.startswith("PARAM P0-17=10.0 s") for x in texts)
    bad = Path(tempfile.mkdtemp()) / "x.csv"
    bad.write_text("a,b,c\n1,2,3\n", encoding="utf-8")
    try:
        load_recording(bad)
        raise AssertionError("a foreign CSV was accepted")
    except ValueError:
        pass


def test_open_recording_window():
    """Open... -> file dialog -> the viewer; it paints, zooms, follows events, and 'Open another' loops."""
    import PySide6.QtWidgets as qw
    import uvfd.ui.recording_view as rv
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent
    old = (paths.DATA, paths.SNAPSHOTS, qw.QFileDialog.getOpenFileName, rv.RecordingDialog.exec)
    f = _saved_session()
    shown = []
    try:
        app, win, bus = _main_window(Path(tempfile.mkdtemp()))
        answers = [str(f), str(f), ""]
        qw.QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (answers.pop(0), ""))

        def fake_exec(dlg):
            shown.append(dlg)
            dlg.show()
            app.processEvents()
            img = dlg.grab()
            assert not img.isNull()
            c = dlg.chart
            assert c.keys[:2] == ["run_hz", "set_hz"] and "out_a" in c.keys
            dlg.goto_event(0)
            assert c.cursor is not None
            x0, x1 = c.x0, c.x1
            pos = QPointF(c.width() / 2, c.height() / 2)
            c.wheelEvent(QWheelEvent(pos, c.mapToGlobal(pos), QPoint(), QPoint(0, 240), Qt.NoButton,
                                     Qt.NoModifier, Qt.NoScrollPhase, False))
            assert c.x1 - c.x0 < x1 - x0
            c.grab()
            c.reset_view()
            dlg.cb_params.setChecked(True)
            assert dlg.events.rowCount() > 3
            if len(shown) == 1:
                dlg.open_other()                 # -> the file dialog again
            return 1
        rv.RecordingDialog.exec = fake_exec
        win.open_recording()
        assert len(shown) == 2 and answers == [""]
        assert win.ctx.settings["rec_dir"] == str(f.parent)
        bus.shutdown()
    finally:
        paths.DATA, paths.SNAPSHOTS, qw.QFileDialog.getOpenFileName, rv.RecordingDialog.exec = old


def test_p022_tenth_hz_formatting_and_factory():
    """P0-22 = 1 (0.1 Hz, a 400 Hz spindle): the same raw 4000 is 400.0 Hz, not 40.00."""
    p10, p14, p17 = CAT.get("P0-10"), CAT.get("P0-14"), CAT.get("P0-17")
    try:
        assert CAT.set_freq_resolution(1) and not CAT.set_freq_resolution(1)
        assert p10.fmt(4000, True) == "400.0 Hz" and p10.parse("400") == 4000
        assert p14.parse("100") == 1000 and p17.dec == p17.base_dec            # seconds do not move
        assert p10.factory_at(5000, 1) == 500 and p10.fmt(5000, dec=p10.base_dec) == "50.00"
        from uvfd.catalog import write_rank
        items = sorted([CAT.get("P1-04"), p10, CAT.get("P0-22")], key=write_rank)
        assert items[0].code == "P0-22" and items[1].code == "P0-10"          # P0-22 always first
        m = D.MON_BY_KEY["run_hz"]
        assert D.mon_dec(m, 1) == 1 and D.mon_dec(m, 2) == 2 and D.mon_dec(D.MON_BY_KEY["dc_bus"], 1) == 1
        assert D.mon_dec(D.MON_BY_KEY["out_a"], 1, 1) == 1
    finally:
        CAT.set_freq_resolution(2)
    assert p10.fmt(4000, True) == "40.00 Hz"


def test_print_changed_from_factory():
    from uvfd.ui import printing
    vals = {"P0-22": 1, "P0-10": 4000, "P0-14": 0, "P0-08": 500, "P0-03": 4, "P7-10": 209}
    rows = printing.changed_rows(CAT, vals, lambda p: p.default)
    codes = [p.code for p, _, _ in rows]
    assert "P0-10" in codes and "P0-22" in codes and "P0-03" in codes
    assert "P0-14" not in codes and "P0-08" not in codes        # 50.0 Hz at 0.1 Hz = factory 50.00 Hz
    assert "P7-10" not in codes                                  # read-only values are not settings
    lines = printing.sheet_rows(rows, vals)
    p10 = next(x for x in lines if x[0] == "P0-10")
    assert p10[1:3] == ("50.0 Hz", "400.0 Hz") and p10[3] == "Maximum frequency"
    p03 = next(x for x in lines if x[0] == "P0-03")
    assert p03[2] == "4" and p03[3].endswith("AI3 keyboard potentiometer")
    # one small slip, one page - the HTML version made 33 pages of 32 rows
    import os
    import re
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtPrintSupport import QPrinter
    QApplication.instance() or QApplication([])
    fn = Path(tempfile.mkdtemp()) / "slip.pdf"
    pr = QPrinter(QPrinter.HighResolution)
    pr.setOutputFormat(QPrinter.PdfFormat)
    pr.setOutputFileName(str(fn))
    assert printing.print_sheet(pr, "Параметри:", "BIOS 21", lines * 1) == 1
    assert len(re.findall(rb"/Type\s*/Page[^s]", fn.read_bytes())) == 1
    fn2 = Path(tempfile.mkdtemp()) / "long.pdf"
    pr2 = QPrinter(QPrinter.HighResolution)
    pr2.setOutputFormat(QPrinter.PdfFormat)
    pr2.setOutputFileName(str(fn2))
    assert printing.print_sheet(pr2, "Параметри:", "", lines * 60) >= 2     # long lists go on


def test_p022_drive_in_the_window():
    """A drive at P0-22 = 1: the screen reads 400.0 Hz, and typing 400 in Basic settings writes 4000."""
    old = (paths.DATA, paths.SNAPSHOTS)
    try:
        app, win, bus = _main_window(Path(tempfile.mkdtemp()))
        sim = SimDrive(CAT, "21")
        for (g, i), v in {(0, 22): 1, (0, 10): 4000, (0, 12): 4000, (0, 14): 0, (1, 4): 4000, (0, 8): 1000,
                          (0, 17): 10, (0, 18): 10, (1, 5): 24000}.items():
            sim.ram[(g, i)] = sim.eeprom[(g, i)] = v
        bus.sim = sim
        win.connect_now(demo_variant="21")
        assert _wait(app, lambda: win.ctx.connected, 10)
        assert CAT.p022 == 1 and abs(bus.max_hz - 400.0) < 1e-6
        assert win.basic_editors["P0-10"].edit.text() == "400.0"
        ed = win.basic_editors["P0-12"]
        ed.edit.setText("350")
        win.mark_basic_dirty("P0-12")
        win.write_basic("P0-12")
        assert _wait(app, lambda: sim.ram[(0, 12)] == 3500, 5), sim.ram[(0, 12)]
        sim.cmd = D.CMD_FWD                                     # runs to P0-08 = 1000 = 100.0 Hz
        assert _wait(app, lambda: win.kpi["set_hz"].val.text() == "100.00", 5), win.kpi["set_hz"].val.text()
        assert _wait(app, lambda: abs(win.gauge.value - 100.0) < 1, 10), win.gauge.value   # not 10.0
        assert _wait(app, lambda: win.kpi["rpm"].val.text() == "6000", 5), win.kpi["rpm"].val.text()  # not 60000
        sim.cmd = D.CMD_STOP
        bus.shutdown()
    finally:
        CAT.set_freq_resolution(2)
        paths.DATA, paths.SNAPSHOTS = old


def test_settings_read_save_as_print_and_remember_default():
    """Settings: opening reads everything; Save profile is a classic Save as that Profiles then lists;
    Print and Remember-as-factory read everything first; after remembering nothing is 'changed'."""
    import PySide6.QtWidgets as qw
    import uvfd.ui.printing as pr
    import uvfd.ui.common as cm
    from PySide6.QtCore import Qt
    from uvfd.ui.setup_dialog import SetupDialog
    old = (paths.DATA, paths.SNAPSHOTS, pr.preview, qw.QFileDialog.getSaveFileName, cm.choose)
    got = {}
    tmp = Path(tempfile.mkdtemp())
    try:
        app, win, bus = _main_window(tmp)
        assert not hasattr(win, "bt_read")                     # no Read on the main screen any more
        win.connect_now(demo_variant="21")
        assert _wait(app, lambda: win.ctx.connected, 10)
        pr.preview = lambda parent, title, meta, rows, values: got.update(rows=rows, values=values)
        other = tmp / "elsewhere"
        qw.QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (str(other / "vreteno"), ""))
        d = SetupDialog(win, win.ctx)
        assert not hasattr(d, "bt_read") and d.bt_read_all.isEnabled()
        assert _wait(app, lambda: d._reading is None and len(win.ctx.values) > 300, 30)   # read all on open
        win.ctx.values["P0-17"] = 123
        d.refresh_counts()
        g0 = next(d.nav.item(i) for i in range(d.nav.count()) if d.nav.item(i).data(Qt.UserRole) == "g0")
        assert g0.data(Qt.UserRole + 4) >= 1                   # amber count on the group
        d.read_then("setup:print")
        assert _wait(app, lambda: "rows" in got, 30), "print did not happen"
        assert any(r[0].code == "P0-03" for r in got["rows"])
        d.read_then("setup:save")
        f = other / "vreteno.json"
        assert _wait(app, lambda: f.exists(), 30), "Save as did not write"
        assert win.ctx.settings["profile_dirs"] == [str(other)]
        names = [x.name for x in store.list_snapshots(win.ctx.settings["profile_dirs"])]
        assert "vreteno" in names                              # Profiles shows it
        win.ctx.demo = None                                    # remembering is not offered for DEMO
        cm.choose = lambda *a, **k: 0                          # the warning: "Remember"
        d.update_enabled()
        assert d.bt_default.isEnabled()
        d.remember_default()
        bios = win.ctx.identity.bios_key
        assert _wait(app, lambda: (win.ctx.fw.versions.get(bios) or {}).get("factory"), 30)
        assert d.count_changed() == 0                          # the drive is now its own factory
        d.done(0)
        bus.shutdown()
    finally:
        paths.DATA, paths.SNAPSHOTS, pr.preview, qw.QFileDialog.getSaveFileName, cm.choose = old


def test_write_lowers_limits_in_any_order():
    """The 400 Hz spindle drive: P0-10/12/14 all 10x too high. Lowering P0-10 first is refused
    while P0-12 is above it - the write must still get every one of them through."""
    from uvfd.bus import WriteItem, job_write
    sim, link = sim_link("21")
    for (g, i), v in {(0, 22): 1, (0, 10): 40000, (0, 12): 40000, (0, 14): 10000}.items():
        sim.ram[(g, i)] = sim.eeprom[(g, i)] = v

    class B:
        pass
    from uvfd.bus import Bus
    b = B()
    b.link, b.cat, b.values_cache = link, CAT, {}
    b.lang = lambda: "en"
    b.read_strict = Bus.read_strict.__get__(b)
    b._emit_values = lambda vals, why: None
    gen = job_write(b, [WriteItem(CAT.get(c), v) for c, v in (("P0-10", 4000), ("P0-12", 4000),
                                                             ("P0-14", 1000))], require_stop=False)
    try:
        while True:
            next(gen)
    except StopIteration as e:
        res = e.value
    assert all(r.status == "ok" for r in res), [(r.code, r.status) for r in res]
    assert (sim.ram[(0, 10)], sim.ram[(0, 12)], sim.ram[(0, 14)]) == (4000, 4000, 1000)


def test_signed_power_and_impossible_temperature():
    """A drive with no motor reported power 65535 (-0.1 kW) and heatsink 64848 - shown as is before."""
    old = (paths.DATA, paths.SNAPSHOTS)
    try:
        app, win, bus = _main_window(Path(tempfile.mkdtemp()))
        win.connect_now(demo_variant="21")
        assert _wait(app, lambda: win.ctx.connected, 10)
        s = D.Snapshot(t=time.time(), ok=True, status=D.ST_FWD, fault=0,
                       u0={0: 17640, 1: 17640, 2: 2992, 3: 102, 4: 0, 5: 65535, 6: 0, 7: 0, 8: 24, 11: 64848})
        bus.shutdown()
        app.processEvents()
        win.ctx.values["P7-07"] = 26
        win.on_snapshot(s)
        assert win.kpi["out_kw"].val.text() == "-0.1"
        assert win.mon_labels[11].text() == "-6.88 V (AI3)"          # BIOS 21: U0-11 is the keypad pot
        win.apply_values({"P7-07": 26})
        assert win.kpi["temp"].val.text() == "26"                      # the tile reads P7-07
        win.on_snapshot(D.Snapshot(t=time.time(), ok=True, status=D.ST_STOP, u0={11: 31}))
        assert win.mon_labels[11].text() == "31 °C"                   # a drive where U0-11 is temperature
        win.ctx.values["P7-07"] = 64848
        win.apply_values({"P7-07": 64848})
        assert win.kpi["temp"].val.text() == "?" and "64848" in win.kpi["temp"].minmax.text()
        assert D.temp_plausible(35) and not D.temp_plausible(-688)
    finally:
        paths.DATA, paths.SNAPSHOTS = old


def test_slip_marks_p022_shifts_and_keeps_the_motor():
    """The spindle profile: P2-02 = 500 is the factory 5.00 Hz moved by P0-22 (not a change), and the
    motor nameplate (factory depends on the model) must be on the slip anyway."""
    from uvfd.ui import printing
    vals = {"P0-22": 1, "P0-10": 4000, "P2-02": 500, "P1-03": 800, "P1-04": 4000, "P1-05": 24000,
            "P0-17": 100, "P8-00": 200}
    kinds = {p.code: k for p, _, _, k in printing.slip_rows(CAT, vals, lambda p: p.default)}
    assert kinds["P0-10"] == "changed" and kinds["P0-22"] == "changed"
    assert kinds["P2-02"] == "p022" and kinds["P8-00"] == "p022"
    assert kinds["P1-03"] == "always" and kinds["P1-05"] == "always" and kinds["P0-17"] == "always"
    lines = {x[0]: x for x in printing.sheet_rows(printing.slip_rows(CAT, vals, lambda p: p.default), vals)}
    assert lines["P1-04"][1] == "—" and lines["P1-04"][2] == "400.0 Hz"


def test_factory_reset_that_does_nothing_is_an_error():
    """WSTG600 has no 0x1F01 in its manual: a drive that takes the write but keeps every value must
    report 'did not happen' (with the keypad way), not success."""
    from uvfd.bus import JobError, job_factory
    sim, link = sim_link("21")
    sim.ram[(0, 3)] = sim.eeprom[(0, 3)] = 4
    sim._initialise = lambda mode: None                  # accepts 0x1F01, resets nothing

    class B:
        pass
    b = B()
    b.link, b.cat = link, CAT
    b.lang = lambda: "en"
    try:
        gen = job_factory(b, D.INIT_FACTORY, None, 0.0, {"P0-03": 4})
        while True:
            next(gen)
    except JobError as e:
        assert "did NOT happen" in str(e) and "PP-01 = 1" in str(e)
    else:
        raise AssertionError("a reset that changed nothing passed")
    sim2, link2 = sim_link("21")
    sim2.ram[(0, 3)] = sim2.eeprom[(0, 3)] = 4
    b.link = link2
    gen = job_factory(b, D.INIT_FACTORY, None, 0.0, {"P0-03": 4})
    try:
        while True:
            next(gen)
    except StopIteration as e:
        assert e.value == D.INIT_FACTORY and sim2.ram[(0, 3)] != 4     # a real reset passes


def test_version_compare():
    from uvfd.updater import is_newer
    assert is_newer("1.10.0", "1.9.0")
    assert not is_newer("1.0.0", "1.0.0")
    assert is_newer("v1.0.1", "1.0.0")


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok   ", name)
            except Exception as e:                              # noqa: BLE001
                fails += 1
                print("FAIL ", name, "-", repr(e))
    print("\n%s" % ("ALL PASSED" if not fails else "%d FAILED" % fails))
    sys.exit(1 if fails else 0)
