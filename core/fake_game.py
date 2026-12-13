import asyncio
import os
import shutil
import subprocess
import tempfile
import threading
import time

import aiohttp

from core.config import USER_AGENT

DETECTABLE_URL = "https://discord.com/api/v9/applications/detectable"
STUB_ROOT = os.path.join(tempfile.gettempdir(), "bmx_fg")
STUB_BASE = os.path.join(tempfile.gettempdir(), "bmx_fg_stub")
CREATE_NO_WINDOW = 0x08000000

_STUB_CS = r"""
using System; using System.Drawing; using System.Windows.Forms;
static class P {
  [STAThread] static void Main(string[] a) {
    Application.EnableVisualStyles();
    string t = a.Length > 0 ? a[0] : "Game";
    bool show = a.Length > 1 && a[1] == "show";
    var f = new Form { Text = t, Width = 380, Height = 170, BackColor = Color.FromArgb(22, 22, 30),
                       StartPosition = FormStartPosition.CenterScreen, MaximizeBox = false };
    f.Controls.Add(new Label { Text = t, ForeColor = Color.White, Dock = DockStyle.Fill,
                               TextAlign = ContentAlignment.MiddleCenter, Font = new Font("Segoe UI", 15) });
    if (!show) { f.StartPosition = FormStartPosition.Manual; f.Location = new Point(-20000, -20000); f.ShowInTaskbar = false; }
    Application.Run(f);
  }
}
"""


_ACTIVE: "set[_ProcStub]" = set()
_ACTIVE_LOCK = threading.Lock()
_JOB = None


