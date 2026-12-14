from PySide6.QtCore import (QAbstractAnimation, QEasingCurve, QPointF, QRectF, QTimer, QVariantAnimation, Qt, Signal)
from PySide6.QtGui import (QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen)
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QScrollArea, QStackedWidget, QVBoxLayout,
                               QWidget)
from ui.effects import reveal, settle
from ui.i18n import t
from ui.pages.about import AboutPage
from ui.pages.account_status import AccountStatusPage
from ui.pages.dashboard import DashboardPage
from ui.pages.fakegame import FakeGamePage
from ui.pages.hypesquad import HypeSquadPage
from ui.pages.presencelab import PresenceLabPage
from ui.pages.proxies import ProxiesPage
from ui.pages.quests import QuestsPage
from ui.pages.settings import SettingsPage
from ui.theme import GOLD, mk_btn, mk_label
from ui.widgets import Avatar


class NavGroup(QWidget):
    changed = Signal(int)

    def __init__(self, items):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        for i, (ic, tx) in enumerate(items):
            b = mk_btn(tx, "nav", icon=ic, size=18)
            b.setCheckable(True)
            self.group.addButton(b, i)
            lay.addWidget(b)
        self._y = 0.0
        self._h = 0.0
        self._first = True
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(420)
        self.anim.setEasingCurve(QEasingCurve.OutBack)
        self.anim.valueChanged.connect(self._move)
        self.group.idToggled.connect(self._toggled)

    def _move(self, v):
        self._y, self._h = float(v.x()), float(v.y())
        self.update()

    def _target(self):
        b = self.group.checkedButton()
        if b is None:
            return None
        g = b.geometry()
        return float(g.y()), float(g.height())

    def _toggled(self, i, on):
        if not on:
            return
        tg = self._target()
        if tg and self.isVisible() and not self._first:
            self.anim.stop()
            self.anim.setStartValue(QPointF(self._y, self._h))
            self.anim.setEndValue(QPointF(tg[0], tg[1]))
            self.anim.start()
        elif tg:
            self._y, self._h = tg
            self.update()
        self.changed.emit(i)

    def set_current(self, i):
        self.group.button(i).setChecked(True)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        tg = self._target()
        if tg and self.anim.state() != QAbstractAnimation.Running:
            self._y, self._h = tg
        self._first = False

    def showEvent(self, e):
        super().showEvent(e)
        QTimer.singleShot(0, self, self._snap)

    def _snap(self):
        tg = self._target()
        if tg:
            self._y, self._h = tg
            self.update()
        self._first = False

    def paintEvent(self, _e):
        if self._h <= 0:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(0.5, self._y + 0.5, self.width() - 1, self._h - 1)
        path = QPainterPath()
        path.addRoundedRect(r, 12, 12)
        rtl = self.layoutDirection() == Qt.RightToLeft
        g = QLinearGradient(r.right() if rtl else r.left(), 0, r.left() if rtl else r.right(), 0)
        g.setColorAt(0.0, QColor(246, 183, 60, 92))
        g.setColorAt(0.6, QColor(255, 122, 168, 34))
        g.setColorAt(1.0, QColor(56, 214, 240, 22))
        p.fillPath(path, QBrush(g))
        p.setPen(QPen(QColor(246, 183, 60, 150), 1))
        p.drawPath(path)
        bar_h = r.height() * 0.5
        bx = r.right() - 3.5 if rtl else r.left() + 0.5
        bar = QRectF(bx, r.center().y() - bar_h / 2, 3, bar_h)
        bp = QPainterPath()
        bp.addRoundedRect(bar, 1.5, 1.5)
        p.fillPath(bp, QColor(GOLD))


PREBUILD = True
PREBUILD_FIRST_MS = 1300
PREBUILD_GAP_MS = 350


