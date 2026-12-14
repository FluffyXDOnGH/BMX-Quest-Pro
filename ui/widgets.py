import math
import random
import os
from PySide6.QtCore import (Signal, QEasingCurve, QParallelAnimationGroup, QPoint, QPointF, QPropertyAnimation, QRectF, QSize, QTimer, QVariantAnimation, Qt)
from PySide6.QtGui import (QImage, QBrush, QColor, QConicalGradient, QCursor, QFont, QFontMetrics, QLinearGradient, QMovie, QPainter, QPainterPath, QPen, QPixmap, QRadialGradient)
from PySide6.QtWidgets import (QAbstractButton, QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget)
from ui import icons
from ui.clock import ticker
from ui.sfx import sfx
from ui.theme import BRAND_FONT, CYAN, GOLD, GREEN, PINK, RED, TONE_COL, VIOLET, YELLOW, mk_label, repolish


class Chip(QFrame):

    def __init__(self, text="", tone="", icon=None):
        super().__init__()
        self.setObjectName("chip")
        self.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(9, 4, 10, 4)
        lay.setSpacing(6)
        self.ic = icons.IconLabel(icon or "info", TONE_COL.get(tone, TONE_COL[""]), 13)
        self.tx = QLabel(text)
        self.tx.setObjectName("chipText")
        lay.addWidget(self.ic)
        lay.addWidget(self.tx)
        self.ic.setVisible(bool(icon))
        self.set(tone=tone)

    def set(self, text=None, tone=None, icon=None):
        if text is not None:
            self.tx.setText(text)
        if tone is not None:
            self._tone = tone
            for w in (self, self.tx):
                w.setProperty("tone", tone)
                repolish(w)
            self.ic.set_icon(color=TONE_COL.get(tone, TONE_COL[""]))
        if icon is not None:
            self.ic.set_icon(icon)
            self.ic.setVisible(True)


class IconBadge(QFrame):
    def __init__(self, icon, color=GOLD, box=32, size=16):
        super().__init__()
        self.setObjectName("iconBadge")
        self.setFixedSize(box, box)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.ic = icons.IconLabel(icon, color, size)
        lay.addWidget(self.ic, 0, Qt.AlignCenter)


def section_title(icon, text, color=GOLD):
    w = QWidget()
    lay = QHBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(8)
    lay.addWidget(icons.IconLabel(icon, color, 14))
    lay.addWidget(mk_label(text.upper(), "h3"))
    lay.addStretch()
    return w


def page_header(title, subtitle=None, right=None):
    w = QWidget()
    lay = QHBoxLayout(w)
    lay.setContentsMargins(2, 0, 2, 0)
    lay.setSpacing(12)
    bar = QFrame()
    bar.setObjectName("accentBar")
    bar.setFixedHeight(34 if subtitle else 24)
    lay.addWidget(bar, 0, Qt.AlignVCenter)
    col = QVBoxLayout()
    col.setSpacing(0)
    col.addWidget(mk_label(title, "h1"))
    if subtitle:
        col.addWidget(mk_label(subtitle, "muted"))
    lay.addLayout(col)
    lay.addStretch()
    if right is not None:
        for r in (right if isinstance(right, (list, tuple)) else [right]):
            lay.addWidget(r)
    return w


class StatusLine(QWidget):
    _ICO = {"err": "x-circle", "info": "clock", "ok": "check-circle", "warn": "alert", "": "info"}

    def __init__(self):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        self.ic = icons.IconLabel("info", CYAN, 15)
        self.tx = mk_label("", "muted", wrap=True)
        lay.addWidget(self.ic, 0, Qt.AlignTop)
        lay.addWidget(self.tx, 1)
        self.ic.hide()

    def set(self, text, tone=""):
        col = TONE_COL.get(tone, TONE_COL[""])
        self.tx.setText(text)
        self.tx.setStyleSheet(f"color:{col};")
        self.ic.set_icon(self._ICO.get(tone, "info"), col)
        self.ic.setVisible(bool(text))


