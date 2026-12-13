import re
import threading

from PySide6.QtCore import QAbstractTableModel, QModelIndex, QObject, QTimer, Qt, Signal
from PySide6.QtGui import QColor, QIntValidator
from PySide6.QtWidgets import (QAbstractItemView, QHBoxLayout, QHeaderView, QLineEdit, QTableWidget,
                               QTableView, QTableWidgetItem, QVBoxLayout, QWidget)
from ui.effects import cascade
from ui.i18n import t
from ui.sfx import sfx
from ui.services import (db, fg_init_coro, fg_load_coro, fg_run_coro, fg_save_coro,
                         fg_sync_coro, fgps_run_coro)
from ui.theme import GOLD, PINK, VIOLET, mk_btn, mk_label
from ui.widgets import Chip, GlowBar, mk_panel, page_header, section_title

INF = "∞"


class _Events(QObject):
    event = Signal(object)


def _fmt(sec: int) -> str:
    sec = max(0, int(sec))
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def _table(cols: int, headers=None):
    tb = QTableWidget(0, cols)
    tb.setSelectionBehavior(QAbstractItemView.SelectRows)
    tb.setSelectionMode(QAbstractItemView.SingleSelection)
    tb.setEditTriggers(QAbstractItemView.NoEditTriggers)
    tb.setShowGrid(False)
    tb.setAlternatingRowColors(True)
    tb.verticalHeader().setVisible(False)
    tb.verticalHeader().setDefaultSectionSize(34)
    tb.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    tb.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
    if headers:
        tb.setHorizontalHeaderLabels(headers)
        tb.horizontalHeader().setHighlightSections(False)
    else:
        tb.horizontalHeader().setVisible(False)
    return tb