class AccountShell(QWidget):
    switchRequested = Signal()
    exitRequested = Signal()
    languageChanged = Signal()

    def __init__(self, win, account, page=0):
        super().__init__()
        self.win = win
        self.account = account
        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 2, 20, 20)
        lay.setSpacing(16)

        from ui.widgets import GlassFrame
        self.side = side = GlassFrame(win.aurora)
        side.setObjectName("sidebar")
        side.setFixedWidth(222)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(14, 22, 14, 14)
        sl.setSpacing(5)
        self.avatar = Avatar(account["username"], 62, account.get("avatar_path"))
        sl.addWidget(self.avatar, 0, Qt.AlignHCenter)
        sl.addSpacing(6)
        nm = mk_label(account["username"], "sideName")
        nm.setAlignment(Qt.AlignCenter)
        sl.addWidget(nm)
        uid = mk_label(str(account["user_id"]), "mono")
        uid.setAlignment(Qt.AlignCenter)
        sl.addWidget(uid)
        sl.addSpacing(12)
        line = QFrame()
        line.setObjectName("hline")
        sl.addWidget(line)
        sl.addSpacing(8)

        self.nav = NavGroup([("grid", t("nav_dashboard")), ("target", t("nav_quests")),
                             ("sparkles", t("nav_hype")),
                             ("monitor", t("nav_fake")),
                             ("gamepad", t("nav_fake_ps")),
                             ("shield", t("menu_proxies")), ("sliders", t("nav_settings")),
                             ("user", t("nav_about")),
                             ("activity", t("nav_status")),
                             ("gamepad", t("nav_fake_xbox")),
                             ("bolt", t("nav_lab"))])
        # page index 8, but shown right under the dashboard
        self.nav.layout().insertWidget(1, self.nav.group.button(8))
        # page index 9 (Xbox), shown right under PlayStation
        self.nav.layout().insertWidget(6, self.nav.group.button(9))
        # page index 10 (Presence Lab), shown right under Xbox
        self.nav.layout().insertWidget(7, self.nav.group.button(10))
        nav_scroll = QScrollArea()
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setFrameShape(QFrame.NoFrame)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        nav_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        nav_scroll.viewport().setAutoFillBackground(False)
        nav_scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QScrollBar:vertical { background: transparent; width: 4px; margin: 0; }"
            "QScrollBar::handle:vertical { background: rgba(255,255,255,0.18); border-radius: 2px; min-height: 24px; }"
            "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }"
            "QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }")
        nav_scroll.setWidget(self.nav)
        sl.addWidget(nav_scroll, 1)
        sl.addSpacing(8)
        sl.addWidget(mk_btn(t("menu_switch"), "ghost", self.switchRequested.emit, icon="swap"))
        sl.addWidget(mk_btn(t("menu_exit"), "ghostDanger", self.exitRequested.emit, icon="logout"))
        lay.addWidget(side)

        self.pages = QStackedWidget()
        self.dash = self.quests = self.hype = self.fake = self.fake_ps = self.fake_xbox = self.lab = self.proxies = self.settings = self.about = None
        self._built = [False] * 11
        self._placeholders = []
        for _ in range(11):
            ph = QWidget()
            self._placeholders.append(ph)
            self.pages.addWidget(ph)
        lay.addWidget(self.pages, 1)

        self._ready = False
        self.nav.changed.connect(self._go)
        self._ensure(page)
        self.pages.setCurrentIndex(page)
        self.nav.set_current(page)
        self._ready = True
        if PREBUILD:
            QTimer.singleShot(PREBUILD_FIRST_MS, self, self._prebuild_next)

    def _make(self, i):
        a, w = self.account, self.win
        if i == 0:
            self.dash = DashboardPage(a, w)
            self.dash.profileChanged.connect(self._profile_changed)
            return self.dash
        if i == 1:
            self.quests = QuestsPage(a, w)
            self.quests.statsChanged.connect(self._stats_changed)
            return self.quests
        if i == 2:
            self.hype = HypeSquadPage(a, w)
            return self.hype
        if i == 3:
            self.fake = FakeGamePage(a, w, "pc")
            return self.fake
        if i == 4:
            self.fake_ps = FakeGamePage(a, w, "ps")
            return self.fake_ps
        if i == 5:
            self.proxies = ProxiesPage(w, a)
            return self.proxies
        if i == 6:
            self.settings = SettingsPage(w)
            self.settings.languageChanged.connect(self.languageChanged)
            return self.settings
        if i == 8:
            return AccountStatusPage(a, w)
        if i == 9:
            self.fake_xbox = FakeGamePage(a, w, "xbox")
            return self.fake_xbox
        if i == 10:
            self.lab = PresenceLabPage(a, w)
            return self.lab
        self.about = AboutPage(w)
        return self.about

    def _ensure(self, i):
        if self._built[i]:
            return
        pg = self._make(i)
        self._built[i] = True
        ph = self._placeholders[i]
        self.pages.removeWidget(ph)
        ph.deleteLater()
        self.pages.insertWidget(i, pg)

    def _prebuild_next(self):
        for i in range(11):
            if not self._built[i]:
                self._ensure(i)
                QTimer.singleShot(PREBUILD_GAP_MS, self, self._prebuild_next)
                return

    def _stats_changed(self):
        if self.dash is not None:
            self.dash.refresh()

    def _profile_changed(self, info):
        self.avatar.set_image(info.get("avatar_path"))

    def play_in(self):
        reveal(self.side, 0, 480, dy=0)
        cur = self.pages.currentWidget()
        if hasattr(cur, "play_in"):
            cur.play_in()

    def open_settings(self):
        self.nav.set_current(6)
        self._go(6)
        QTimer.singleShot(450, lambda: self.settings.scroll.ensureWidgetVisible(self.settings.safe_panel))

    def _go(self, i):
        prev = self.pages.currentWidget()
        if self._ready and prev is not None:
            settle(prev)                     # finish the outgoing page's animations before leaving it
        self._ensure(i)
        self.pages.setCurrentIndex(i)
        if i == 5 and self._ready:
            self.proxies.reload_view()
        if self._ready:
            cur = self.pages.currentWidget()
            if hasattr(cur, "play_in"):
                cur.play_in()
