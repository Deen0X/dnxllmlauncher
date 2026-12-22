"""Icono de bandeja (systray) para DNX LLM Launcher.

Dependencias opcionales: pystray + Pillow. Si faltan, el launcher
sigue funcionando solo con la UI web.
"""
import os
import threading
import webbrowser
from pathlib import Path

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


def icon_file():
    """Icono opcional junto al ejecutable: <nombre>.ico o <nombre>.png."""
    import sys
    import server
    stem = Path(sys.executable).stem
    for ext in (".ico", ".png"):
        p = server.CONFIG_DIR / (stem + ext)
        if p.exists():
            return p
    return None


def make_icon():
    from PIL import Image, ImageDraw
    p = icon_file()
    if p:
        img = Image.open(p).convert("RGBA")
        if max(img.size) > 64:
            img = img.resize((64, 64), Image.LANCZOS)
        return img
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    accent = (0, 120, 212, 255)
    d.rounded_rectangle([8, 8, 56, 56], radius=12, outline=accent, width=5)
    d.rounded_rectangle([26, 26, 38, 38], radius=4, outline=accent, width=4)
    return img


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


def run(server, launcher, state, ui_port):
    """Bloquea en el bucle del icono; se llama desde un hilo."""
    import pystray
    from pystray import MenuItem

    S = load_strings()
    catalog = launcher_catalog()

    def current_model_id():
        return state.snapshot().get("model_id")

    def open_interface(icon, item):
        port = state.snapshot().get("port") or 18888
        webbrowser.open(f"http://{local_ip()}:{port}")

    def open_chat(icon, item):
        webbrowser.open(f"http://{local_ip()}:{ui_port}/chat.html")

    def switch_model(engine_id, model_id):
        def action(icon, item):
            port = state.snapshot().get("port") or 18888
            launcher.switch(engine_id, model_id, port)
        return action

    def exit_(icon, item):
        EXIT.set()
        icon.visible = False
        server.shutdown()

    items = [
        MenuItem(S("Open interface"), open_interface),
        MenuItem(S("Open chat"), open_chat),
        pystray.Menu.SEPARATOR,
    ]
    for engine in catalog["engines"]:
        for model in engine["models"]:
            items.append(MenuItem(
                f"{engine['name']} › {model['name']}",
                switch_model(engine["id"], model["id"]),
                checked=lambda m=model["id"]: current_model_id() == m,
            ))
    items += [pystray.Menu.SEPARATOR, MenuItem(S("Exit"), exit_)]

    icon = pystray.Icon("dnx-llm-launcher", make_icon(), "DNX LLM Launcher", pystray.Menu(*items))
    # mantener el tooltip al dia con el modelo cargado
    threading.Thread(target=_watch_title, args=(icon, state), daemon=True).start()
    icon.run()


def launcher_catalog():
    import json
    import server
    with open(server.CATALOG_PATH, encoding="utf-8") as f:
        return json.load(f)


def _watch_title(icon, state):
    catalog = launcher_catalog()
    while not EXIT.is_set():
        snap = state.snapshot()
        mid = snap.get("model_id")
        name = ""
        if snap["phase"] in ("starting", "ready") and mid:
            for e in catalog["engines"]:
                for m in e["models"]:
                    if m["id"] == mid:
                        name = m["name"]
        title = "DNX LLM Launcher" + (f" — {name}" if name else "")
        try:
            icon.title = title
        except Exception:
            pass
        EXIT.wait(2)


def alive():
    return not EXIT.is_set()
