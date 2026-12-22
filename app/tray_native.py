"""Icono de bandeja nativo (Win32 ctypes). Sin dependencias externas.

Muestra un icono en el systray con menu contextual:
abrir interfaz, abrir chat, cambiar de modelo, salir.
"""
import ctypes
import ctypes.wintypes as wt
import os
import threading
import webbrowser

user32 = ctypes.windll.user32
shell32 = ctypes.windll.shell32

user32.DefWindowProcW.argtypes = [wt.HWND, ctypes.c_uint, wt.WPARAM, wt.LPARAM]
user32.DefWindowProcW.restype = ctypes.c_long

WM_RBUTTONUP = 0x0205
WM_LBUTTONUP = 0x0202
WM_DESTROY = 0x0002
WM_QUIT = 0x0012
WM_USER = 0x0400
TRAY_CALLBACK = WM_USER + 1

NIM_ADD = 0x00
NIM_MODIFY = 0x01
NIM_DELETE = 0x02
NIF_MESSAGE = 0x01
NIF_ICON = 0x02
NIF_TIP = 0x04

IMAGE_ICON = 1
LR_LOADFROMFILE = 0x10
IDI_APPLICATION = 32512

MF_STRING = 0x0000
MF_CHECKED = 0x0008
MF_SEPARATOR = 0x00000800


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wt.UINT),
        ("hWnd", wt.HWND),
        ("uID", wt.UINT),
        ("uFlags", wt.UINT),
        ("uCallbackMessage", wt.UINT),
        ("hIcon", wt.HANDLE),
        ("szTip", wt.WCHAR * 128),
        ("uVersion", wt.UINT),
        ("uState", wt.UINT),
        ("ulStateID", wt.UINT),
        ("hBalloonIcon", wt.HANDLE),
    ]


WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_long, wt.HWND, ctypes.c_uint, wt.WPARAM, wt.LPARAM)

EXIT = threading.Event()


def local_ip():
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def icon_path():
    import sys
    from pathlib import Path
    import server
    stem = Path(sys.executable).stem
    for ext in (".ico", ".png"):
        p = server.CONFIG_DIR / (stem + ext)
        if p.exists():
            return str(p)
    return None


def load_strings():
    import server
    p = server.LOCALES / "strings.tsv"
    lang = os.environ.get("DNX_LANG", "en")
    idx = 1 if lang.startswith("es") else 0
    table = {}
    if p.exists():
        lines = p.read_text(encoding="utf-8-sig").splitlines()
        for line in lines[1:]:
            cells = [c.strip('"') for c in line.split("\t")]
            if cells and cells[0]:
                table[cells[0]] = cells[idx] if idx < len(cells) and cells[idx] else cells[0]
    return table