def _job_handle():
    global _JOB
    if _JOB is not None:
        return _JOB or None
    _JOB = 0
    if os.name != "nt":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        k32 = ctypes.WinDLL("kernel32", use_last_error=True)

        class IO_COUNTERS(ctypes.Structure):
            _fields_ = [(n, ctypes.c_ulonglong) for n in (
                "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

        class BASIC(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong),
                        ("PerJobUserTimeLimit", ctypes.c_longlong),
                        ("LimitFlags", wintypes.DWORD),
                        ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t),
                        ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t),
                        ("PriorityClass", wintypes.DWORD),
                        ("SchedulingClass", wintypes.DWORD)]

        class EXT(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", BASIC), ("IoInfo", IO_COUNTERS),
                        ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                        ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

        k32.CreateJobObjectW.restype = wintypes.HANDLE
        k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        k32.SetInformationJobObject.restype = wintypes.BOOL
        h = k32.CreateJobObjectW(None, None)
        if not h:
            return None
        info = EXT()
        info.BasicLimitInformation.LimitFlags = 0x2000          # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not k32.SetInformationJobObject(h, 9, ctypes.byref(info), ctypes.sizeof(info)):   # ExtendedLimitInformation
            return None
        _JOB = h
        return h
    except Exception:
        return None


def _attach_to_job(proc) -> None:
    h = _job_handle()
    if not h or proc is None:
        return
    try:
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        k32.AssignProcessToJobObject.restype = wintypes.BOOL
        k32.AssignProcessToJobObject(h, int(proc._handle))
    except Exception:
        pass


def stop_all() -> None:
    with _ACTIVE_LOCK:
        stubs = list(_ACTIVE)
        _ACTIVE.clear()
    for s in stubs:
        try:
            s.stop()
        except Exception:
            pass


class FakeGameError(Exception):

    def __init__(self, key: str):
        super().__init__(key)
        self.key = key


def _find_csc() -> str | None:
    win = os.environ.get("WINDIR", r"C:\Windows")
    for fw in ("Framework64", "Framework"):
        p = os.path.join(win, "Microsoft.NET", fw, "v4.0.30319", "csc.exe")
        if os.path.exists(p):
            return p
    return None


def ensure_stub() -> str:
    exe = os.path.join(STUB_BASE, "stub.exe")
    if os.path.exists(exe):
        return exe
    csc = _find_csc()
    if not csc:
        raise FakeGameError("fg_no_csc")
    os.makedirs(STUB_BASE, exist_ok=True)
    src = os.path.join(STUB_BASE, "stub.cs")
    with open(src, "w", encoding="utf-8") as f:
        f.write(_STUB_CS)
    r = subprocess.run(
        [csc, "/nologo", "/target:winexe", "/optimize+", "/reference:System.Windows.Forms.dll",
         "/reference:System.Drawing.dll", f"/out:{exe}", src],
        capture_output=True, creationflags=CREATE_NO_WINDOW, timeout=90)
    if r.returncode != 0 or not os.path.exists(exe):
        raise FakeGameError("fg_stub_fail")
    return exe


async def fetch_detectable(proxy: str | None = None) -> list:
    async with aiohttp.ClientSession(trust_env=True) as s:
        async with s.get(DETECTABLE_URL, headers={"User-Agent": USER_AGENT}, proxy=proxy,
                         timeout=aiohttp.ClientTimeout(total=60)) as r:
            if r.status != 200:
                raise RuntimeError(f"http {r.status}")
            data = await r.json(content_type=None)
    rows, seen = [], set()
    for g in data if isinstance(data, list) else []:
        app_id, name = str(g.get("id") or ""), (g.get("name") or "").strip()
        if not app_id or not name or app_id in seen:
            continue
        seen.add(app_id)
        aliases = ",".join(a for a in (g.get("aliases") or []) if isinstance(a, str))
        exes = []
        for e in g.get("executables") or []:
            if isinstance(e, dict) and e.get("os") == "win32" and e.get("name"):
                n = clean_exe(e["name"])
                if n and n not in exes:
                    exes.append(n)
        rows.append((app_id, name, aliases, g.get("icon"), "|".join(exes)))
    if not rows:
        raise RuntimeError("empty catalog")
    return rows


def clean_exe(name: str) -> str:
    n = (name or "").strip().lstrip(">").replace("\\", "/")
    parts = [p for p in n.split("/") if p and p not in (".", "..") and ":" not in p]
    return "/".join(parts)


class _ProcStub:

    def __init__(self, app_id: str, exe: str, title: str, show: bool):
        self.dir = os.path.join(STUB_ROOT, str(app_id))
        self.path = os.path.join(self.dir, *exe.split("/"))
        self.title, self.show = title, show
        self.proc: subprocess.Popen | None = None

    def start(self):
        src = ensure_stub()
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if not os.path.exists(self.path):
            shutil.copyfile(src, self.path)
        self.proc = subprocess.Popen(
            [self.path, self.title, "show" if self.show else "hide"], cwd=os.path.dirname(self.path),
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        _attach_to_job(self.proc)
        with _ACTIVE_LOCK:
            _ACTIVE.add(self)

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def stop(self):
        with _ACTIVE_LOCK:
            _ACTIVE.discard(self)
        p, self.proc = self.proc, None
        if p is not None:
            try:
                p.kill()
                p.wait(timeout=3)
            except Exception:
                pass
        shutil.rmtree(self.dir, ignore_errors=True)


def cleanup_stale():
    shutil.rmtree(STUB_ROOT, ignore_errors=True)


async def run_playlist(items: list, loop: bool, emit, should_stop, show_window: bool = False):

    if os.name != "nt":
        raise FakeGameError("fg_need_windows")
    if any(not it.get("exe") for it in items):
        raise FakeGameError("fg_no_exe")
    emit({"type": "state", "key": "preparing"})
    await asyncio.to_thread(ensure_stub)
    cleanup_stale()
    emit({"type": "state", "key": "running"})

    stub = None

    async def activate(it):
        nonlocal stub
        stub = _ProcStub(it["app_id"], it["exe"], it["name"], show_window)
        await asyncio.to_thread(stub.start)

    async def deactivate():
        nonlocal stub
        if stub is not None:
            s, stub = stub, None
            await asyncio.to_thread(s.stop)

    try:
        while True:
            for i, it in enumerate(items):
                if should_stop():
                    return "stopped"
                await activate(it)
                dur = int(it.get("secs") or 0)
                started = time.monotonic()
                emit({"type": "game", "i": i, "name": it["name"], "dur": dur or None, "total": len(items)})
                last_check = started
                while True:
                    if should_stop():
                        return "stopped"
                    now = time.monotonic()
                    el = now - started
                    if dur and el >= dur:
                        break
                    emit({"type": "tick", "elapsed": int(el), "dur": dur or None})
                    if now - last_check >= 5:
                        last_check = now
                        if stub is not None and not stub.alive():
                            try:
                                await asyncio.to_thread(stub.start)
                            except Exception:
                                emit({"type": "state", "key": "reconnecting"})
                    await asyncio.sleep(1)
                await deactivate()
            if not loop:
                return "finished"
    finally:
        await deactivate()


async def run_ps_playlist(items: list, loop: bool, emit, should_stop, token: str,
                          proxy: str | None = None, platform: str = "ps5"):
    from core.gateway_presence import GatewayPresence

    platform = platform if platform in ("ps5", "ps4", "xbox") else "ps5"
    emit({"type": "state", "key": "preparing"})
    gw = GatewayPresence(token, USER_AGENT, proxy=proxy)
    try:
        try:
            await gw.connect()
        except Exception:
            emit({"type": "error", "key": "fgps_connect_fail"})
            return "error"
        emit({"type": "state", "key": "running"})
        while True:
            for i, it in enumerate(items):
                if should_stop():
                    return "stopped"
                start_ms = int(time.time() * 1000)
                await gw.set_activity(it["name"], str(it["app_id"]), platform, start_ms)
                dur = int(it.get("secs") or 0)
                started = time.monotonic()
                emit({"type": "game", "i": i, "name": it["name"], "dur": dur or None, "total": len(items)})
                last_check = started
                while True:
                    if should_stop():
                        return "stopped"
                    now = time.monotonic()
                    el = now - started
                    if dur and el >= dur:
                        break
                    emit({"type": "tick", "elapsed": int(el), "dur": dur or None})
                    if now - last_check >= 5:
                        last_check = now
                        if gw.ws is None or gw.ws.closed:
                            emit({"type": "state", "key": "reconnecting"})
                            try:
                                await gw.set_activity(it["name"], str(it["app_id"]), platform, start_ms)
                                emit({"type": "state", "key": "running"})
                            except Exception:
                                pass
                    await asyncio.sleep(1)
            if not loop:
                return "finished"
    finally:
        try:
            await gw.clear_activity()
        except Exception:
            pass
        await gw.close()
