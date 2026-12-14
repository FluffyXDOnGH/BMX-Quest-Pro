import asyncio
import os
import threading
import aiohttp
from PySide6.QtCore import (QObject, Signal)
from core.config import ALL_QUESTS_DELAY, BASE_DIR, DB_PATH, DISCORD_RPC, USER_AGENT
from core.database import Database
from core import diag
from core.account_status import quest_block
from core.rate_limit_guard import guard
from core.proxy_manager import proxy_manager
from core.friendly import classify_result, code_key, exc_key
from core.proxy_parse import parse_many
from core.quest_cache import QuestCache
from core.quest_info import list_quests, stats_from_quests
from core.quest_worker import (fetch_orbs_balance, run_achievement_quests,
                               run_play_quests, run_video_quests)
from core.safety import META_KEY as SAFETY_META_KEY, is_hoarding, safety
from ui.i18n import _lang, t


db = Database(DB_PATH)
quest_cache = QuestCache(db)


class Bridge(QObject):
    _result = Signal(object, object, object)

    def __init__(self):
        super().__init__()
        self.loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self._result.connect(self._dispatch)

    def _run(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    def submit(self, coro, cb=None):
        fut = asyncio.run_coroutine_threadsafe(coro, self.loop)

        def _done(f):
            try:
                res, exc = f.result(), None
            except BaseException as e:  # noqa
                res, exc = None, e
            self._result.emit(cb, res, exc)

        fut.add_done_callback(_done)
        return fut

    def _dispatch(self, cb, res, exc):
        if cb:
            try:
                cb(res, exc)
            except RuntimeError:
                pass

    def call_sync(self, coro, timeout=3):
        try:
            return asyncio.run_coroutine_threadsafe(coro, self.loop).result(timeout)
        except Exception:
            return None

    def stop(self):
        self.loop.call_soon_threadsafe(self.loop.stop)


async def load_lang():
    try:
        from ui.lang_gate import saved_lang, save_pref
        pref = saved_lang()
        v = await db.get_meta("console_language", "")
        if pref:
            # the pref file (what the user picked last) wins; keep the DB in sync with it
            _lang["code"] = pref
            if v != pref:
                await db.set_meta("console_language", pref)
        elif v in ("ar", "en"):
            _lang["code"] = v
            save_pref(v)
    except Exception:
        pass


async def save_lang(code: str):
    try:
        from ui.lang_gate import save_pref
        save_pref(code)
        await db.set_meta("console_language", code)
    except Exception:
        pass


prefs = {"rpc": DISCORD_RPC, "sfx": True, "sfx_vol": 70, "bg": "twilight", "safe_delays": True, "spacing_min": 5}


async def load_prefs():
    try:
        v = await db.get_meta("rpc_enabled", "")
        if v in ("0", "1"):
            prefs["rpc"] = (v == "1")
        v = await db.get_meta("sfx_enabled", "")
        if v in ("0", "1"):
            prefs["sfx"] = (v == "1")
        v = await db.get_meta("sfx_volume", "")
        if v.isdigit():
            prefs["sfx_vol"] = max(0, min(100, int(v)))
        v = await db.get_meta(SAFETY_META_KEY, "")
        if v in ("0", "1"):
            prefs["safe_delays"] = (v == "1")
        safety.set_enforced(prefs["safe_delays"])
        v = await db.get_meta("safety_spacing_min", "")
        if v.isdigit():
            prefs["spacing_min"] = max(1, min(5, int(v)))
        safety.set_spacing_minutes(prefs["spacing_min"])
        v = await db.get_meta("background", "")
        from ui.widgets import BACKGROUNDS
        if v in BACKGROUNDS:
            prefs["bg"] = v
        else:
            from ui.theme_gate import saved_theme
            pref = saved_theme()
            if pref:
                prefs["bg"] = pref
                await db.set_meta("background", pref)
    except Exception:
        pass


async def save_rpc_pref(on: bool):
    try:
        await db.set_meta("rpc_enabled", "1" if on else "0")
    except Exception:
        pass


async def save_safe_delays_pref(on: bool):
    """Persist the anti-ban delay switch. Applied to the live worker state at once."""
    prefs["safe_delays"] = bool(on)
    safety.set_enforced(bool(on))
    try:
        await db.set_meta(SAFETY_META_KEY, "1" if on else "0")
    except Exception:
        pass


async def save_spacing_pref(minutes: int):
    try:
        await db.set_meta("safety_spacing_min", str(int(minutes)))
    except Exception:
        pass


async def check_orbs_balance(token, uid, use_proxy=True):
    """Pre-flight: current Orbs balance of the account.
    -> {"ok": True, "balance": int, "hoarding": bool} | {"ok": False, "key": str}"""
    proxy = _proxy_for(uid) if use_proxy else None
    res = await asyncio.to_thread(fetch_orbs_balance, token, proxy)
    if res.get("key") != "token_invalid":
        res["blocked_until"] = await asyncio.to_thread(quest_block, token, proxy)
    if res.get("ok"):
        res["hoarding"] = is_hoarding(res["balance"])
    return res


async def save_sfx_volume(pct: int):
    try:
        await db.set_meta("sfx_volume", str(max(0, min(100, int(pct)))))
    except Exception:
        pass


async def save_bg_pref(bg_id: str):
    try:
        await db.set_meta("background", bg_id)
        from ui.theme_gate import save_pref
        save_pref(bg_id)
    except Exception:
        pass


async def save_sfx_pref(on: bool):
    try:
        await db.set_meta("sfx_enabled", "1" if on else "0")
    except Exception:
        pass


async def boot_coro():
    await db.connect()
    n = proxy_manager.load()
    await load_lang()
    await load_prefs()
    return n


def clean_token(raw: str) -> str:
    tok = (raw or "").strip().strip("\"'`").strip()
    for pre in ("Bearer ", "Bot ", "bearer ", "bot "):
        if tok.startswith(pre):
            tok = tok[len(pre):].strip()
    return "".join(tok.split())


async def _probe(token: str, proxy: str | None):
    try:
        async with aiohttp.ClientSession(trust_env=True) as s:
            async with s.get(
                "https://discord.com/api/v9/users/@me",
                headers={
                    "Authorization": token,
                    "User-Agent": USER_AGENT,
                    "accept-language": "en-US",
                },
                proxy=proxy,
                timeout=aiohttp.ClientTimeout(total=15),
            ) as r:
                if r.status == 200:
                    return 200, await r.json(), None
                return r.status, None, None
    except Exception as e:  # noqa
        return None, None, f"{type(e).__name__}: {e}"


async def verify_token(token: str, proxy: str | None = None):
    st, data, err = await _probe(token, proxy)
    if st is None and proxy is None:
        try:
            tries = list(proxy_manager.alive_proxies())[:3]
        except Exception:
            tries = []
        for px in tries:
            st2, data2, err2 = await _probe(token, px)
            if st2 is not None:
                return st2, data2, err2
    return st, data, err


AVATAR_DIR = BASE_DIR / "avatars"


def _avatar_ext(h: str) -> str:
    return "gif" if h.startswith("a_") else "png"


def avatar_file(uid: int, h: str):
    return AVATAR_DIR / f"{uid}_{h}.{_avatar_ext(h)}"


def local_avatar(uid: int, h):
    if not h:
        return None
    fp = avatar_file(uid, h)
    return str(fp) if fp.is_file() and fp.stat().st_size > 0 else None


def _valid_image(data: bytes, ext: str) -> bool:
    if not data or len(data) > 8 * 1024 * 1024:
        return False
    if ext == "gif":
        return data[:4] == b"GIF8"
    return data[:8] == b"\x89PNG\r\n\x1a\n"


def _write_avatar(fp, data: bytes, uid: int):
    AVATAR_DIR.mkdir(parents=True, exist_ok=True)
    tmp = fp.with_suffix(fp.suffix + ".part")
    tmp.write_bytes(data)
    os.replace(tmp, fp)
    for old in AVATAR_DIR.glob(f"{uid}_*"):
        if old != fp:
            try:
                old.unlink()
            except OSError:
                pass


async def download_avatar(uid: int, h, proxy: str | None = None):
    if not h:
        return None
    have = local_avatar(uid, h)
    if have:
        return have
    ext = _avatar_ext(h)
    url = f"https://cdn.discordapp.com/avatars/{uid}/{h}.{ext}?size=128"
    try:
        async with aiohttp.ClientSession(trust_env=True) as sess:
            async with sess.get(url, headers={"User-Agent": USER_AGENT}, proxy=proxy,
                                timeout=aiohttp.ClientTimeout(total=15)) as r:
                if r.status != 200:
                    return None
                data = await r.read()
        if not _valid_image(data, ext):
            return None
        await asyncio.to_thread(_write_avatar, avatar_file(uid, h), data, uid)
        return local_avatar(uid, h)
    except Exception:
        return None


async def sync_avatars_coro(accounts):
    out = {}
    for a in accounts:
        uid = a["user_id"]
        if a.get("avatar_path"):
            continue
        if not a.get("avatar"):
            try:
                checked = await db.get_meta(f"avatar_checked:{uid}", "")
            except Exception:
                checked = "1"
            if checked:
                continue
            status, owner, _err = await verify_token(a["token"], _proxy_for(uid))
            if status == 200 and owner:
                a["avatar"] = owner.get("avatar")
                try:
                    await db.set_avatar(uid, a["avatar"])
                    await db.set_meta(f"avatar_checked:{uid}", "1")
                except Exception:
                    pass
            elif status == 401:
                try:
                    await db.set_meta(f"avatar_checked:{uid}", "1")
                except Exception:
                    pass
            if not a.get("avatar"):
                continue
        fp = await download_avatar(uid, a["avatar"], _proxy_for(uid))
        if fp:
            a["avatar_path"] = fp
            out[uid] = fp
    return out


async def refresh_profile_coro(token: str, uid: int):
    status, owner, _err = await verify_token(token)
    if status != 200 or not owner:
        return None
    h = owner.get("avatar")
    try:
        await db.save_token(uid, token, owner.get("username", "user"))
        await db.set_avatar(uid, h)
        await db.set_meta(f"avatar_checked:{uid}", "1")
    except Exception:
        pass
    return {"username": owner.get("username", "user"), "avatar": h,
            "avatar_path": await download_avatar(uid, h)}


async def delete_account_coro(uid: int):
    try:
        await db.delete_user(uid)
    except Exception:
        return ("err", "err_unknown")
    try:
        quest_cache.forget(uid)
    except Exception:
        pass
    try:
        proxy_manager.release_user(uid)
    except Exception:
        pass
    try:
        for f in AVATAR_DIR.glob(f"{uid}_*"):
            f.unlink()
    except Exception:
        pass
    return ("ok", uid)


async def add_account_coro(token: str):
    token = clean_token(token)
    status, owner, err = await verify_token(token)
    if status == 200 and owner and "id" in owner:
        pass
    elif status == 401:
        return ("err", "token_invalid")
    elif status == 429:
        return ("err", "token_rate_limited")
    elif status == 403:
        return ("err", "token_forbidden")
    elif status is None:
        return ("err", "err_timeout" if err and "Timeout" in err else "err_network")
    else:
        return ("err", code_key(status))

    uid = int(owner["id"])
    username = owner.get("username", "user")
    avatar = owner.get("avatar")
    return await save_verified_account(uid, username, avatar, token)


async def save_verified_account(uid: int, username: str, avatar, token: str):
    try:
        rows = await db.get_all_users()
        if any(r["user_id"] == uid and r["has_token"] for r in rows):
            old_tok = None
            try:
                old_tok = await db.get_token(uid)
            except Exception:
                pass
            data = {"user_id": uid, "username": username, "token": token,
                    "avatar": avatar, "avatar_path": local_avatar(uid, avatar)}
            if old_tok and old_tok != token:
                await db.save_token(uid, token, username)
                try:
                    quest_cache.token_replaced(uid)
                except Exception:
                    pass
                data["_token_updated"] = True
                return ("ok", data)
            return ("duplicate", data)
    except Exception:
        pass

    try:
        await db.save_token(uid, token, username)
        await db.set_avatar(uid, avatar)
        await db.set_meta(f"avatar_checked:{uid}", "1")
    except Exception:
        return ("err", "err_unknown")
    try:
        proxy_manager.auto_assign(uid)
    except Exception:
        pass
    path = await download_avatar(uid, avatar)
    return ("ok", {"user_id": uid, "username": username, "token": token,
                   "avatar": avatar, "avatar_path": path})

_undecryptable = {"n": 0}


async def load_all_accounts():
    _undecryptable["n"] = 0
    try:
        rows = await db.get_all_users()
    except Exception:
        return []
    try:
        proxy_manager.prune_orphans({r["user_id"] for r in rows})
    except Exception:
        pass
    out = []
    for r in rows:
        if not r["has_token"]:
            continue
        uid = r["user_id"]
        try:
            tok = await db.get_token(uid)
        except Exception:
            tok = None
        if not tok:
            _undecryptable["n"] += 1
            continue
        h = r["avatar"]
        out.append({"user_id": uid, "username": r["username"] or "user", "token": tok,
                    "avatar": h, "avatar_path": local_avatar(uid, h)})
    return out


async def list_accounts_brief():
    try:
        rows = await db.get_all_users()
    except Exception:
        return []
    return [{"user_id": r["user_id"], "username": r["username"] or "user"}
            for r in rows if r["has_token"]]


def _proxy_for(uid):
    try:
        return proxy_manager.get_for_user(uid)
    except Exception:
        return None


async def peek_catalog(uid):
    return await quest_cache.peek(uid)


async def probe_proxy_orbs(proxy: str, uid=None):
    from core.orbs import orbs_summary
    accs = await load_all_accounts()
    acc = next((a for a in accs if uid is not None and a["user_id"] == uid), None) or (accs[0] if accs else None)
    if not acc:
        return {"ok": False, "key": "p_orbs_no_account"}
    res = await asyncio.to_thread(list_quests, acc["token"], proxy)
    if not res.get("ok"):
        return {"ok": False, "key": res.get("key", "err_unknown")}
    sm = orbs_summary(res["quests"])
    out = {"ok": True, "acc": acc["username"], "n": sm["available_n"], "orbs": sm["available"],
           "base_n": None, "base_orbs": None}
    base = await quest_cache.peek(acc["user_id"])
    if base and base.get("ok"):
        bs = orbs_summary(base["quests"])
        out["base_n"], out["base_orbs"] = bs["available_n"], bs["available"]
    if out["orbs"] == 0:
        out["verdict"] = "zero"
    elif out["base_orbs"] is None:
        out["verdict"] = "nobase"
    elif out["orbs"] > out["base_orbs"]:
        out["verdict"] = "more"
    elif out["orbs"] == out["base_orbs"]:
        out["verdict"] = "same"
    else:
        out["verdict"] = "less"
    return out


async def get_catalog(token, uid, force=False, on_stage=None):
    return await quest_cache.get(token, uid, _proxy_for(uid), force, on_stage=on_stage)


async def get_catalog_capped(token, uid, force=True, timeout=12.0):
    try:
        return await asyncio.wait_for(get_catalog(token, uid, force), timeout)
    except Exception:
        return None


async def load_last_run(uid):
    try:
        return await db.get_last_run(uid)
    except Exception:
        return None


async def load_history(uid):
    try:
        return await db.get_history(uid)
    except Exception:
        return []


async def load_orbs_data(uid):
    try:
        return {"history": await db.get_history(uid), "missed": await db.get_missed(uid)}
    except Exception:
        return {"history": [], "missed": []}


async def clear_history_coro(uid):
    try:
        await db.clear_history(uid)
        return True
    except Exception:
        return False


async def save_last_run(uid, data):
    try:
        await db.set_last_run(uid, data)
    except Exception:
        pass


async def fetch_stats(token, uid, force=False):
    res = await get_catalog(token, uid, force)
    if not res.get("ok"):
        return {"_error": res.get("key", "err_unknown")}
    st = stats_from_quests(res["quests"])
    try:
        from core.orbs import orbs_summary
        od = await load_orbs_data(uid)
        st["orbs"] = orbs_summary(res["quests"], od["history"], od["missed"])
    except Exception:
        st["orbs"] = None
    st["_meta"] = {k: res.get(k) for k in ("fetched_at", "source", "error", "throttled")}
    return st


def invalidate_catalog(uid):
    quest_cache.mark_dirty(uid)


def read_proxy_text(path: str) -> str:
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp1256", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "ignore")


def analyze_proxies(text: str) -> dict:
    return parse_many(text.splitlines(), existing=proxy_manager.all_proxies())


async def add_proxies_coro(urls, test_after=False):
    n = await asyncio.to_thread(proxy_manager.add_proxies, list(urls))
    health = None
    if test_after and n:
        health = await proxy_manager.health_check(timeout=8)
    return {"added": n, "health": health}


_PHASES = (("video", "phase_videos"), ("play", "phase_games"), ("achievement", "phase_ach"))


async def run_job(token, uid, job, use_proxy, lang, cb, should_stop,
                  only_ids=None, groups=None):
    ids = set(only_ids) if only_ids else None

    async def one(jt):
        if jt == "video":
            return await asyncio.to_thread(
                run_video_quests, token, cb, should_stop,
                user_id=uid, use_proxy=use_proxy, lang=lang, only_ids=ids)
        if jt == "play":
            return await run_play_quests(
                token, cb, should_stop,
                user_id=uid, use_proxy=use_proxy, lang=lang, only_ids=ids)
        return await run_achievement_quests(
            token, cb, should_stop,
            user_id=uid, use_proxy=use_proxy, lang=lang, only_ids=ids)

    if job == "all":
        seq = list(_PHASES)
    elif job == "selected":
        seq = [p for p in _PHASES if p[0] in (groups or ())]
    else:
        seq = [p for p in _PHASES if p[0] == job]
    multi = len(seq) > 1
    diag.pop(token)
    raw_cb = cb

    def cb(ev):
        if ev.get("type") == "quest_end" and ev.get("result") != "done":
            ev = dict(ev, reason=diag.pop(token))
        raw_cb(ev)

    async def watch_rate_limit():
        # Discord "slow down" waits happen inside the request layer: surface them.
        shown = False
        while True:
            left = guard.longest_wait(token)
            if left > 5:
                shown = True
                raw_cb({"type": "cooldown", "left": left, "limited": True})
            elif shown:
                shown = False
                raw_cb({"type": "cooldown_end"})
            await asyncio.sleep(1)

    watcher = asyncio.create_task(watch_rate_limit())

    for n, (jt, label_key) in enumerate(seq):
        if should_stop():
            break
        if multi and n > 0 and ALL_QUESTS_DELAY > 0:
            for left in range(ALL_QUESTS_DELAY, 0, -1):
                if should_stop():
                    break
                cb({"type": "countdown", "msg": t("phase_delay", s=left)})
                await asyncio.sleep(1)
            if should_stop():
                break
        if multi:
            cb({"type": "phase", "label": t(label_key)})
        try:
            res = await one(jt)
            kind, key = classify_result(res)
            if kind == "error":
                cb({"type": "log_error", "key": key})
            elif kind == "info" and key:
                cb({"type": "log_info", "key": key})
        except Exception as e:
            cb({"type": "log_error", "key": exc_key(e)})
        if multi:
            cb({"type": "phase_done", "msg": t("phase_done")})
    watcher.cancel()


# ---- HypeSquad badge (house) ----
_HYPE_FLAGS = ((64, 1), (128, 2), (256, 3))      # bravery, brilliance, balance


def house_from_flags(flags: int) -> int:
    for bit, house in _HYPE_FLAGS:
        if flags & bit:
            return house
    return 0


async def hypesquad_status_coro(token: str, uid: int):
    """Current HypeSquad house of the account. {"house": 0..3} or {"_error": key}."""
    status, owner, err = await verify_token(token, _proxy_for(uid))
    if status == 200 and isinstance(owner, dict):
        flags = int(owner.get("flags") or 0) | int(owner.get("public_flags") or 0)
        return {"house": house_from_flags(flags)}
    if status is None:
        return {"_error": "err_network"}
    return {"_error": code_key(status)}


async def hypesquad_set_coro(token: str, uid: int, house: int):
    """Switch the account to a HypeSquad house (1 bravery, 2 brilliance, 3 balance)."""
    if house not in (1, 2, 3):
        return {"_error": "err_unknown"}
    try:
        async with aiohttp.ClientSession(trust_env=True) as s:
            async with s.post(
                "https://discord.com/api/v9/hypesquad/online",
                json={"house_id": house},
                headers={"Authorization": token, "User-Agent": USER_AGENT, "accept-language": "en-US"},
                proxy=_proxy_for(uid),
                timeout=aiohttp.ClientTimeout(total=15),
            ) as r:
                if r.status in (200, 204):
                    return {"ok": True, "house": house}
                try:
                    body = await r.json(content_type=None)
                except Exception:
                    body = {}
                key = code_key(r.status)
                if r.status == 400:
                    key = "hs_err_rejected"
                return {"_error": key, "status": r.status,
                        "retry_after": (body or {}).get("retry_after") if isinstance(body, dict) else None}
    except Exception as e:  # noqa
        return {"_error": exc_key(e)}


import json as _json
import time as _time

_GAMES_MAX_AGE = 7 * 86400


async def fg_init_coro():
    n = await db.count_games()
    nw = await db.count_games(win_only=True)
    try:
        ts = float(await db.get_meta("games_synced_at", "0") or 0)
    except ValueError:
        ts = 0.0
    return {"count": n, "stale": n == 0 or nw == 0 or (_time.time() - ts) > _GAMES_MAX_AGE}


async def fg_sync_coro(uid):
    from core.fake_game import fetch_detectable
    try:
        rows = await fetch_detectable(_proxy_for(uid))
    except Exception as e:  # noqa
        return {"_error": exc_key(e)}
    await db.replace_games(rows)
    await db.set_meta("games_synced_at", str(_time.time()))
    return {"count": len(rows)}


async def fg_search_coro(q: str):
    return await db.search_games(q)


def _fg_key(uid, kind=""):
    return f"fg_playlist_{kind}_{uid}" if kind else f"fg_playlist_{uid}"


async def fg_load_coro(uid, kind=""):
    try:
        d = _json.loads(await db.get_meta(_fg_key(uid, kind), "") or "{}")
    except Exception:
        d = {}
    return d if isinstance(d, dict) else {}


async def fg_save_coro(uid, data: dict, kind=""):
    await db.set_meta(_fg_key(uid, kind), _json.dumps(data, ensure_ascii=False))


async def fg_run_coro(items, loop, emit, should_stop, show_window=False):
    from core.fake_game import FakeGameError, run_playlist
    try:
        exes = await db.get_exes([it["app_id"] for it in items])
        for it in items:
            it["exe"] = (exes.get(it["app_id"]) or [""])[0]
        return await run_playlist(items, loop, emit, should_stop, show_window)
    except FakeGameError as e:
        emit({"type": "error", "key": e.key})
        return "error"
    except Exception as e:  # noqa
        emit({"type": "error", "key": exc_key(e)})
        return "error"


async def fgps_run_coro(uid, items, loop, emit, should_stop, platform="ps5"):
    from core.fake_game import FakeGameError, run_ps_playlist
    try:
        token = await db.get_token(uid)
        if not token:
            emit({"type": "error", "key": "fgps_no_token"})
            return "error"
        return await run_ps_playlist(items, loop, emit, should_stop, token, _proxy_for(uid), platform)
    except FakeGameError as e:
        emit({"type": "error", "key": e.key})
        return "error"
    except Exception as e:  # noqa
        emit({"type": "error", "key": exc_key(e)})
        return "error"


async def lab_run_coro(uid, cfg, emit, should_stop):
    from core.presence_lab import run_lab
    try:
        token = await db.get_token(uid)
        if not token:
            emit({"type": "error", "key": "fgps_no_token"})
            return "error"
        return await run_lab(cfg, emit, should_stop, token, _proxy_for(uid))
    except Exception as e:  # noqa
        emit({"type": "error", "key": exc_key(e)})
        return "error"
