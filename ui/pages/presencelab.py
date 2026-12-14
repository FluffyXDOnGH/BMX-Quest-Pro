import threading

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (QButtonGroup, QHBoxLayout, QLineEdit, QScrollArea, QVBoxLayout, QWidget)
from ui.i18n import t
from ui.sfx import sfx
from ui.services import fg_load_coro, fg_save_coro, lab_run_coro
from ui.theme import CYAN, GOLD, VIOLET, mk_btn, mk_label
from ui.widgets import Chip, Toggle, mk_panel, page_header, section_title

DEVICES = ("desktop", "ios", "android")
STATUSES = ("online", "idle", "dnd", "invisible")
KINDS = ("playing", "streaming", "listening", "watching", "competing", "custom")
_KEY = "lab"


class _Events(QObject):
    event = Signal(object)


def _fmt(sec: int) -> str:
    sec = max(0, int(sec))
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


class PresenceLabPage(QWidget):
    def __init__(self, account, win):
        super().__init__()
        self.win, self.account = win, account
        self._running = False
        self._filling = False
        self._stop = threading.Event()
        self._ev = _Events()
        self._ev.event.connect(self._on_event)
        self.destroyed.connect(lambda *_a, ev=self._stop: ev.set())

        lay = QVBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.setSpacing(14)

        self.state = Chip(t("fg_idle"), "info", "bolt")
        lay.addWidget(page_header(t("lab_title"), account["username"], [self.state]))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.viewport().setAutoFillBackground(False)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        body = QWidget()
        body.setAttribute(Qt.WA_TranslucentBackground)
        bl = QVBoxLayout(body)
        bl.setContentsMargins(0, 0, 4, 0)
        bl.setSpacing(14)
        scroll.setWidget(body)
        lay.addWidget(scroll, 1)

        bl.addWidget(mk_label(t("lab_hint"), "muted", wrap=True))

        # ── device + status ──
        p1 = mk_panel(CYAN)
        l1 = QVBoxLayout(p1)
        l1.setContentsMargins(18, 16, 18, 16)
        l1.setSpacing(10)
        l1.addWidget(section_title("phone", t("lab_device"), CYAN))
        self.dev_grp, self.dev_btns = self._segment(
            l1, DEVICES, {"desktop": "lab_dev_desktop", "ios": "lab_dev_ios", "android": "lab_dev_android"})
        l1.addSpacing(4)
        l1.addWidget(section_title("activity", t("lab_status"), CYAN))
        self.st_grp, self.st_btns = self._segment(
            l1, STATUSES, {k: "lab_st_" + k for k in STATUSES})
        bl.addWidget(p1)

        # ── activity ──
        p2 = mk_panel(VIOLET)
        l2 = QVBoxLayout(p2)
        l2.setContentsMargins(18, 16, 18, 16)
        l2.setSpacing(10)
        l2.addWidget(section_title("sparkles", t("lab_activity"), VIOLET))
        self.kind_grp, self.kind_btns = self._segment(
            l2, KINDS, {k: "lab_ty_" + k for k in KINDS})

        self.f_name, self.name = self._field(l2)
        self.f_details, self.details = self._field(l2)
        self.f_state, self.state_edit = self._field(l2)
        self.f_url, self.url = self._field(l2, ph="https://twitch.tv/...")
        self.f_emoji, self.emoji = self._field(l2, maxlen=8)

        trow = QHBoxLayout()
        trow.setSpacing(10)
        self.timer_tg = Toggle(True)
        trow.addWidget(self.timer_tg)
        self.timer_lbl = mk_label(t("lab_timer"), "muted")
        trow.addWidget(self.timer_lbl)
        trow.addStretch()
        self.timer_row = QWidget()
        self.timer_row.setLayout(trow)
        trow.setContentsMargins(0, 0, 0, 0)
        l2.addWidget(self.timer_row)

        drow = QHBoxLayout()
        drow.setContentsMargins(0, 0, 0, 0)
        drow.setSpacing(10)
        drow.addWidget(mk_label(t("lab_duration"), "muted"))
        self.mins = QLineEdit("0")
        self.mins.setValidator(QIntValidator(0, 100000, self))
        self.mins.setFixedWidth(90)
        self.mins.setAlignment(Qt.AlignCenter)
        drow.addWidget(self.mins)
        drow.addStretch()
        l2.addLayout(drow)
        bl.addWidget(p2)

        # ── run ──
        p3 = mk_panel(GOLD)
        l3 = QVBoxLayout(p3)
        l3.setContentsMargins(18, 16, 18, 16)
        l3.setSpacing(10)
        self.now_lbl = mk_label(t("fg_nothing"), "h3")
        self.time_lbl = mk_label("", "muted")
        l3.addWidget(self.now_lbl)
        l3.addWidget(self.time_lbl)
        brow = QHBoxLayout()
        self.start_btn = mk_btn(t("fg_start"), "primary", self._start, icon="play")
        self.stop_btn = mk_btn(t("fg_stop"), "stop", self._halt, icon="stop")
        brow.addWidget(self.start_btn)
        brow.addWidget(self.stop_btn)
        brow.addStretch()
        l3.addLayout(brow)
        bl.addWidget(p3)
        bl.addStretch()

        self._controls = (list(self.dev_btns.values()) + list(self.st_btns.values()) + list(self.kind_btns.values())
                          + [self.name, self.details, self.state_edit, self.url, self.emoji,
                             self.timer_tg, self.mins, self.start_btn])
        for g in (self.dev_grp, self.st_grp):
            g.buttonToggled.connect(lambda *_: self._save())
        self.kind_grp.buttonToggled.connect(self._kind_changed)
        for e in (self.name, self.details, self.state_edit, self.url, self.emoji, self.mins):
            e.editingFinished.connect(self._save)
        self.timer_tg.toggled.connect(lambda *_: self._save())

        self._set_defaults()
        self._apply_kind()
        self._sync_buttons()
        win.bridge.submit(fg_load_coro(account["user_id"], _KEY), self._loaded)

    # ───────── building helpers ─────────
    def _segment(self, parent_layout, keys, labels):
        grp = QButtonGroup(self)
        grp.setExclusive(True)
        row = QHBoxLayout()
        row.setSpacing(8)
        btns = {}
        for k in keys:
            b = mk_btn(t(labels[k]), "choice")
            b.setCheckable(True)
            grp.addButton(b)
            row.addWidget(b)
            btns[k] = b
        row.addStretch()
        parent_layout.addLayout(row)
        return grp, btns

    def _field(self, parent_layout, ph="", maxlen=128):
        w = QWidget()
        wl = QVBoxLayout(w)
        wl.setContentsMargins(0, 0, 0, 0)
        wl.setSpacing(4)
        lb = mk_label("", "muted")
        ed = QLineEdit()
        ed.setPlaceholderText(ph)
        ed.setMaxLength(maxlen if maxlen != 128 else 256)
        ed.setClearButtonEnabled(True)
        wl.addWidget(lb)
        wl.addWidget(ed)
        w._lb = lb
        parent_layout.addWidget(w)
        return w, ed

    @staticmethod
    def _checked(btns):
        for k, b in btns.items():
            if b.isChecked():
                return k
        return next(iter(btns))

    def _set_defaults(self):
        self.dev_btns["desktop"].setChecked(True)
        self.st_btns["online"].setChecked(True)
        self.kind_btns["playing"].setChecked(True)

    # ───────── state ─────────
    def _cfg(self) -> dict:
        try:
            mins = int(self.mins.text() or 0)
        except ValueError:
            mins = 0
        return {"device": self._checked(self.dev_btns), "status": self._checked(self.st_btns),
                "kind": self._checked(self.kind_btns), "name": self.name.text().strip(),
                "details": self.details.text().strip(), "state": self.state_edit.text().strip(),
                "url": self.url.text().strip(), "emoji": self.emoji.text().strip(),
                "timer": self.timer_tg.isChecked(), "mins": mins}

    def _loaded(self, res, exc):
        if exc or not isinstance(res, dict) or not res:
            return
        self._filling = True
        try:
            for btns, key in ((self.dev_btns, "device"), (self.st_btns, "status"), (self.kind_btns, "kind")):
                b = btns.get(res.get(key))
                if b is not None:
                    b.setChecked(True)
            self.name.setText(str(res.get("name") or ""))
            self.details.setText(str(res.get("details") or ""))
            self.state_edit.setText(str(res.get("state") or ""))
            self.url.setText(str(res.get("url") or ""))
            self.emoji.setText(str(res.get("emoji") or ""))
            self.timer_tg.setChecked(bool(res.get("timer", True)))
            self.mins.setText(str(int(res.get("mins") or 0)))
        finally:
            self._filling = False
        self._apply_kind()

    def _save(self, *_):
        if self._filling:
            return
        self.win.bridge.submit(fg_save_coro(self.account["user_id"], self._cfg(), _KEY))

    def _kind_changed(self, *_):
        self._apply_kind()
        self._save()

    def _apply_kind(self):
        k = self._checked(self.kind_btns)
        custom = k == "custom"
        self.f_name._lb.setText(t("lab_name"))
        self.f_details._lb.setText(t("lab_details"))
        self.f_state._lb.setText(t("lab_custom_text" if custom else "lab_state"))
        self.f_url._lb.setText(t("lab_url"))
        self.f_emoji._lb.setText(t("lab_emoji"))
        self.f_name.setVisible(not custom)
        self.f_details.setVisible(not custom)
        self.f_state.setVisible(True)
        self.f_url.setVisible(k == "streaming")
        self.f_emoji.setVisible(custom)
        self.timer_row.setVisible(not custom)

    def _sync_buttons(self):
        run = self._running
        for w in self._controls:
            w.setEnabled(not run)
        self.stop_btn.setEnabled(run)

    # ───────── run ─────────
    def _toast(self, key, tone="warn"):
        self.win.toast.show_msg(t(key), tone, 4200)

    def _start(self):
        if self._running:
            return
        cfg = self._cfg()
        if cfg["kind"] == "custom":
            if not cfg["state"] and not cfg["emoji"]:
                return self._toast("lab_need_custom")
        else:
            if not cfg["name"]:
                return self._toast("lab_need_name")
            if cfg["kind"] == "streaming":
                from core.presence_lab import valid_stream_url
                if not valid_stream_url(cfg["url"]):
                    return self._toast("lab_bad_url")
        self._save()
        self._stop = stop = threading.Event()
        self._running = True
        self.state.set(t("fg_preparing"), "info", "clock")
        self._sync_buttons()
        ev = self._ev
        self.win.bridge.submit(lab_run_coro(self.account["user_id"], cfg, lambda d: ev.event.emit(d), stop.is_set),
                               self._run_done)

    def _halt(self):
        self._stop.set()
        self.stop_btn.setEnabled(False)
        self.state.set(t("fg_stopping"), "warn", "clock")

    def _run_done(self, res, exc):
        self._running = False
        self.now_lbl.setText(t("fg_nothing"))
        self.time_lbl.setText("")
        self._sync_buttons()
        if exc:
            sfx.play("error")
            self.state.set(t("fg_failed"), "err", "x-circle")
        elif res == "finished":
            sfx.play("run_complete")
            self.state.set(t("fg_finished"), "ok", "check-circle")
        elif res == "error":
            pass
        else:
            sfx.play("run_stopped")
            self.state.set(t("fg_idle"), "info", "bolt")

    def _on_event(self, d):
        if not self._running or not isinstance(d, dict):
            return
        k = d.get("type")
        if k == "state":
            key = d.get("key")
            if key == "preparing":
                self.state.set(t("fg_preparing"), "info", "clock")
            elif key == "running":
                sfx.play("run_start")
                self.state.set(t("fg_running"), "ok", "play")
            elif key == "reconnecting":
                self.state.set(t("fg_reconnecting"), "warn", "clock")
        elif k == "active":
            self.now_lbl.setText(t("lab_active", name=d.get("name") or ""))
        elif k == "tick":
            el, dur = d["elapsed"], d.get("dur")
            self.time_lbl.setText(f"{_fmt(el)} / {_fmt(dur)}" if dur else f"{_fmt(el)}  ·  ∞")
        elif k == "error":
            self.state.set(t("fg_failed"), "err", "x-circle")
            self._toast(d.get("key") or "err_unknown", "error")
