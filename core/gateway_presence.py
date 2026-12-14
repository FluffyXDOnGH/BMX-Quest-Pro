# gateway_presence.py
"""
Minimal Discord Gateway client for user presence with auto-reconnect.
Shows "Playing X" while a play-quest is running.
NOW SUPPORTS per-request proxy for the WebSocket connection.
+ DEBUG prints for diagnosing stuck progress.
"""
import asyncio
import json
import time
import random
import aiohttp


GATEWAY_URL = "wss://gateway.discord.gg/?v=10&encoding=json"


class GatewayPresence:
    def __init__(self, token: str, user_agent: str,
                 client_build: int = 539951,
                 proxy: str | None = None,
                 device: str = "desktop", status: str = "online"):
        self.token = token
        self.user_agent = user_agent
        self.client_build = client_build
        self.proxy = proxy
        self.device = device if device in ("desktop", "ios", "android") else "desktop"
        self._status = status if status in ("online", "idle", "dnd", "invisible") else "online"
        self.session: aiohttp.ClientSession | None = None
        self.ws: aiohttp.ClientWebSocketResponse | None = None
        self._hb_task: asyncio.Task | None = None
        self._recv_task: asyncio.Task | None = None
        self._sequence: int | None = None
        self._ready_event = asyncio.Event()
        self._closed = False
        self._session_id: str | None = None
        self._resume_url: str | None = None
        self._reconnect_lock = asyncio.Lock()
        self._activity: dict | None = None

    async def connect(self, timeout: float = 30.0):
        self._closed = False
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        await self._open_ws(resume=False)
        try:
            await asyncio.wait_for(self._ready_event.wait(), timeout=timeout)
        except asyncio.TimeoutError:
            raise RuntimeError("Timed out waiting for READY")

    async def _open_ws(self, resume: bool = False):
        url = GATEWAY_URL
        if resume and self._resume_url:
            url = self._resume_url

        if self.ws and not self.ws.closed:
            try:
                await self.ws.close()
            except Exception:
                pass

        print(f"[gw] opening WebSocket: {url}")
        print(f"[gw] proxy = {self.proxy[:60] if self.proxy else 'NONE'}")

        try:
            self.ws = await self.session.ws_connect(
                url,
                proxy=self.proxy,
                max_msg_size=0,
                heartbeat=None,
                autoping=True,
                timeout=20,
            )
        except Exception as e:
            print(f"[gw] ❌ ws_connect FAILED: {type(e).__name__}: {e}")
            raise

        print(f"[gw] ✅ WS opened, waiting for Hello...")
        hello = await self.ws.receive_json(timeout=20)
        if hello.get("op") != 10:
            raise RuntimeError(f"Expected Hello, got {hello}")

        interval = hello["d"]["heartbeat_interval"] / 1000.0
        print(f"[gw] Hello received, hb_interval={interval}s")

        self._ready_event.clear()
        self._hb_task = asyncio.create_task(self._heartbeat(interval))
        self._recv_task = asyncio.create_task(self._receive())

        if resume and self._session_id:
            await self._send_resume()
        else:
            await self._identify()

    async def _ensure_connected(self):
        if self.ws and not self.ws.closed:
            return
        async with self._reconnect_lock:
            if self.ws and not self.ws.closed:
                return
            for attempt in range(1, 6):
                try:
                    await self._open_ws(resume=bool(self._session_id))
                    await asyncio.wait_for(self._ready_event.wait(), timeout=20)
                    return
                except Exception as e:
                    wait = min(2 ** attempt, 30) + random.uniform(0, 1)
                    print(f"[gw] reconnect attempt {attempt}/5 failed: {e} "
                          f"— retry in {wait:.1f}s")
                    await asyncio.sleep(wait)
            raise RuntimeError("gateway: all reconnect attempts failed")

    def _properties(self) -> dict:
        if self.device == "ios":
            return {"os": "iOS", "browser": "Discord iOS", "device": "iPhone15,2",
                    "system_locale": "en-US", "release_channel": "stable",
                    "client_build_number": self.client_build}
        if self.device == "android":
            return {"os": "Android", "browser": "Discord Android", "device": "Pixel 7",
                    "system_locale": "en-US", "release_channel": "stable",
                    "client_build_number": self.client_build}
        return {
            "os": "Windows",
            "browser": "Chrome",
            "device": "",
            "system_locale": "en-US",
            "browser_user_agent": self.user_agent,
            "browser_version": "138.0.7204.251",
            "os_version": "10",
            "release_channel": "stable",
            "client_build_number": self.client_build,
        }

    async def _identify(self):
        payload = {
            "op": 2,
            "d": {
                "token": self.token,
                "capabilities": 30717,
                "properties": self._properties(),
                "presence": {
                    "status": self._status,
                    "since": 0,
                    "activities": [self._activity] if self._activity else [],
                    "afk": False,
                },
                "compress": False,
            },
        }
        print(f"[gw] → IDENTIFY (client_build={self.client_build})")
        await self.ws.send_json(payload)

    async def _send_resume(self):
        payload = {
            "op": 6,
            "d": {
                "token": self.token,
                "session_id": self._session_id,
                "seq": self._sequence,
            },
        }
        print(f"[gw] → RESUME")
        await self.ws.send_json(payload)

    async def _heartbeat(self, interval: float):
        try:
            while not self._closed:
                await asyncio.sleep(interval)
                if self.ws and not self.ws.closed:
                    try:
                        await self.ws.send_json({"op": 1, "d": self._sequence})
                    except Exception as e:
                        print(f"[gw] heartbeat send failed: {e}")
                        break
        except asyncio.CancelledError:
            return
        except Exception:
            return

    async def _receive(self):
        try:
            async for msg in self.ws:
                if msg.type == aiohttp.WSMsgType.TEXT:
                    data = json.loads(msg.data)
                    op = data.get("op")
                    if "s" in data and data["s"] is not None:
                        self._sequence = data["s"]

                    if op == 0:
                        t = data.get("t")
                        if t == "READY":
                            self._session_id = (
                                data.get("d", {}).get("session_id")
                            )
                            self._resume_url = (
                                data.get("d", {})
                                .get("resume_gateway_url", "")
                            )
                            if self._resume_url and not self._resume_url.startswith("wss://"):
                                self._resume_url = (
                                    "wss://" + self._resume_url.lstrip("/")
                                )
                            print(f"[gw] ✅ READY — session={(self._session_id or '')[:12]}...")
                            self._ready_event.set()
                        elif t == "RESUMED":
                            print(f"[gw] ✅ RESUMED")
                            self._ready_event.set()
                    elif op in (7, 9):
                        print(f"[gw] ⚠️ op {op} — reconnecting")
                        try:
                            await self._open_ws(resume=(op == 7))
                        except Exception as e:
                            print(f"[gw] reopen failed: {e}")
                        break
                    elif op == 11:
                        pass  # heartbeat ack
                    else:
                        print(f"[gw] unhandled op={op}")
                elif msg.type in (
                    aiohttp.WSMsgType.CLOSED,
                    aiohttp.WSMsgType.ERROR,
                ):
                    print(f"[gw] WS closed/error: type={msg.type}")
                    break
        except Exception as e:
            print(f"[gw] receive loop ended: {type(e).__name__}: {e}")

    async def set_activity(self, name: str, app_id: str, platform: str | None = None,
                           start: int | None = None):
        await self._ensure_connected()
        print(f"[gw] → set_activity name='{name}' app_id={app_id} platform={platform}")
        self._activity = {
            "name": name,
            "type": 0,
            "application_id": app_id,
            "timestamps": {"start": start or int(time.time() * 1000)},
        }
        if platform:                      # ps5 / ps4 / xbox
            self._activity["platform"] = platform
        await self.ws.send_json({
            "op": 3,
            "d": {
                "since": 0,
                "activities": [self._activity],
                "status": self._status,
                "afk": False,
            },
        })

    async def set_presence(self, activities: list, status: str | None = None):
        """Generic presence: any activity types (0-5) + status."""
        if status in ("online", "idle", "dnd", "invisible"):
            self._status = status
        self._activity = activities[0] if activities else None
        await self._ensure_connected()
        print(f"[gw] → set_presence device={self.device} status={self._status} n={len(activities)}")
        await self.ws.send_json({
            "op": 3,
            "d": {
                "since": 0,
                "activities": list(activities),
                "status": self._status,
                "afk": False,
            },
        })

    async def clear_activity(self):
        self._activity = None
        if not self.ws or self.ws.closed:
            return
        try:
            await self.ws.send_json({
                "op": 3,
                "d": {
                    "since": 0,
                    "activities": [],
                    "status": self._status,
                    "afk": False,
                },
            })
        except Exception:
            pass

    async def close(self):
        self._closed = True
        for task in (self._hb_task, self._recv_task):
            if task:
                task.cancel()
        if self.ws and not self.ws.closed:
            try:
                await asyncio.wait_for(self.ws.close(), timeout=1.5)
            except Exception:
                pass
        if self.session:
            try:
                await asyncio.wait_for(self.session.close(), timeout=1.5)
            except Exception:
                pass