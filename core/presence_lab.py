"""Presence Lab: device (desktop/iOS/Android), status and custom activities
(playing / streaming / listening / watching / competing / custom status)."""
import asyncio
import re
import time

from core.fake_game import USER_AGENT

KINDS = {"playing": 0, "streaming": 1, "listening": 2, "watching": 3, "competing": 5, "custom": 4}
_STREAM_RE = re.compile(r"^https://(www\.)?(twitch\.tv|youtube\.com|youtu\.be)/\S+$", re.I)


def valid_stream_url(url: str) -> bool:
    return bool(_STREAM_RE.match((url or "").strip()))


def build_activity(cfg: dict) -> dict:
    kind = cfg.get("kind") if cfg.get("kind") in KINDS else "playing"
    name = (cfg.get("name") or "").strip()[:128]
    details = (cfg.get("details") or "").strip()[:128]
    state = (cfg.get("state") or "").strip()[:128]
    if kind == "custom":
        act = {"type": 4, "name": "Custom Status", "state": state}
        emoji = (cfg.get("emoji") or "").strip()
        if emoji:
            act["emoji"] = {"name": emoji[:8]}
        return act
    act = {"type": KINDS[kind], "name": name}
    if cfg.get("timer", True):
        act["timestamps"] = {"start": int(time.time() * 1000)}
    if details:
        act["details"] = details
    if state:
        act["state"] = state
    if kind == "streaming":
        act["url"] = (cfg.get("url") or "").strip()
    return act


def label_of(cfg: dict) -> str:
    if cfg.get("kind") == "custom":
        return ((cfg.get("emoji") or "") + " " + (cfg.get("state") or "")).strip()
    return (cfg.get("name") or "").strip()


async def run_lab(cfg: dict, emit, should_stop, token: str, proxy: str | None = None):
    from core.gateway_presence import GatewayPresence

    emit({"type": "state", "key": "preparing"})
    gw = GatewayPresence(token, USER_AGENT, proxy=proxy,
                         device=cfg.get("device", "desktop"), status=cfg.get("status", "online"))
    try:
        try:
            await gw.connect()
        except Exception:
            emit({"type": "error", "key": "fgps_connect_fail"})
            return "error"
        act = build_activity(cfg)
        await gw.set_presence([act], cfg.get("status", "online"))
        emit({"type": "state", "key": "running"})
        emit({"type": "active", "name": label_of(cfg)})
        dur = int(cfg.get("mins") or 0) * 60
        started = last_check = time.monotonic()
        while True:
            if should_stop():
                return "stopped"
            now = time.monotonic()
            el = now - started
            if dur and el >= dur:
                return "finished"
            emit({"type": "tick", "elapsed": int(el), "dur": dur or None})
            if now - last_check >= 5:
                last_check = now
                if gw.ws is None or gw.ws.closed:
                    emit({"type": "state", "key": "reconnecting"})
                    try:
                        await gw.set_presence([act], cfg.get("status", "online"))
                        emit({"type": "state", "key": "running"})
                    except Exception:
                        pass
            await asyncio.sleep(1)
    finally:
        try:
            await gw.clear_activity()
        except Exception:
            pass
        await gw.close()
