from __future__ import annotations

from PySide6.QtCore import Qt, QByteArray, QRectF, QSize
from PySide6.QtGui import QIcon, QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QLabel

_P = {
    "phone": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
    "monitor": '<rect x="3" y="4.5" width="18" height="12" rx="2.5"/><path d="M8.5 20h7M12 16.5V20"/>',
    "grid": '<rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/>'
            '<rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.3" fill="{c}"/>',
    "shield": '<path d="M12 3 4.5 6v6c0 4.4 3.1 7.7 7.5 9 4.4-1.3 7.5-4.6 7.5-9V6z"/><path d="m9 12 2.2 2.2L15.3 10"/>',
    "sliders": '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>',
    "hash": '<path d="M5 9h14M5 15h14M10 4 8 20M16 4l-2 16"/>',
    "key": '<circle cx="8" cy="15.5" r="4"/><path d="m11 12.5 9-9M16 7.5l3 3M13.5 10l2 2"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2.5"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "unlock": '<rect x="5" y="11" width="14" height="10" rx="2.5"/><path d="M8 11V8a4 4 0 0 1 7.6-1.7"/>',
    "video": '<rect x="3" y="4.5" width="18" height="15" rx="3.5"/><path d="M10 9.2v5.6l4.6-2.8z" fill="{c}"/>',
    "gamepad": '<rect x="2.5" y="7" width="19" height="11" rx="5.5"/><path d="M8 10.5v4M6 12.5h4"/>'
               '<circle cx="15.5" cy="11.5" r=".9" fill="{c}"/><circle cx="18" cy="13.5" r=".9" fill="{c}"/>',
    "trophy": '<path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M7 6H4v1a3 3 0 0 0 3 3M17 6h3v1a3 3 0 0 1-3 3"/>'
              '<path d="M12 14v4M8.5 21h7M9.5 18h5"/>',
    "refresh": '<path d="M20.5 12a8.5 8.5 0 1 1-2.6-6.1L20.5 8.5"/><path d="M20.5 3.5v5h-5"/>',
    "logout": '<path d="M10 4H6.5A2.5 2.5 0 0 0 4 6.5v11A2.5 2.5 0 0 0 6.5 20H10"/><path d="m15.5 8 4 4-4 4M19.5 12H10"/>',
    "play": '<path d="M7.5 5.2v13.6a.6.6 0 0 0 .9.5l11-6.8a.6.6 0 0 0 0-1L8.4 4.7a.6.6 0 0 0-.9.5z" fill="{c}"/>',
    "pause": '<rect x="6.5" y="5" width="4" height="14" rx="1.2" fill="{c}"/><rect x="13.5" y="5" width="4" height="14" rx="1.2" fill="{c}"/>',
    "stop": '<rect x="6" y="6" width="12" height="12" rx="2.5" fill="{c}"/>',
    "check": '<path d="m5 12.5 4.6 4.6L19 7.5"/>',
    "x": '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
    "minus": '<path d="M6 12h12"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
    "trash": '<path d="M4 7h16M10 11v6M14 11v6"/><path d="m6 7 .9 12a2 2 0 0 0 2 1.9h6.2a2 2 0 0 0 2-1.9L18 7"/><path d="M9 7V4.5h6V7"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "eye-off": '<path d="M9.9 5.2A9.6 9.6 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3.1 3.9M6.3 6.6C3.7 8.4 2 12 2 12s3.6 7 10 7c1.7 0 3.2-.5 4.5-1.2"/>'
               '<path d="M9.9 9.9a3 3 0 0 0 4.2 4.2M4 4l16 16"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c3.2 3 3.2 15 0 18M12 3c-3.2 3-3.2 15 0 18"/>',
    "sparkles": '<path d="M11 3.5l1.9 5.6 5.6 1.9-5.6 1.9L11 18.5l-1.9-5.6L3.5 11l5.6-1.9z"/>'
                '<path d="M19 15l.8 2.2 2.2.8-2.2.8L19 21l-.8-2.2-2.2-.8 2.2-.8z"/>',
    "swap": '<path d="m17 3 4 4-4 4M21 7H8a4 4 0 0 0-4 4M7 21l-4-4 4-4M3 17h13a4 4 0 0 0 4-4"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5.2l3.2 2"/>',
    "skip": '<path d="M5.5 5.5 15 12l-9.5 6.5z" fill="{c}"/><path d="M19 5v14"/>',
    "alert": '<path d="M12 3.6 2.6 19.8a.6.6 0 0 0 .5.9h17.8a.6.6 0 0 0 .5-.9z"/><path d="M12 10v4.4M12 17.4v.2"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.6v.2"/>',
    "x-circle": '<circle cx="12" cy="12" r="9"/><path d="m9 9 6 6M15 9l-6 6"/>',
    "check-circle": '<circle cx="12" cy="12" r="9"/><path d="m8.2 12.3 2.6 2.6 5-5.4"/>',
    "bolt": '<path d="M13.2 2.8 4.5 13.6a.5.5 0 0 0 .4.8H11l-1 6.8 8.6-10.8a.5.5 0 0 0-.4-.8H12.2z"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.6" cy="6" r="1" fill="{c}"/><circle cx="4.6" cy="12" r="1" fill="{c}"/><circle cx="4.6" cy="18" r="1" fill="{c}"/>',
    "activity": '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    "star": '<path d="m12 3.5 2.6 5.4 5.9.8-4.3 4.1 1 5.9L12 16.9 6.8 19.7l1-5.9L3.5 9.7l5.9-.8z"/>',
    "discord": '<path d="M5.6 6.6C7.6 5.6 9.7 5 12 5s4.4.6 6.4 1.6c1.6 2.5 2.6 5.6 2.6 9.4a14 14 0 0 1-4.7 2.5l-1-1.8M5.6 6.6C4 9.1 3 12.2 3 16a14 14 0 0 0 4.7 2.5l1-1.8"/>'
               '<path d="M8.4 16.4c2.4.8 4.8.8 7.2 0"/><circle cx="9" cy="11.8" r="1.3" fill="{c}"/><circle cx="15" cy="11.8" r="1.3" fill="{c}"/>',
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "youtube": '<path d="M2.5 17a24 24 0 0 1 0-10 2 2 0 0 1 1.4-1.4 49.6 49.6 0 0 1 16.2 0A2 2 0 0 1 21.5 7a24 24 0 0 1 0 10 2 2 0 0 1-1.4 1.4 49.6 49.6 0 0 1-16.2 0A2 2 0 0 1 2.5 17"/><path d="m10 15 5-3-5-3z" fill="{c}"/>',
    "telegram": '<path d="m22 2-7 20-4-9-9-4z"/><path d="M22 2 11 13"/>',
    "tiktok": '<path d="M15 3v11.5a4.5 4.5 0 1 1-4.5-4.5"/><path d="M15 3c0 2.8 2 4.6 5 4.8"/>',
    "github": '<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.1-1.3-.3-2.5-1-3.5.3-1.2.3-2.4 0-3.5 0 0-1 0-3 1.5a13.4 13.4 0 0 0-8 0C6 2 5 2 5 2c-.3 1.1-.3 2.3 0 3.5A5.4 5.4 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.4.5-.7 1.1-.9 1.7-.2.6-.2 1.2-.1 1.8v4"/><path d="M9 18c-4.5 2-5-2-7-2"/>',
    "layers": '<path d="m12 3.5 9 4.8-9 4.8-9-4.8z"/><path d="m3 12.5 9 4.8 9-4.8M3 16.7l9 4.8 9-4.8"/>',
    "radar": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.6"/><path d="M12 12 18.2 5.8"/>'
             '<circle cx="12" cy="12" r="1.2" fill="{c}"/>',
    "broom": '<path d="M19.5 4.5 13.4 10.6"/><path d="m10.4 9.8 3.8 3.8-2.1 5.4c-2 .8-4.9 1-8.1.6.6-3.2 1.5-5.7 3.1-7.5z"/>'
             '<path d="m7.6 14.2 2.2 2.2"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/>'
            '<path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "unlink": '<path d="m18.4 13.6 1.9-1.9a4 4 0 0 0-5.7-5.7l-1.9 1.9"/><path d="m5.6 10.4-1.9 1.9a4 4 0 0 0 5.7 5.7l1.9-1.9"/>'
              '<path d="M8.5 3.5v2.2M3.5 8.5h2.2M15.5 20.5v-2.2M20.5 15.5h-2.2"/>',
    "power": '<path d="M12 3.2v8.6"/><path d="M6.4 6.9a8 8 0 1 0 11.2 0"/>',
    "orb": '<circle cx="12" cy="12" r="8.6"/><circle cx="12" cy="12" r="4.1"/><path d="M7.6 8a5.8 5.8 0 0 1 2.6-1.9"/>'
           '<circle cx="12" cy="12" r="1" fill="{c}"/>',
}