class TrayApp:
    def __init__(self, server, launcher, state, ui_port):
        self.server = server
        self.launcher = launcher
        self.state = state
        self.ui_port = ui_port
        self.nid = None
        self.hwnd = None
        self.proc_ref = None
        self.wndclass = None
        self.callback_msg = TRAY_CALLBACK

    # ---------- ventana ----------

    def wndproc(self, hwnd, msg, wp, lp):
        if msg == self.callback_msg:
            if lp in (WM_RBUTTONUP, 0x0204):  # WM_RBUTTONUP / WM_RBUTTONDOWN
                self.show_menu()
            elif lp == WM_LBUTTONUP:
                webbrowser.open(f"http://{local_ip()}:{self.engine_port()}")
            return 0
        if msg == WM_DESTROY:
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd, msg, wp, lp)

    def engine_port(self):
        return self.state.snapshot().get("port") or 18888

    def current_model_ids(self):
        """Id + nombres del modelo cargado (propio o externo en el puerto)."""
        import json
        import urllib.request
        snap = self.state.snapshot()
        ids = []
        if snap["phase"] in ("starting", "ready") and snap.get("model_id"):
            ids.append(snap["model_id"])
        port = snap.get("port") or 18888
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=1) as r:
                data = json.load(r).get("data", [])
                if data:
                    ids.append(data[0].get("id"))
        except Exception:
            pass
        import server
        for mid in ids:
            for e in server.load_catalog()["engines"]:
                for m in e["models"]:
                    if m["id"] == mid or m.get("model_id") == mid:
                        return m["id"], e["name"], m["name"]
        return (ids[0] if ids else None), None, None

    def create_window(self):
        self.proc_ref = WNDPROC(self.wndproc)
        wc = ctypes.Structure  # placeholder
        class WNDCLASSEXW(ctypes.Structure):
            _fields_ = [
                ("cbSize", wt.UINT), ("style", wt.UINT),
                ("lpfnWndProc", ctypes.c_void_p), ("cbClsExtra", ctypes.c_int),
                ("cbWndExtra", ctypes.c_int), ("hInstance", wt.HINSTANCE),
                ("hIcon", wt.HANDLE), ("hCursor", wt.HANDLE),
                ("hbrBackground", wt.HBRUSH), ("lpszMenuName", wt.LPCWSTR),
                ("lpszClassName", wt.LPCWSTR), ("hIconSm", wt.HANDLE),
            ]
        self.wndclass = WNDCLASSEXW()
        self.wndclass.cbSize = ctypes.sizeof(WNDCLASSEXW)
        self.wndclass.lpfnWndProc = ctypes.cast(self.proc_ref, ctypes.c_void_p)
        self.wndclass.lpszClassName = "DNXLLMLauncherTray"
        user32.RegisterClassExW(ctypes.byref(self.wndclass))
        self.hwnd = user32.CreateWindowExW(
            0, "DNXLLMLauncherTray", "dnx-tray", 0, 0, 0, 0, 0,
            None, None, None, None)

    # ---------- bandeja ----------

    def add_tray(self):
        hicon = user32.LoadImageW(None, icon_path(), IMAGE_ICON, 0, 0, LR_LOADFROMFILE) \
            if icon_path() else user32.LoadImageW(None, IDI_APPLICATION, IMAGE_ICON, 0, 0, 0)
        self.nid = NOTIFYICONDATAW()
        self.nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        self.nid.hWnd = self.hwnd
        self.nid.uID = 1
        self.nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        self.nid.uCallbackMessage = self.callback_msg
        self.nid.hIcon = hicon
        self.nid.szTip = "DNX LLM Launcher"
        ok = shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(self.nid))
        if not ok:
            raise RuntimeError(f"Shell_NotifyIcon fallo err={ctypes.GetLastError()}")

    def set_tip(self, text):
        if not self.nid:
            return
        self.nid.szTip = text[:127]
        shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(self.nid))

    def remove_tray(self):
        if self.nid:
            shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(self.nid))
            self.nid = None

    # ---------- menu ----------

    def show_menu(self):
        try:
            import server
            server.LOG_DIR.mkdir(parents=True, exist_ok=True)
            with open(server.LOG_DIR / "tray-events.log", "a", encoding="utf-8") as f:
                f.write("right-click -> show_menu\n")
        except Exception:
            pass
        try:
            self._show_menu()
        except Exception:
            import traceback
            try:
                import server
                with open(server.LOG_DIR / "tray-events.log", "a", encoding="utf-8") as f:
                    f.write("EXC: " + traceback.format_exc() + "\n")
            except Exception:
                pass

    def _show_menu(self):
        menu = user32.CreatePopupMenu()
        items = []
        S = load_strings()

        def tr(key):
            return S.get(key, key)

        def add(text, action, checked=False):
            idx = len(items) + 1
            flags = MF_STRING | (MF_CHECKED if checked else 0)
            user32.AppendMenuW(menu, flags, idx, text)
            items.append((action, checked))
        add(tr("Open app"),
            lambda: webbrowser.open(f"http://127.0.0.1:{self.ui_port}"))
        add(tr("Open engine web"),
            lambda: webbrowser.open(f"http://{local_ip()}:{self.engine_port()}"))
        add(tr("Open chat"), lambda: webbrowser.open(
            f"http://{local_ip()}:{self.ui_port}/chat.html"))
        user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        cur, _, _ = self.current_model_ids()
        import server as _s
        catalog = _s.load_catalog()
        for engine in catalog["engines"]:
            for model in engine["models"]:
                add(f"{engine['name']} › {model['name']}",
                    lambda e=engine["id"], m=model["id"]: self._confirm_switch(e, m),
                    checked=(model["id"] == cur))
        user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        add(tr("Exit"), self.do_exit)

        pt = wt.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        user32.SetForegroundWindow(self.hwnd)
        cmd = user32.TrackPopupMenu(menu, 0x0002 | 0x0100 | 0x0080, pt.x, pt.y, 0, self.hwnd, None)
        try:
            import server
            server.LOG_DIR.mkdir(parents=True, exist_ok=True)
            with open(server.LOG_DIR / "tray-events.log", "a", encoding="utf-8") as f:
                f.write(f"trackPopupMenu cmd={cmd} pos=({pt.x},{pt.y}) err={ctypes.GetLastError()}\n")
        except Exception:
            pass
        if cmd and 0 < cmd <= len(items):
            items[cmd - 1][0]()
        user32.DestroyMenu(menu)

    def do_exit(self):
        EXIT.set()
        self.remove_tray()
        user32.PostQuitMessage(0)

    def _confirm_switch(self, engine_id, model_id):
        """Pregunta antes de cambiar: puede haber una respuesta en curso."""
        if user32.MessageBoxW(0,
                              "Cambiar de motor/modelo detendra la respuesta en curso.\nContinuar?",
                              "DNXLLMLauncher", 0x0004 | 0x0020) != 6:  # IDYES
            return
        self.launcher.switch(engine_id, model_id, self.engine_port())

    # ---------- bucle ----------

    def run(self):
        self.create_window()
        self.add_tray()
        threading.Thread(target=self._watch_tip, daemon=True).start()
        msg = wt.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        return EXIT.is_set()

    def _watch_tip(self):
        while not EXIT.is_set():
            _, ename, mname = self.current_model_ids()
            title = "DNXLLMLauncher" + (f" - {ename} / {mname}" if mname else " - (sin modelo)")
            self.set_tip(title)
            EXIT.wait(2)


def run(server, launcher, state, ui_port):
    app = TrayApp(server, launcher, state, ui_port)
    return app.run()