class SpotFrame(QFrame):
    def __init__(self, color=GOLD, strength=1.0, radius=16, clickable=False, hover=True):
        super().__init__()
        self._hover_on = hover
        self._col = QColor(color)
        self._str = strength
        self._rad = radius
        self._click = clickable
        self._h = self._tgt = 0.0
        self._pr = self._pt = 0.0
        self._pos = QPointF()
        self._want = QPointF()
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)

    def _kick(self):
        if not self._timer.isActive():
            self._timer.start()

    def enterEvent(self, e):
        if not self._hover_on:
            super().enterEvent(e)
            return
        self._tgt = 1.0
        if self._h < 0.02:
            self._pos = QPointF(self.mapFromGlobal(QCursor.pos()))
        self._kick()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._tgt = 0.0
        self._kick()
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        if self._click and e.button() == Qt.LeftButton:
            self._pt = 1.0
            self._kick()
            sfx.play("click")
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._pt = 0.0
        self._kick()
        super().mouseReleaseEvent(e)

    def _tick(self):
        if self._tgt > 0:
            self._want = QPointF(self.mapFromGlobal(QCursor.pos()))
        self._pos += (self._want - self._pos) * 0.30
        self._h += (self._tgt - self._h) * 0.16
        self._pr += (self._pt - self._pr) * 0.30
        if self._tgt == 0 and self._pt == 0 and self._h < 0.01 and self._pr < 0.01:
            self._h = self._pr = 0.0
            self._timer.stop()
        self.update()

    def paintEvent(self, e):
        super().paintEvent(e)
        if self._h <= 0.005 and self._pr <= 0.005:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(r, self._rad, self._rad)
        p.setClipPath(path)
        if self._h > 0.005:
            g = QRadialGradient(self._pos, max(self.width(), self.height()) * 0.62)
            c1 = QColor(self._col)
            c1.setAlpha(int(52 * self._h * self._str))
            c2 = QColor(self._col)
            c2.setAlpha(0)
            g.setColorAt(0, c1)
            g.setColorAt(1, c2)
            p.fillPath(path, QBrush(g))
        if self._pr > 0.005:
            p.fillPath(path, QColor(0, 0, 0, int(55 * self._pr)))
        p.setClipping(False)
        if self._h > 0.005:
            c = QColor(self._col)
            c.setAlpha(int(140 * self._h * min(1.0, self._str + 0.2)))
            p.setPen(QPen(c, 1.2))
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)