def names() -> list[str]:
    return list(_P)


def svg_bytes(name: str, color: str = "#FFFFFF", width: float = 1.9) -> QByteArray:
    body = _P[name].replace("{c}", color)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">'
        f"{body}</svg>"
    )
    return QByteArray(svg.encode("utf-8"))


_BRAND = {
    "whatsapp": "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z",
    "discord": "M20.317 4.37a19.8 19.8 0 0 0-4.885-1.515.074.074 0 0 0-.079.037c-.21.375-.444.864-.608 1.25a18.3 18.3 0 0 0-5.487 0 13 13 0 0 0-.617-1.25.08.08 0 0 0-.079-.037A19.7 19.7 0 0 0 3.677 4.37a.1.1 0 0 0-.032.027C.533 9.046-.32 13.58.099 18.057a.08.08 0 0 0 .031.057 19.9 19.9 0 0 0 5.993 3.03.08.08 0 0 0 .084-.028c.462-.63.874-1.295 1.226-1.994a.076.076 0 0 0-.041-.106 13 13 0 0 1-1.872-.892.077.077 0 0 1-.008-.128 10 10 0 0 0 .372-.292.07.07 0 0 1 .077-.01c3.928 1.793 8.18 1.793 12.062 0a.07.07 0 0 1 .078.01c.12.098.246.198.373.292a.077.077 0 0 1-.006.127 12.3 12.3 0 0 1-1.873.892.077.077 0 0 0-.041.107c.36.698.772 1.362 1.225 1.993a.08.08 0 0 0 .084.028 19.8 19.8 0 0 0 6.002-3.03.08.08 0 0 0 .032-.054c.5-5.177-.838-9.674-3.549-13.66a.06.06 0 0 0-.031-.03M8.02 15.33c-1.182 0-2.157-1.085-2.157-2.419 0-1.333.956-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.956 2.418-2.157 2.418m7.975 0c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.955-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.946 2.418-2.157 2.418",
    "facebook": "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a9 9 0 0 1 1.141.195v3.325a9 9 0 0 0-.653-.036 27 27 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.7 1.7 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647",
    "tiktok": "M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07",
    "youtube": "M23.498 6.186a3.02 3.02 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.02 3.02 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.02 3.02 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.02 3.02 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814M9.545 15.568V8.432L15.818 12z",
    "telegram": "M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0zm4.962 7.224c.1-.002.321.023.465.14a.5.5 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024q-.159.037-5.061 3.345-.72.495-1.302.48c-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789q.04-.324.893-.663 5.247-2.286 6.998-3.014c3.332-1.386 4.025-1.627 4.476-1.635",
    "github": "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12",
}