class _GamesModel(QAbstractTableModel):

    def __init__(self):
        super().__init__()
        self.rows: list[tuple] = []

    def set_rows(self, rows):
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else 1

    def data(self, idx, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and idx.isValid():
            return self.rows[idx.row()][1]
        return None


_GAMES_QSS = """
QTableView#games { background: rgba(3,4,10,0.40); border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px; alternate-background-color: rgba(255,255,255,0.022);
    selection-background-color: rgba(246,183,60,0.22); selection-color: #FFFFFF; outline: 0; }
QTableView#games::item { padding: 6px 10px; border: none; }
QTableView#games::item:hover { background: rgba(56,214,240,0.08); }
QTableView#games::item:selected { background: rgba(246,183,60,0.22); color: #FFFFFF; }
"""


class FakeGamePage(QWidget):
    def __init__(self, account, win, platform="pc"):
        super().__init__()
        self.win, self.account = win, account
        self.is_ps = platform == "ps"
        self.is_xbox = platform == "xbox"
        self.is_console = self.is_ps or self.is_xbox
        self._kind = "ps" if self.is_ps else ("xbox" if self.is_xbox else "")
        self.items: list[dict] = []
        self._results: list[tuple] = []
        self._loaded = False
        self._running = False
        self._syncing = False
        self._cur = -1
        self._stop = threading.Event()
        self._ev = _Events()
        self._ev.event.connect(self._on_event)
        self.destroyed.connect(lambda *_a, ev=self._stop: ev.set())

        lay = QVBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.setSpacing(14)

        self.state = Chip(t("fg_idle"), "info", "gamepad")
        self.count_chip = Chip("0", "gold", "layers")
        self.sync_btn = mk_btn(t("fg_sync"), "ghost", lambda: self._sync(True), icon="refresh")
        self.header = page_header(t("fgxb_title" if self.is_xbox else ("fgps_title" if self.is_ps else "fg_title")),
                                  account["username"],
                                  [self.count_chip, self.state, self.sync_btn])
        lay.addWidget(self.header)

        body = QHBoxLayout()
        body.setSpacing(14)
        lay.addLayout(body, 1)

        self.left = mk_panel(VIOLET)
        ll = QVBoxLayout(self.left)
        ll.setContentsMargins(18, 16, 18, 16)
        ll.setSpacing(10)
        ll.addWidget(section_title("search", t("fgxb_catalog" if self.is_xbox else ("fgps_catalog" if self.is_ps else "fg_catalog")), VIOLET))
        self.search = QLineEdit()
        self.search.setPlaceholderText(t("fg_search"))
        self.search.setClearButtonEnabled(True)
        self._deb = QTimer(self)
        self._deb.setSingleShot(True)
        self._deb.setInterval(150)
        self._deb.timeout.connect(self._search)
        self.search.textChanged.connect(lambda _t: self._deb.start())
        ll.addWidget(self.search)
        self.gmodel = _GamesModel()
        self.games = QTableView()
        self.games.setObjectName("games")
        self.games.setStyleSheet(_GAMES_QSS)
        self.games.setModel(self.gmodel)
        self.games.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.games.setSelectionMode(QAbstractItemView.SingleSelection)
        self.games.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.games.setShowGrid(False)
        self.games.setAlternatingRowColors(True)
        self.games.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.games.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.games.verticalHeader().setVisible(False)
        self.games.verticalHeader().setDefaultSectionSize(34)
        self.games.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        self.games.horizontalHeader().setVisible(False)
        self.games.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.games.selectionModel().selectionChanged.connect(lambda *_: self._sync_buttons())
        self.games.doubleClicked.connect(lambda *_: self._add())
        ll.addWidget(self.games, 1)

        add = QHBoxLayout()
        add.setSpacing(8)
        add.addWidget(mk_label(t("fg_minutes"), "muted"))
        self.mins = QLineEdit("30")
        self.mins.setValidator(QIntValidator(1, 100000, self))
        self.mins.setFixedWidth(84)
        self.mins.setAlignment(Qt.AlignCenter)
        add.addWidget(self.mins)
        self.open_btn = mk_btn(t("fg_open") + " " + INF, "flt", self._toggle_open)
        self.open_btn.setCheckable(True)
        self.open_btn.setToolTip(t("fg_open_tip"))
        add.addWidget(self.open_btn)
        add.addStretch()
        self.add_btn = mk_btn(t("fg_add"), "primary", self._add, icon="plus", size=16)
        add.addWidget(self.add_btn)
        ll.addLayout(add)
        body.addWidget(self.left, 5)

        self.right = mk_panel(GOLD)
        rl = QVBoxLayout(self.right)
        rl.setContentsMargins(18, 16, 18, 16)
        rl.setSpacing(10)
        rl.addWidget(section_title("list", t("fg_queue"), GOLD))
        rl.addWidget(mk_label(t("fg_queue_hint"), "muted", wrap=True))
        self.queue = _table(3, ["#", t("fg_col_game"), t("fg_col_time")])
        hh = self.queue.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Fixed)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.Fixed)
        self.queue.setColumnWidth(0, 36)
        self.queue.setColumnWidth(2, 104)
        self.queue.itemSelectionChanged.connect(self._sync_buttons)
        self.queue.itemChanged.connect(self._time_edited)
        self.queue.setEditTriggers(QAbstractItemView.DoubleClicked | QAbstractItemView.EditKeyPressed)
        rl.addWidget(self.queue, 1)

        tools = QHBoxLayout()
        tools.setSpacing(8)
        self.up_btn = mk_btn("▲", "ghost", lambda: self._move(-1), cursor=True)
        self.dn_btn = mk_btn("▼", "ghost", lambda: self._move(1), cursor=True)
        self.rm_btn = mk_btn("", "ghostDanger", self._remove, icon="trash", size=16)
        self.rm_btn.setToolTip(t("fg_remove"))
        self.clr_btn = mk_btn(t("fg_clear"), "ghost", self._clear)
        self.loop_btn = mk_btn(t("fg_loop"), "flt", self._save)
        self.loop_btn.setCheckable(True)
        self.loop_btn.setToolTip(t("fg_loop_tip"))
        for w in (self.up_btn, self.dn_btn, self.rm_btn, self.clr_btn):
            tools.addWidget(w)
        tools.addStretch()
        tools.addWidget(self.loop_btn)
        rl.addLayout(tools)

        mrow = QHBoxLayout()
        mrow.setSpacing(8)
        self.mode_btn = mk_btn(t("fgps_use_ps4" if self.is_ps else "fg_show_win"), "flt", self._save)
        self.mode_btn.setCheckable(True)
        self.mode_btn.setToolTip(t("fgps_ps4_tip" if self.is_ps else "fg_show_tip"))
        mrow.addWidget(self.mode_btn)
        if self.is_xbox:
            self.mode_btn.hide()
        mrow.addWidget(mk_label(t("fgxb_hint" if self.is_xbox else ("fgps_hint" if self.is_ps else "fg_win_hint")),
                                "muted", wrap=True), 1)
        rl.addLayout(mrow)

        self.now_lbl = mk_label(t("fg_nothing"), "h3")
        self.time_lbl = mk_label("", "muted")
        nrow = QHBoxLayout()
        nrow.addWidget(self.now_lbl, 1)
        nrow.addWidget(self.time_lbl)
        rl.addLayout(nrow)
        self.bar = GlowBar(10, GOLD, PINK)
        rl.addWidget(self.bar)

        run = QHBoxLayout()
        run.setSpacing(10)
        self.start_btn = mk_btn(t("fg_start"), "primary", self._start, icon="play", size=16)
        self.stop_btn = mk_btn(t("fg_stop"), "stop", self._halt, icon="stop", size=16)
        run.addWidget(self.start_btn, 1)
        run.addWidget(self.stop_btn, 1)
        rl.addLayout(run)
        body.addWidget(self.right, 6)

        self._sync_buttons()

    # ───────── lifecycle ─────────
    def showEvent(self, e):
        super().showEvent(e)
        if self._loaded:
            return
        self._loaded = True
        self.win.bridge.submit(fg_load_coro(self.account["user_id"], self._kind), self._loaded_cb)
        self.win.bridge.submit(fg_init_coro(), self._init_cb)

    def play_in(self):
        cascade([self.header, self.left, self.right], 0, 90)

    def _loaded_cb(self, d, exc):
        if exc or not isinstance(d, dict):
            return
        for it in d.get("items") or []:
            try:
                self.items.append({"app_id": str(it["app_id"]), "name": str(it["name"]),
                                   "mins": max(0, int(it.get("mins") or 0))})
            except Exception:
                continue
        self.loop_btn.setChecked(bool(d.get("loop")))
        self.mode_btn.setChecked(bool(d.get("ps4" if self.is_ps else "show", False)))
        self._search()
        self._render_queue()

    def _init_cb(self, res, exc):
        n = res.get("count", 0) if isinstance(res, dict) else 0
        self.count_chip.set(str(n), "gold", "layers")
        if n:
            self._search()
        if exc or not isinstance(res, dict) or res.get("stale"):
            self._sync(False)

    # ───────── catalog ─────────
    def _sync(self, manual):
        if self._syncing:
            return
        self._syncing = True
        self.sync_btn.setEnabled(False)
        self.state.set(t("fg_syncing"), "info", "clock")
        self.win.bridge.submit(fg_sync_coro(self.account["user_id"]),
                               lambda res, exc, m=manual: self._sync_done(res, exc, m))

    def _sync_done(self, res, exc, manual):
        self._syncing = False
        self.sync_btn.setEnabled(True)
        self._set_idle_chip()
        if exc or not isinstance(res, dict) or res.get("_error"):
            key = "err_unknown" if exc or not isinstance(res, dict) else res["_error"]
            if manual or self.gmodel.rowCount() == 0:
                self.win.toast.show_msg(t("fg_sync_fail") + " — " + t(key), "error", 4200)
            return
        self.count_chip.set(str(res["count"]), "gold", "layers")
        self._search()
        if manual:
            self.win.toast.show_msg(t("fg_sync_ok", n=res["count"]), "success", 2600)

    def _search(self):
        try:
            rows = db.search_games_sync(self.search.text(), win_only=not self.is_console)
        except Exception:
            return
        self._results = rows
        self.gmodel.set_rows(rows)
        self._sync_buttons()

    # ───────── queue ─────────
    def _game_row(self):
        i = self.games.currentIndex()
        return i.row() if i.isValid() else -1

    def _toggle_open(self):
        self.mins.setEnabled(not self.open_btn.isChecked())

    def _add(self):
        if self._running:
            return
        r = self._game_row()
        if r < 0 or r >= len(self._results):
            return
        aid, name = self._results[r]
        mins = 0 if self.open_btn.isChecked() else int(self.mins.text() or 0)
        if self.open_btn.isChecked() is False and mins <= 0:
            self.win.toast.show_msg(t("fg_need_time"), "warn", 2600)
            return
        self.items.append({"app_id": aid, "name": name, "mins": mins})
        self._render_queue(select=len(self.items) - 1)
        self._save()

    def _remove(self):
        r = self.queue.currentRow()
        if self._running or not (0 <= r < len(self.items)):
            return
        del self.items[r]
        self._render_queue(select=min(r, len(self.items) - 1))
        self._save()

    def _clear(self):
        if self._running:
            return
        self.items.clear()
        self._render_queue()
        self._save()

    def _move(self, d):
        r = self.queue.currentRow()
        n = r + d
        if self._running or not (0 <= r < len(self.items)) or not (0 <= n < len(self.items)):
            return
        self.items[r], self.items[n] = self.items[n], self.items[r]
        self._render_queue(select=n)
        self._save()

    def _time_edited(self, item):
        if item.column() != 2 or getattr(self, "_filling", False):
            return
        r = item.row()
        if self._running or not (0 <= r < len(self.items)):
            return
        txt = item.text().strip()
        if INF in txt or txt in ("0", ""):
            self.items[r]["mins"] = 0
        else:
            digits = re.sub(r"\D", "", txt)
            if digits and int(digits) > 0:
                self.items[r]["mins"] = min(int(digits), 100000)
        self._render_queue(select=r)
        self._save()

    @staticmethod
    def _time_txt(m):
        return INF if not m else f"\u202a{m} {t('fg_min')}\u202c"

    def _render_queue(self, select=None):
        self._filling = True
        self.queue.setRowCount(len(self.items))
        for r, it in enumerate(self.items):
            a = QTableWidgetItem(str(r + 1))
            a.setTextAlignment(Qt.AlignCenter)
            a.setFlags(a.flags() & ~Qt.ItemIsEditable)
            b = QTableWidgetItem(it["name"])
            b.setFlags(b.flags() & ~Qt.ItemIsEditable)
            c = QTableWidgetItem(self._time_txt(it["mins"]))
            c.setTextAlignment(Qt.AlignCenter)
            for col, w in enumerate((a, b, c)):
                self.queue.setItem(r, col, w)
        self._filling = False
        if select is not None and 0 <= select < len(self.items):
            self.queue.selectRow(select)
        self._mark_current()
        self._sync_buttons()

    def _mark_current(self):
        self._filling = True
        for r in range(self.queue.rowCount()):
            for c in range(3):
                it = self.queue.item(r, c)
                if it:
                    it.setBackground(QColor(246, 183, 60, 60) if (self._running and r == self._cur)
                                     else QColor(0, 0, 0, 0))
        self._filling = False

    def _save(self, *_):
        data = {"items": self.items, "loop": self.loop_btn.isChecked(),
                ("ps4" if self.is_ps else "show"): self.mode_btn.isChecked()}
        self.win.bridge.submit(fg_save_coro(self.account["user_id"], data, self._kind))

    def _sync_buttons(self):
        run = self._running
        has_game = 0 <= self._game_row() < len(self._results)
        qr = self.queue.currentRow()
        self.add_btn.setEnabled(not run and has_game)
        self.up_btn.setEnabled(not run and qr > 0)
        self.dn_btn.setEnabled(not run and 0 <= qr < len(self.items) - 1)
        self.rm_btn.setEnabled(not run and qr >= 0)
        self.clr_btn.setEnabled(not run and bool(self.items))
        self.loop_btn.setEnabled(not run)
        self.mode_btn.setEnabled(not run)
        self.start_btn.setEnabled(not run and bool(self.items))
        self.stop_btn.setEnabled(run)
        self.sync_btn.setEnabled(not self._syncing and not run)
        self.queue.setEditTriggers(QAbstractItemView.NoEditTriggers if run else
                                   QAbstractItemView.DoubleClicked | QAbstractItemView.EditKeyPressed)

    # ───────── run ─────────
    def _set_idle_chip(self):
        if self._running:
            return
        self.state.set(t("fg_idle"), "info", "gamepad")

    def _start(self):
        if self._running or not self.items:
            return
        if any(not it["mins"] for it in self.items[:-1]):
            self.win.toast.show_msg(t("fg_open_last"), "warn", 4200)
            return
        playlist = [{"app_id": it["app_id"], "name": it["name"], "secs": it["mins"] * 60}
                    for it in self.items]
        loop = self.loop_btn.isChecked() and bool(self.items[-1]["mins"])
        self._stop = stop = threading.Event()
        self._running = True
        self._cur = -1
        self.state.set(t("fg_preparing"), "info", "clock")
        self.bar.set_fraction(0, 200)
        self._sync_buttons()
        ev = self._ev
        if self.is_xbox:
            coro = fgps_run_coro(self.account["user_id"], playlist, loop, lambda d: ev.event.emit(d),
                                 stop.is_set, "xbox")
        elif self.is_ps:
            coro = fgps_run_coro(self.account["user_id"], playlist, loop, lambda d: ev.event.emit(d),
                                 stop.is_set, "ps4" if self.mode_btn.isChecked() else "ps5")
        else:
            coro = fg_run_coro(playlist, loop, lambda d: ev.event.emit(d), stop.is_set,
                               self.mode_btn.isChecked())
        self.win.bridge.submit(coro, self._run_done)

    def _halt(self):
        self._stop.set()
        self.stop_btn.setEnabled(False)
        self.state.set(t("fg_stopping"), "warn", "clock")

    def _run_done(self, res, exc):
        self._running = False
        self._cur = -1
        self._mark_current()
        self.now_lbl.setText(t("fg_nothing"))
        self.time_lbl.setText("")
        self.bar.set_fraction(0, 300)
        self._sync_buttons()
        if exc:
            sfx.play("error")
            self.state.set(t("fg_failed"), "err", "x-circle")
        elif res == "finished":
            sfx.play("run_complete")
            self.state.set(t("fg_finished"), "ok", "check-circle")
            self.win.toast.show_msg(t("fg_finished"), "success", 2800)
        elif res == "error":
            pass
        else:
            sfx.play("run_stopped")
            self._set_idle_chip()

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
        elif k == "game":
            if d["i"] > 0:
                sfx.play("quest_start")
            self._cur = d["i"]
            self.now_lbl.setText(t("fg_playing", name=d["name"]))
            self.state.set(t("fg_running"), "ok", "play")
            self._mark_current()
        elif k == "tick":
            el, dur = d["elapsed"], d.get("dur")
            if dur:
                self.time_lbl.setText(f"{_fmt(el)} / {_fmt(dur)}")
                self.bar.set_fraction(min(1.0, el / dur), 900)
            else:
                self.time_lbl.setText(f"{_fmt(el)}  ·  {INF}")
                self.bar.set_fraction(1.0, 900)
        elif k == "error":
            self.state.set(t("fg_failed"), "err", "x-circle")
            self.win.toast.show_msg(t(d.get("key") or "err_unknown"), "error", 4200)