def _blur_pixmap(pm: QPixmap, strength: int = 14) -> QPixmap:
    dpr = pm.devicePixelRatio()
    img = pm.toImage()
    w, h = img.width(), img.height()
    tw, th = max(2, w // strength), max(2, h // strength)
    small = img
    while small.width() > tw * 2 and small.height() > th * 2:
        small = small.scaled(max(tw, small.width() // 2), max(th, small.height() // 2),
                             Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    small = small.scaled(tw, th, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    big = small
    while big.width() * 2 < w and big.height() * 2 < h:
        big = big.scaled(big.width() * 2, big.height() * 2, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    big = big.scaled(w, h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    out = QPixmap.fromImage(big)
    out.setDevicePixelRatio(dpr)
    return out


class GlassFrame(QFrame):

    RADIUS = 18

    def __init__(self, aurora: "AuroraShell", radius: int | None = None):
        super().__init__()
        self._aurora = aurora
        self._r = radius or self.RADIUS
        self._blur = None
        self._blur_key = None
        aurora.rebuilt.connect(self.update)

    def _blurred(self):
        pm = self._aurora._pm
        if pm is None:
            return None
        key = pm.cacheKey()
        if key != self._blur_key:
            self._blur = _blur_pixmap(pm)
            self._blur_key = key
        return self._blur

    def paintEvent(self, e):
        bl = self._blurred()
        if bl is not None:
            dpr = bl.devicePixelRatio()
            top_left = self._aurora.mapFromGlobal(self.mapToGlobal(self.rect().topLeft()))
            src = QRectF(top_left.x() * dpr, top_left.y() * dpr, self.width() * dpr, self.height() * dpr)
            p = QPainter(self)
            p.setRenderHint(QPainter.Antialiasing)
            path = QPainterPath()
            path.addRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), self._r, self._r)
            p.setClipPath(path)
            p.drawPixmap(QRectF(self.rect()), bl, src)
            p.end()
        super().paintEvent(e)


BACKGROUNDS = ("twilight", "royal", "abyss", "emerald", "dusk", "obsidian")
DEFAULT_BG = "twilight"


class BgCard(QAbstractButton):
    """Background preview card: thumbnail with the same dim overlay as the app, title, check badge."""

    def __init__(self, bg_id: str, title: str):
        super().__init__()
        self.bg_id, self._title = bg_id, title
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(118)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._pm = None
        self._hover = False
        from core.asset_pack import load_asset
        data = load_asset(f"bg/{bg_id}_thumb.jpg")
        if data:
            pm = QPixmap()
            if pm.loadFromData(data):
                self._pm = pm

    def sizeHint(self):
        return QSize(190, 118)

    def enterEvent(self, e):
        self._hover = True
        self.update()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._hover = False
        self.update()
        super().leaveEvent(e)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        clip = QPainterPath()
        clip.addRoundedRect(r, 14, 14)
        p.setClipPath(clip)
        if self._pm is not None:
            sc = self._pm.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            src = QRectF((sc.width() - self.width()) / 2, (sc.height() - self.height()) / 2,
                         self.width(), self.height()).adjusted(1.5, 1.5, -1.5, -1.5)
            p.drawPixmap(r, sc, src)
            p.fillRect(r, QColor(5, 6, 14, 105))
        else:
            p.fillRect(r, QColor("#10142A"))
        shade = QLinearGradient(0, r.top(), 0, r.bottom())
        shade.setColorAt(0.45, QColor(0, 0, 0, 0))
        shade.setColorAt(1.0, QColor(0, 0, 0, 150))
        p.fillRect(r, QBrush(shade))
        p.setClipping(False)
        f = QFont(self.font())
        f.setPixelSize(14)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor("#FFFFFF"))
        p.drawText(QRectF(14, self.height() - 34, self.width() - 28, 24), Qt.AlignVCenter | Qt.AlignLeft, self._title)
        on = self.isChecked()
        pen = QPen(QColor(246, 183, 60) if on else QColor(56, 214, 240, 190) if self._hover
                   else QColor(255, 255, 255, 40), 2.2 if on or self._hover else 1.2)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(r, 14, 14)
        if on:
            p.setBrush(QColor(246, 183, 60))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QRectF(self.width() - 34, 10, 24, 24))
            p.drawPixmap(QPointF(self.width() - 31, 13), icons.pixmap("check", "#1B1300", 18, 2.0, 2.4))
        p.end()


def mk_panel(color=CYAN, strength=0.32, radius=16, hover=False):
    f = SpotFrame(color, strength, radius, hover=hover)
    f.setObjectName("panel")
    return f


class AuroraShell(QWidget):
    """Window background: painted once into a QPixmap and rebuilt only when the size changes."""
    rebuilt = Signal()

    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self._pm = None
        self._key = None
        self._bg_id = "twilight"
        self._bg = self._load_bg(self._bg_id)
        self._rebuild_t = QTimer(self)
        self._rebuild_t.setSingleShot(True)
        self._rebuild_t.setInterval(110)
        self._rebuild_t.timeout.connect(self._rebuild)
        rnd = random.Random(7)
        self._parts = [(rnd.random(), rnd.random(), rnd.uniform(0.7, 2.0), rnd.randint(18, 60))
                       for _ in range(34)]

    @staticmethod
    def _load_bg(bg_id: str = "twilight"):
        """Background image from the encrypted assets.dat (bg/<id>.jpg, background.jpg as fallback)."""
        from core.asset_pack import load_asset
        names = (f"bg/{bg_id}.jpg", "background.jpg", "background.png", "background.jpeg")
        for name in names:
            data = load_asset(name)
            if data:
                pm = QPixmap()
                if pm.loadFromData(data) and not pm.isNull():
                    return pm
        return None

    def set_background(self, bg_id: str):
        if bg_id == self._bg_id:
            return
        pm = self._load_bg(bg_id)
        if pm is None:
            return
        self._bg_id, self._bg = bg_id, pm
        self._rebuild()

    def _rebuild(self):
        w, h, dpr = self.width(), self.height(), self.devicePixelRatioF()
        self._pm = self._build(w, h, dpr)
        self._key = (w, h, round(dpr, 2))
        self.update()
        self.rebuilt.emit()

    def _build(self, w, h, dpr):
        pm = QPixmap(max(1, int(w * dpr)), max(1, int(h * dpr)))
        pm.setDevicePixelRatio(dpr)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(0, 0, w, h)
        bg = QLinearGradient(0, 0, 0, h)
        bg.setColorAt(0, QColor("#0C0D1B"))
        bg.setColorAt(1, QColor("#06070E"))
        p.fillRect(r, bg)
        if self._bg is not None:
            tw, th = max(1, int(w * dpr)), max(1, int(h * dpr))
            sc = self._bg.scaled(tw, th, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            sx, sy = (sc.width() - tw) // 2, (sc.height() - th) // 2
            p.drawPixmap(r, sc, QRectF(sx, sy, tw, th))
            p.fillRect(r, QColor(5, 6, 14, 105))
        blobs = () if self._bg is not None else ((0.12, 0.10, GOLD, 0.55), (0.92, 0.18, VIOLET, 0.60),
                 (0.70, 0.95, CYAN, 0.55), (0.05, 0.90, PINK, 0.45))
        for bx, by, col, rad in blobs:
            g = QRadialGradient(QPointF(bx * w, by * h), rad * max(w, h))
            c1 = QColor(col)
            c1.setAlpha(56)
            c2 = QColor(col)
            c2.setAlpha(0)
            g.setColorAt(0, c1)
            g.setColorAt(1, c2)
            p.fillRect(r, QBrush(g))
        p.setPen(Qt.NoPen)
        for x, y, sz, a in (() if self._bg is not None else self._parts):
            p.setBrush(QColor(255, 255, 255, a))
            p.drawEllipse(QPointF(x * w, y * h), sz, sz)
        vig = QRadialGradient(QPointF(w / 2, h / 2), max(w, h) * 0.75)
        vig.setColorAt(0.55, QColor(0, 0, 0, 0))
        vig.setColorAt(1.0, QColor(0, 0, 0, 120))
        p.fillRect(r, QBrush(vig))
        p.end()
        return pm

    def paintEvent(self, _e):
        w, h = self.width(), self.height()
        dpr = self.devicePixelRatioF()
        key = (w, h, round(dpr, 2))
        if self._pm is None:
            self._pm = self._build(w, h, dpr)
            self._key = key
        elif key != self._key:
            self._rebuild_t.start()
        p = QPainter(self)
        p.drawPixmap(QRectF(0, 0, w, h), self._pm, QRectF(self._pm.rect()))
        p.setRenderHint(QPainter.Antialiasing)
        edge = QLinearGradient(0, 0, w, h)
        edge.setColorAt(0, QColor(246, 183, 60, 90))
        edge.setColorAt(0.5, QColor(255, 255, 255, 25))
        edge.setColorAt(1, QColor(56, 214, 240, 90))
        p.setPen(QPen(QBrush(edge), 1.2))
        p.setBrush(Qt.NoBrush)
        p.drawRect(QRectF(0.6, 0.6, w - 1.2, h - 1.2))


class GradientLabel(QLabel):
    def __init__(self, text, size=26, c1=GOLD, c2=CYAN, brand=False):
        super().__init__(text)
        f = QFont()
        if brand and BRAND_FONT["family"]:
            f.setFamily(BRAND_FONT["family"])
            f.setWeight(QFont.Normal)
        else:
            f.setWeight(QFont.Black)
        f.setPixelSize(size)
        f.setLetterSpacing(QFont.AbsoluteSpacing, 2)
        self._f = f
        fm = QFontMetrics(f)
        self.c1, self.c2 = c1, c2
        self.setMinimumWidth(fm.horizontalAdvance(text) + 14)
        self.setMinimumHeight(fm.height() + 4)
        self.setLayoutDirection(Qt.LeftToRight)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        g = QLinearGradient(0, 0, self.width(), 0)
        g.setColorAt(0, QColor(self.c1))
        g.setColorAt(1, QColor(self.c2))
        p.setPen(QPen(QBrush(g), 1))
        p.setFont(self._f)
        p.drawText(self.rect(), Qt.AlignVCenter | Qt.AlignLeft, self.text())


class Logo(QWidget):

    def __init__(self, size=34):
        super().__init__()
        self.setFixedSize(size, size)
        self._a = 0.0
        ticker().add(self)

    def advance(self, dt):
        self._a = (self._a + 50.0 * dt) % 360
        return True

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s = self.width()
        c = QPointF(s / 2, s / 2)
        rad = s / 2 - 3
        path = QPainterPath()
        for i in range(6):
            ang = math.radians(60 * i - 90)
            pt = QPointF(c.x() + rad * math.cos(ang), c.y() + rad * math.sin(ang))
            path.moveTo(pt) if i == 0 else path.lineTo(pt)
        path.closeSubpath()
        fill = QRadialGradient(c, rad)
        fill.setColorAt(0, QColor(40, 36, 70, 230))
        fill.setColorAt(1, QColor(12, 13, 27, 230))
        p.fillPath(path, QBrush(fill))
        cg = QConicalGradient(c, -self._a)
        cg.setColorAt(0.0, QColor(GOLD))
        cg.setColorAt(0.35, QColor(PINK))
        cg.setColorAt(0.7, QColor(CYAN))
        cg.setColorAt(1.0, QColor(GOLD))
        pen = QPen(QBrush(cg), 2.2)
        pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        p.drawPath(path)
        ic = icons.pixmap("bolt", "#FFFFFF", int(s * 0.46), 2.0)
        n = int(s * 0.46)
        p.drawPixmap(int((s - n) / 2), int((s - n) / 2), ic)


class Avatar(QWidget):

    def __init__(self, name, size=48, image_path=None):
        super().__init__()
        self.name = (name or "?")[:1].upper()
        self.setFixedSize(size, size)
        self._a = random.random() * 360
        self._spd = 1.0
        self._spd_tgt = 1.0
        self._movie = None
        self._pix = None
        self._img_op = 0.0
        self._img_anim = None
        self._path = None
        self.setAttribute(Qt.WA_Hover, True)
        ticker().add(self)
        self.set_image(image_path)

    def _inner_rect(self):
        s = self.width()
        return QRectF(1.5, 1.5, s - 3, s - 3).adjusted(2.5, 2.5, -2.5, -2.5)

    def _clear_image(self):
        if self._movie is not None:
            try:
                self._movie.stop()
                self._movie.frameChanged.disconnect(self._on_frame)
            except (RuntimeError, TypeError):
                pass
            self._movie.deleteLater()
            self._movie = None
        self._pix = None
        self._path = None

    def set_image(self, path):
        path = str(path) if path else None
        if path == self._path and (self._pix is not None or self._movie is not None):
            return
        self._clear_image()
        if not path or not os.path.isfile(path):
            self.update()
            return
        self._path = path
        if path.lower().endswith(".gif"):
            mv = QMovie(path)
            if mv.isValid() and mv.frameCount() != 1:
                mv.setCacheMode(QMovie.CacheNone)
                mv.frameChanged.connect(self._on_frame)
                self._movie = mv
                if self.isVisible():
                    mv.start()
                else:
                    mv.jumpToFrame(0)
                self._fade_in()
                return
        pm = QPixmap(path)
        if pm.isNull():
            self._path = None
            self.update()
            return
        self._pix = self._round_pixmap(pm)
        self._fade_in()

    def _round_pixmap(self, src):
        dpr = self.devicePixelRatioF()
        d = max(1, int(round(self._inner_rect().width() * dpr)))
        sc = src.scaled(d, d, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        out = QPixmap(d, d)
        out.fill(Qt.transparent)
        p = QPainter(out)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        clip = QPainterPath()
        clip.addEllipse(QRectF(0, 0, d, d))
        p.setClipPath(clip)
        p.drawPixmap((d - sc.width()) // 2, (d - sc.height()) // 2, sc)
        p.end()
        out.setDevicePixelRatio(dpr)
        return out

    def _fade_in(self):
        self._img_op = 0.0
        old, self._img_anim = self._img_anim, None
        if old is not None:
            try:
                old.stop()
            except RuntimeError:
                pass
        a = QVariantAnimation(self)
        a.setDuration(420)
        a.setStartValue(0.0)
        a.setEndValue(1.0)
        a.setEasingCurve(QEasingCurve.OutCubic)
        a.valueChanged.connect(self._set_op)
        a.finished.connect(self._fade_done)
        a.start(QVariantAnimation.DeleteWhenStopped)
        self._img_anim = a

    def _fade_done(self):
        self._img_anim = None

    def _set_op(self, v):
        self._img_op = float(v)
        self.update()

    def _on_frame(self, _n):
        if self.isVisible():
            self.update()

    def has_image(self):
        return self._pix is not None or self._movie is not None

    def showEvent(self, e):
        super().showEvent(e)
        if self._movie is not None:
            self._movie.setPaused(False) if self._movie.state() == QMovie.Paused else self._movie.start()

    def hideEvent(self, e):
        super().hideEvent(e)
        if self._movie is not None and self._movie.state() == QMovie.Running:
            self._movie.setPaused(True)

    def enterEvent(self, e):
        self._spd_tgt = 4.0
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._spd_tgt = 1.0
        super().leaveEvent(e)

    def advance(self, dt):
        self._spd += (self._spd_tgt - self._spd) * min(1.0, dt * 8.0)
        self._a = (self._a + 40.0 * self._spd * dt) % 360
        return True

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        s = self.width()
        outer = QRectF(1.5, 1.5, s - 3, s - 3)
        ring = QConicalGradient(outer.center(), -self._a)
        ring.setColorAt(0.0, QColor(GOLD))
        ring.setColorAt(0.33, QColor(PINK))
        ring.setColorAt(0.66, QColor(CYAN))
        ring.setColorAt(1.0, QColor(GOLD))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(ring))
        p.drawEllipse(outer)
        inner = self._inner_rect()
        fill = QRadialGradient(inner.center(), inner.width() / 1.6)
        fill.setColorAt(0, QColor("#232649"))
        fill.setColorAt(1, QColor("#0D0F22"))
        p.setBrush(QBrush(fill))
        p.drawEllipse(inner)

        if self._img_op < 0.999 or not self.has_image():
            f = QFont()
            f.setPixelSize(int(s * 0.40))
            f.setWeight(QFont.Black)
            p.setFont(f)
            p.setPen(QColor("#FFFFFF"))
            if self.has_image():
                p.setOpacity(1.0 - self._img_op)
            p.drawText(self.rect(), Qt.AlignCenter, self.name)
            p.setOpacity(1.0)

        if self.has_image():
            p.setOpacity(self._img_op)
            if self._pix is not None:
                p.drawPixmap(inner.topLeft(), self._pix)
            else:
                frame = self._movie.currentPixmap()
                if not frame.isNull():
                    clip = QPainterPath()
                    clip.addEllipse(inner)
                    p.setClipPath(clip)
                    sc = frame.scaled(int(inner.width() * self.devicePixelRatioF()),
                                      int(inner.height() * self.devicePixelRatioF()),
                                      Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                    sc.setDevicePixelRatio(self.devicePixelRatioF())
                    w, h = sc.width() / self.devicePixelRatioF(), sc.height() / self.devicePixelRatioF()
                    p.drawPixmap(QPointF(inner.center().x() - w / 2, inner.center().y() - h / 2), sc)
                    p.setClipping(False)
            p.setOpacity(1.0)


class PulseDot(QWidget):

    def __init__(self, color=GREEN, size=14):
        super().__init__()
        self.setFixedSize(size, size)
        self._col = QColor(color)
        self._on = False
        self._t = 0.0
        ticker().add(self)

    def set_state(self, on, color=None):
        self._on = on
        if color:
            self._col = QColor(color)
        self.update()

    def advance(self, dt):
        if not self._on:
            return False
        self._t = (self._t + 0.85 * dt) % 1.0
        return True

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        c = QPointF(self.width() / 2, self.height() / 2)
        core = self.width() * 0.22
        if self._on:
            ring = QColor(self._col)
            ring.setAlpha(int(150 * (1 - self._t)))
            p.setPen(QPen(ring, 1.6))
            p.setBrush(Qt.NoBrush)
            rr = core + (self.width() / 2 - core - 1) * self._t
            p.drawEllipse(c, rr, rr)
            col = QColor(self._col)
        else:
            col = QColor(110, 122, 148)
        p.setPen(Qt.NoPen)
        p.setBrush(col)
        p.drawEllipse(c, core, core)


class RingStat(QWidget):

    def __init__(self, icon, label, c1, c2):
        super().__init__()
        self.icon, self.label, self.c1, self.c2 = icon, label, c1, c2
        self.setMinimumSize(150, 176)
        self._val = 0.0
        self.done = self.total = 0
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(1200)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(self._set)

    def _set(self, v):
        self._val = float(v)
        self.update()

    def set_data(self, done, total):
        self.done, self.total = done, total
        tgt = (done / total) if total else 0.0
        self.anim.stop()
        self.anim.setStartValue(self._val)
        self.anim.setEndValue(float(min(1.0, tgt)))
        self.anim.start()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setLayoutDirection(Qt.LeftToRight)
        w, h = self.width(), self.height()
        side = min(w - 20, h - 48, 184)
        content_h = side + 8 + 20
        top = max(4.0, (h - content_h) / 2)
        rect = QRectF((w - side) / 2, top, side, side).adjusted(10, 10, -10, -10)

        track = QPen(QColor(255, 255, 255, 20), 10)
        track.setCapStyle(Qt.RoundCap)
        p.setPen(track)
        p.drawArc(rect, 0, 360 * 16)

        if self._val > 0.002:
            span = -int(self._val * 360 * 16)
            soft = QColor(self.c1)
            soft.setAlpha(42)
            sp = QPen(soft, 18)
            sp.setCapStyle(Qt.RoundCap)
            p.setPen(sp)
            p.drawArc(rect, 90 * 16, span)
            g = QLinearGradient(rect.topLeft(), rect.bottomRight())
            g.setColorAt(0, QColor(self.c1))
            g.setColorAt(1, QColor(self.c2))
            pen = QPen(QBrush(g), 10)
            pen.setCapStyle(Qt.RoundCap)
            p.setPen(pen)
            p.drawArc(rect, 90 * 16, span)

        pct = int(round(self._val * 100))
        f = QFont()
        f.setPixelSize(max(14, int(side * 0.20)))
        f.setWeight(QFont.Black)
        p.setFont(f)
        p.setPen(QColor("#FFFFFF"))
        p.drawText(QRectF(rect.left(), rect.center().y() - side * 0.18, rect.width(), side * 0.22),
                   Qt.AlignCenter, f"{pct}%")
        f2 = QFont()
        f2.setPixelSize(13)
        f2.setWeight(QFont.DemiBold)
        p.setFont(f2)
        p.setPen(QColor("#7D8BA5"))
        p.drawText(QRectF(rect.left(), rect.center().y() + side * 0.05, rect.width(), 18),
                   Qt.AlignCenter, f"{self.done} / {self.total}")

        f3 = QFont()
        f3.setPixelSize(15)
        f3.setWeight(QFont.Bold)
        p.setFont(f3)
        tw = p.fontMetrics().horizontalAdvance(self.label)
        total = 16 + 7 + tw
        x0 = (w - total) / 2
        y = top + side + 4
        p.drawPixmap(int(x0), int(y + 2), icons.pixmap(self.icon, self.c1, 16, 2.0))
        p.setPen(QColor("#E8ECF5"))
        p.drawText(QRectF(x0 + 23, y, tw + 6, 20), Qt.AlignVCenter | Qt.AlignLeft, self.label)


class GlowBar(QWidget):
    def __init__(self, h=12, c1=CYAN, c2=VIOLET):
        super().__init__()
        self.setFixedHeight(h)
        self.setLayoutDirection(Qt.LeftToRight)
        self.c1, self.c2 = c1, c2
        self._val = 0.0
        self._ph = 0.0
        self.anim = QVariantAnimation(self)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(self._set)
        ticker().add(self)

    def _set(self, v):
        self._val = float(v)
        self.update()

    def advance(self, dt):
        if not (0 < self._val < 1.0):
            return False
        self._ph = (self._ph + 0.5 * dt) % 1.4
        return True

    def set_fraction(self, f, ms=420):
        f = max(0.0, min(1.0, float(f)))
        self.anim.stop()
        self.anim.setDuration(ms)
        self.anim.setStartValue(self._val)
        self.anim.setEndValue(f)
        self.anim.start()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        rad = r.height() / 2
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 20))
        p.drawRoundedRect(r, rad, rad)
        if self._val <= 0.001:
            return
        fw = max(r.height(), r.width() * self._val)
        fr = QRectF(0, 0, fw, r.height())
        g = QLinearGradient(0, 0, r.width(), 0)
        g.setColorAt(0, QColor(self.c1))
        g.setColorAt(1, QColor(self.c2))
        p.setBrush(QBrush(g))
        p.drawRoundedRect(fr, rad, rad)
        clip = QPainterPath()
        clip.addRoundedRect(fr, rad, rad)
        p.setClipPath(clip)
        sx = (self._ph - 0.2) * fw
        sh = QLinearGradient(sx, 0, sx + fw * 0.25, 0)
        sh.setColorAt(0, QColor(255, 255, 255, 0))
        sh.setColorAt(0.5, QColor(255, 255, 255, 90))
        sh.setColorAt(1, QColor(255, 255, 255, 0))
        p.setBrush(QBrush(sh))
        p.drawRect(fr)


class Toggle(QAbstractButton):
    def __init__(self, checked=True):
        super().__init__()
        self.setCheckable(True)
        self.setChecked(checked)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(44, 24)
        self._x = 1.0 if checked else 0.0
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(240)
        self.anim.setEasingCurve(QEasingCurve.OutBack)
        self.anim.valueChanged.connect(self._set)
        self.toggled.connect(self._go)

    def _set(self, v):
        self._x = float(v)
        self.update()

    def _go(self, on):
        self.anim.stop()
        self.anim.setStartValue(self._x)
        self.anim.setEndValue(1.0 if on else 0.0)
        self.anim.start()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        x = max(0.0, min(1.0, self._x))
        g = QLinearGradient(0, 0, r.width(), 0)
        a = int(40 + 215 * x)
        c1, c2 = QColor(GOLD), QColor(CYAN)
        c1.setAlpha(a)
        c2.setAlpha(a)
        off = QColor(255, 255, 255, 28)
        g.setColorAt(0, c1 if x > 0.01 else off)
        g.setColorAt(1, c2 if x > 0.01 else off)
        if not self.isEnabled():
            p.setOpacity(0.5)
        p.setPen(QPen(QColor(255, 255, 255, 40), 1))
        p.setBrush(QBrush(g))
        p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        d = r.height() - 6
        kx = r.left() + 3 + (r.width() - d - 6) * self._x
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 0, 0, 50))
        p.drawEllipse(QRectF(kx, r.top() + 3.8, d, d))
        p.setBrush(QColor("#FFFFFF"))
        p.drawEllipse(QRectF(kx, r.top() + 3, d, d))


class Toast(QFrame):
    _ICO = {"success": ("check-circle", GREEN), "error": ("x-circle", RED),
            "warn": ("alert", YELLOW), "info": ("info", CYAN)}

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("toast")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 10, 20, 10)
        lay.setSpacing(10)
        self.ic = icons.IconLabel("info", CYAN, 18)
        self.tx = QLabel()
        self.tx.setObjectName("toastText")
        lay.addWidget(self.ic)
        lay.addWidget(self.tx)
        self.hide()
        self._eff = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._eff)
        self._grp = None
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._out)

    def _stop(self):
        if self._grp is not None:
            try:
                self._grp.stop()
            except RuntimeError:
                pass
            self._grp = None

    _SND = {"success": "success", "error": "error", "warn": "warn"}

    def show_msg(self, text, kind="info", ms=2800):
        if kind in ("error", "err"):
            ms = max(ms, 8000)          # long enough to actually read
        self._stop()
        snd = self._SND.get(kind)
        if snd:
            sfx.play(snd)
        self.setProperty("kind", kind)
        repolish(self)
        ico, col = self._ICO.get(kind, self._ICO["info"])
        self.ic.set_icon(ico, col)
        self.tx.setText(text)
        self.setMinimumWidth(260)
        self.adjustSize()
        par = self.parentWidget()
        x = (par.width() - self.width()) // 2
        y = par.height() - self.height() - 44
        self.move(x, y + 18)
        self._eff.setOpacity(0.0)
        self.show()
        self.raise_()
        a1 = QPropertyAnimation(self._eff, b"opacity")
        a1.setDuration(260)
        a1.setStartValue(0.0)
        a1.setEndValue(1.0)
        a2 = QPropertyAnimation(self, b"pos")
        a2.setDuration(380)
        a2.setStartValue(QPoint(x, y + 18))
        a2.setEndValue(QPoint(x, y))
        a2.setEasingCurve(QEasingCurve.OutBack)
        g = QParallelAnimationGroup(self)
        g.addAnimation(a1)
        g.addAnimation(a2)
        self._grp = g
        g.start(QParallelAnimationGroup.DeleteWhenStopped)
        self._timer.start(ms)

    def _out(self):
        self._stop()
        a1 = QPropertyAnimation(self._eff, b"opacity")
        a1.setDuration(380)
        a1.setStartValue(self._eff.opacity())
        a1.setEndValue(0.0)
        a2 = QPropertyAnimation(self, b"pos")
        a2.setDuration(380)
        a2.setStartValue(self.pos())
        a2.setEndValue(QPoint(self.x(), self.y() + 12))
        a2.setEasingCurve(QEasingCurve.InCubic)
        g = QParallelAnimationGroup(self)
        g.addAnimation(a1)
        g.addAnimation(a2)
        g.finished.connect(self.hide)
        self._grp = g
        g.start(QParallelAnimationGroup.DeleteWhenStopped)


class MetricCard(SpotFrame):
    def __init__(self, label, color):
        super().__init__(color, 0.8, 14)
        self.setObjectName("metric")
        self._cur = 0
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 11, 16, 11)
        lay.setSpacing(0)
        self.value = mk_label("0", "metricValue")
        self.value.setStyleSheet(f"color:{color};")
        lay.addWidget(self.value)
        lay.addWidget(mk_label(label.upper(), "metricLabel"))
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(650)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(lambda v: self.value.setText(str(int(round(float(v))))))

    def set(self, v):
        try:
            v = int(v)
        except (TypeError, ValueError):
            self.value.setText(str(v))
            return
        self.anim.stop()
        self.anim.setStartValue(float(self._cur))
        self.anim.setEndValue(float(v))
        self._cur = v
        self.anim.start()