def brand_svg(name: str, layers) -> QByteArray:
    d = _BRAND[name]
    body = "".join(f'<path d="{d}" fill="{c}" transform="translate({dx} {dy})"/>'
                   for c, dx, dy in layers)
    return QByteArray(
        ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">' + body + "</svg>").encode("utf-8"))


_brand_cache: dict[tuple, QPixmap] = {}


def brand_pixmap(name: str, layers, size: int = 28, dpr: float = 2.0) -> QPixmap:
    layers = tuple(tuple(x) for x in layers)
    key = (name, layers, size, round(dpr, 2))
    pm = _brand_cache.get(key)
    if pm is not None:
        return pm
    px = max(1, int(round(size * dpr)))
    pm = QPixmap(px, px)
    pm.fill(Qt.transparent)
    r = QSvgRenderer(brand_svg(name, layers))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    r.render(p, QRectF(0, 0, px, px))
    p.end()
    pm.setDevicePixelRatio(dpr)
    _brand_cache[key] = pm
    return pm


_cache: dict[tuple, QPixmap] = {}


def pixmap(name: str, color: str = "#FFFFFF", size: int = 18, dpr: float = 2.0,
           width: float = 1.9) -> QPixmap:
    key = (name, color, size, round(dpr, 2), width)
    pm = _cache.get(key)
    if pm is not None:
        return pm
    px = max(1, int(round(size * dpr)))
    pm = QPixmap(px, px)
    pm.fill(Qt.transparent)
    r = QSvgRenderer(svg_bytes(name, color, width))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    r.render(p, QRectF(0, 0, px, px))
    p.end()
    pm.setDevicePixelRatio(dpr)
    _cache[key] = pm
    return pm


def make_icon(name: str, normal: str = "#FFFFFF", hover: str | None = None,
              checked: str | None = None, disabled: str | None = None,
              on_name: str | None = None, size: int = 18) -> QIcon:
    hover = hover or normal
    checked = checked or normal
    disabled = disabled or "#4C566B"
    on_n = on_name or name
    ic = QIcon()
    d = 2.0
    ic.addPixmap(pixmap(name, normal, size, d), QIcon.Normal, QIcon.Off)
    ic.addPixmap(pixmap(name, hover, size, d), QIcon.Active, QIcon.Off)
    ic.addPixmap(pixmap(name, disabled, size, d), QIcon.Disabled, QIcon.Off)
    ic.addPixmap(pixmap(on_n, checked, size, d), QIcon.Normal, QIcon.On)
    ic.addPixmap(pixmap(on_n, checked, size, d), QIcon.Active, QIcon.On)
    ic.addPixmap(pixmap(on_n, disabled, size, d), QIcon.Disabled, QIcon.On)
    return ic


BTN_COLORS = {
    "primary":     ("#1B1300", "#1B1300", "#1B1300", "#69708A"),
    "stop":        ("#FFFFFF", "#FFFFFF", "#FFFFFF", "#6A5058"),
    "ghost":       ("#9FB4D4", "#FFFFFF", "#F6B73C", "#4C566B"),
    "ghostDanger": ("#FF8A96", "#FFFFFF", "#FFFFFF", "#6A4A52"),
    "nav":         ("#C3CCE0", "#FFFFFF", "#F6B73C", "#4C566B"),
    "sec":         ("#9FB4D4", "#FFFFFF", "#FFFFFF", "#4C566B"),
    "choice":      ("#8D9BB5", "#FFFFFF", "#F6B73C", "#4C566B"),
    "langCard":    ("#8D9BB5", "#FFFFFF", "#F6B73C", "#4C566B"),
    "winBtn":      ("#9FB0C8", "#FFFFFF", "#FFFFFF", "#4C566B"),
    "winClose":    ("#9FB0C8", "#FFFFFF", "#FFFFFF", "#4C566B"),
    "eye":         ("#9FB4D4", "#FFFFFF", "#F6B73C", "#4C566B"),
    "cardDel":     ("#7C89A4", "#FF8A96", "#FFFFFF", "#4C566B"),
    "pxBtn":       ("#9FB4D4", "#FFFFFF", "#38D6F0", "#4C566B"),
    "pxAccent":    ("#B9A8FF", "#FFFFFF", "#FFFFFF", "#4C566B"),
    "pxWarn":      ("#FFD166", "#FFFFFF", "#FFFFFF", "#4C566B"),
    "pxDanger":    ("#FF8A96", "#FFFFFF", "#FFFFFF", "#4C566B"),
    "pxOrb":       ("#F6B73C", "#FFFFFF", "#FFFFFF", "#5A5340"),
}


def button_icon(obj: str, name: str, on_name: str | None = None, size: int = 18) -> QIcon:
    n, h, c, d = BTN_COLORS.get(obj, BTN_COLORS["ghost"])
    return make_icon(name, n, h, c, d, on_name, size)


class IconLabel(QLabel):

    def __init__(self, name: str, color: str = "#FFFFFF", size: int = 16):
        super().__init__()
        self._name, self._color, self._size = name, color, size
        self.setFixedSize(size, size)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self._paint()

    def _paint(self):
        self.setPixmap(pixmap(self._name, self._color, self._size, 2.0))

    def set_icon(self, name: str | None = None, color: str | None = None):
        if name:
            self._name = name
        if color:
            self._color = color
        self._paint()

    def sizeHint(self):
        return QSize(self._size, self._size)
