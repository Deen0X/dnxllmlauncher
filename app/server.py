#!/usr/bin/env python3
"""DNX LLM Launcher — backend local (solo stdlib).

Sirve la UI estatica y una API JSON para lanzar/parar motores de LLM
(Strata, PolyStrata, Basalt, Magnitude) con sus modelos y parametros.
"""
import argparse
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if getattr(sys, "frozen", False):
    # Ejecutable empaquetado: la configuración vive junto al .exe; los
    # activos (static/) van empaquetados dentro.
    CONFIG_DIR = Path(sys.executable).resolve().parent
    ASSET_DIR = Path(getattr(sys, "_MEIPASS", CONFIG_DIR))
else:
    CONFIG_DIR = ROOT
    ASSET_DIR = ROOT
STATIC = ASSET_DIR / "static"
LOCALES = CONFIG_DIR / "locales"
CATALOG_PATH = CONFIG_DIR / "catalog.json"
LOG_DIR = CONFIG_DIR / "logs"

DEFAULT_UI_PORT = 18890
DEFAULT_ENGINE_PORT = 18888
READY_TIMEOUT = 900  # segundos esperando a que el motor este listo

TASKKILL = "taskkill"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def load_catalog():
    with open(CATALOG_PATH, encoding="utf-8") as f:
        return json.load(f)


def api_ready(port):
    try:
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/models",
            headers={"User-Agent": "dnx-llm-launcher"},
        )
        with urllib.request.urlopen(req, timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def port_free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("0.0.0.0", port))
            return True
        except OSError:
            return False


class EngineRun:
    """Estado del unico motor que puede estar corriendo."""

    def __init__(self):
        self.lock = threading.RLock()
        self.engine_id = None
        self.model_id = None
        self.port = None
        self.pids = []
        self.log_path = None
        self.started_at = None
        self.phase = "stopped"  # stopped | starting | ready | error
        self.message = ""
        self.model_api_id = None

    def snapshot(self):
        with self.lock:
            return {
                "engine_id": self.engine_id,
                "model_id": self.model_id,
                "port": self.port,
                "phase": self.phase,
                "message": self.message,
                "started_at": self.started_at,
                "uptime": (time.time() - self.started_at) if (self.phase in ("starting", "ready") and self.started_at) else 0,
                "pids": list(self.pids),
                "model_api_id": self.model_api_id,
            }


RUN = EngineRun()


class Launcher:
    def __init__(self):
        self.thread = None
        self.stop_event = threading.Event()

    # ---------- ciclo de vida ----------

    def is_running(self):
        with RUN.lock:
            return RUN.phase in ("starting", "ready")

    def launch(self, engine_id, model_id, port):
        if self.is_running():
            return False, "An engine is already running"
        catalog = load_catalog()
        engine = next((e for e in catalog["engines"] if e["id"] == engine_id), None)
        if not engine:
            return False, f"Unknown engine: {engine_id}"
        model = next((m for m in engine["models"] if m["id"] == model_id), None)
        if not model:
            return False, f"Unknown model for engine {engine_id}: {model_id}"
        # Magnitude usa su proxy fijo en 18888.
        if engine.get("kind") == "magnitude" and port != DEFAULT_ENGINE_PORT:
            port = DEFAULT_ENGINE_PORT
        if not port_free(port):
            return False, f"Port {port} is already in use"
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        log_path = LOG_DIR / f"{stamp}_{engine_id}_{model_id}.log"
        with RUN.lock:
            RUN.engine_id = engine_id
            RUN.model_id = model_id
            RUN.port = port
            RUN.pids = []
            RUN.log_path = str(log_path)
            RUN.started_at = time.time()
            RUN.phase = "starting"
            RUN.message = "Starting engine..."
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._run_engine, args=(engine, model, port, log_path), daemon=True)
        self.thread.start()
        return True, "Engine launched"

    def stop(self):
        if not self.is_running():
            return False, "No engine is running"
        self.stop_event.set()
        self._kill_pids()
        with RUN.lock:
            RUN.phase = "stopped"
            RUN.message = "Engine stopped"
            RUN.pids = []
            RUN.model_api_id = None
        log("engine stopped")
        return True, "Engine stopped"

    def switch(self, engine_id, model_id, port):
        """Descarga el modelo actual y carga el nuevo."""
        if self.is_running():
            self.stop()
            for _ in range(30):  # esperar a que el puerto se libere
                if port_free(port):
                    break
                time.sleep(1)
        return self.launch(engine_id, model_id, port)

    # ---------- interno ----------

    def _kill_pids(self):
        with RUN.lock:
            pids = list(RUN.pids)
            RUN.pids = []
        for pid in pids:
            try:
                subprocess.run([TASKKILL, "/PID", str(pid), "/T", "/F"],
                               capture_output=True, timeout=15)
            except Exception as exc:
                log(f"taskkill {pid} fallo: {exc}")

    def _spawn(self, cmd, env, cwd, log_file):
        log_file.write(f"\n$ {' '.join(cmd)}\n")
        log_file.flush()
        p = subprocess.Popen(
            cmd, cwd=str(cwd), env=env,
            stdout=log_file, stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
        )
        with RUN.lock:
            RUN.pids.append(p.pid)
        return p

    def _run_engine(self, engine, model, port, log_path):
        launch = engine.get("launch", {})
        try:
            with open(log_path, "w", encoding="utf-8") as log_file:
                if launch.get("mode") == "multi_step":
                    self._run_steps(engine, launch, model, port, log_file)
                    return
                cmd = self._build_cmd(engine, model, port)
                env = self._build_env(engine, model)
                p = self._spawn(cmd, env, launch.get("cwd", ROOT), log_file)
                if not self._wait_ready(port):
                    raise RuntimeError("engine not ready in time")
                self._fetch_model_api_id(port)
                with RUN.lock:
                    RUN.phase = "ready"
                    RUN.message = "Engine ready"
                # vigilar hasta que pare el usuario
                p.wait()
                with RUN.lock:
                    if RUN.phase == "ready":
                        RUN.phase = "error"
                        RUN.message = "engine process exited"
        except Exception as exc:
            log(f"launch error: {exc}")
            with RUN.lock:
                RUN.phase = "error"
                RUN.message = str(exc)
            self._kill_pids()

    def _run_steps(self, engine, launch, model, port, log_file):
        env = self._build_env(engine, model)
        steps = launch.get("steps", [])
        for i, step in enumerate(steps):
            if self.stop_event.is_set():
                return
            cli = engine.get("cli", "")
            raw = [step.get("cmd", "{cli}")] + step.get("args", [])
            full = []
            for a in raw:
                if a == "{cli}":
                    full.append(cli)
                else:
                    full.append(a.replace("{model_id}", model.get("model_id", "")))
            ready_url = step.get("ready_url")
            if step.get("background"):
                self._spawn(full, env, engine.get("launch", {}).get("cwd", ROOT), log_file)
                if ready_url:
                    ok = self._wait_url(ready_url)
                    if not ok:
                        raise RuntimeError(f"step {i+1} not ready: {ready_url}")
            else:
                log_file.write(f"\n$ {' '.join(full)}\n")
                log_file.flush()
                r = subprocess.run(full, cwd=engine.get("launch", {}).get("cwd", ROOT),
                                   env=env, capture_output=True, text=True, timeout=120)
                log_file.write(r.stdout or "")
                log_file.write(r.stderr or "")
                if r.returncode != 0:
                    raise RuntimeError(f"step {i+1} fallo rc={r.returncode}")
        with RUN.lock:
            RUN.phase = "ready"
            RUN.message = "Engine ready"
        self._fetch_model_api_id(RUN.port)
        self._wait_forever()

    def _fetch_model_api_id(self, port):
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/models",
                                         headers={"User-Agent": "dnx-llm-launcher"})
            with urllib.request.urlopen(req, timeout=3) as r:
                data = json.load(r).get("data", [])
                if data:
                    with RUN.lock:
                        RUN.model_api_id = data[0].get("id")
        except Exception:
            pass

    def _wait_forever(self):
        while not self.stop_event.is_set():
            time.sleep(2)
        self._kill_pids()

    def _build_cmd(self, engine, model, port):
        launch = engine.get("launch", {})
        runner = launch.get("runner") or engine.get("exe")
        args = []
        for a in launch.get("args_template", []):
            a = a.replace("{server_script}", launch.get("server_script", ""))
            a = a.replace("{config}", model.get("config", ""))
            a = a.replace("{port}", str(port))
            args.append(a)
        return [runner] + args

    def _build_env(self, engine, model):
        env = dict(os.environ)
        env.update(engine.get("launch", {}).get("env", {}))
        env.update(model.get("env", {}))
        env.setdefault("PYTHONUTF8", "1")
        return env

    def _wait_ready(self, port):
        return self._wait_url(f"http://127.0.0.1:{port}/v1/models")

    def _wait_url(self, url, timeout=READY_TIMEOUT):
        deadline = time.time() + timeout
        while time.time() < deadline and not self.stop_event.is_set():
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "dnx-llm-launcher"})
                with urllib.request.urlopen(req, timeout=3) as r:
                    if r.status == 200:
                        return True
            except Exception:
                pass
            with RUN.lock:
                if RUN.phase == "error":
                    return False
            time.sleep(3)
        return False


LAUNCHER = Launcher()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        kwargs["directory"] = str(STATIC)
        super().__init__(*args, **kwargs)

    def log_message(self, fmt, *args):  # silencio access log
        pass

    def _send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/catalog":
            return self._send_json(200, load_catalog())
        if path == "/api/status":
            return self._send_json(200, RUN.snapshot())
        if path == "/api/probe":
            qs = self.path.split("?", 1)[1] if "?" in self.path else ""
            port = 0
            for part in qs.split("&"):
                if part.startswith("port="):
                    port = int(part[5:] or 0)
            reachable = False
            status = None
            if port:
                try:
                    req = urllib.request.Request(f"http://127.0.0.1:{port}/",
                                                 headers={"User-Agent": "dnx-llm-launcher"})
                    with urllib.request.urlopen(req, timeout=2) as r:
                        reachable = True
                        status = r.status
                except urllib.error.HTTPError as exc:
                    reachable = True
                    status = exc.code
                except Exception:
                    pass
            return self._send_json(200, {"reachable": reachable, "status": status})
        if path == "/api/logs":
            qs = self.path.split("?", 1)[1] if "?" in self.path else ""
            n = 80
            for part in qs.split("&"):
                if part.startswith("n="):
                    n = max(1, min(500, int(part[2:] or 80)))
            with RUN.lock:
                log_path = RUN.log_path
            lines = []
            if log_path and Path(log_path).exists():
                with open(log_path, encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()[-n:]
            return self._send_json(200, {"lines": lines, "log_path": log_path})
        if path == "/locales/strings.tsv":
            p = LOCALES / "strings.tsv"
            if p.exists():
                data = p.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/tab-separated-values; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            return self._send_json(404, {"error": "strings.tsv missing"})
        return super().do_GET()

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        try:
            body = self._read_json()
        except Exception:
            return self._send_json(400, {"error": "invalid JSON"})
        if path == "/api/launch":
            port = int(body.get("port") or DEFAULT_ENGINE_PORT)
            if not (1024 <= port <= 65535):
                return self._send_json(400, {"error": f"Port {port} fuera de rango"})
            ok, msg = LAUNCHER.launch(body.get("engine_id"), body.get("model_id"), port)
            return self._send_json(200 if ok else 409, {"ok": ok, "message": msg})
        if path == "/api/switch":
            port = int(body.get("port") or (RUN.snapshot()["port"] or DEFAULT_ENGINE_PORT))
            ok, msg = LAUNCHER.switch(body.get("engine_id"), body.get("model_id"), port)
            return self._send_json(200 if ok else 409, {"ok": ok, "message": msg})
        if path == "/api/stop":
            ok, msg = LAUNCHER.stop()
            return self._send_json(200 if ok else 409, {"ok": ok, "message": msg})
        if path == "/api/chat":
            return self._proxy_chat()
        return self._send_json(404, {"error": "not found"})

    def _proxy_chat(self):
        """Reenvía el chat al motor activo en streaming (SSE)."""
        import http.client
        with RUN.lock:
            port = RUN.port or DEFAULT_ENGINE_PORT
            phase = RUN.phase
        if phase != "ready":
            return self._send_json(409, {"error": "no engine ready"})
        body = self._read_json()
        try:
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=900)
            conn.request("POST", "/v1/chat/completions",
                         body=json.dumps(body),
                         headers={"Content-Type": "application/json",
                                  "Accept": "text/event-stream"})
            r = conn.getresponse()
            self.send_response(r.status)
            self.send_header("Content-Type", r.getheader("Content-Type", "text/event-stream"))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            while True:
                chunk = r.read(256)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
            conn.close()
        except Exception as exc:
            log(f"chat error: {exc}")


def main():
    ap = argparse.ArgumentParser(description="DNX LLM Launcher backend")
    ap.add_argument("--port", type=int, default=DEFAULT_UI_PORT, help="puerto de la UI (por defecto %(default)s)")
    ap.add_argument("--no-systray", action="store_true", help="sin icono en la bandeja")
    args = ap.parse_args()
    server = ThreadingHTTPServer(("0.0.0.0", args.port), Handler)
    log(f"DNX LLM Launcher en http://0.0.0.0:{args.port} (UI) — catalogo en {CATALOG_PATH.name}")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    systray_ok = False
    if not args.no_systray:
        try:
            import systray as dnx_systray
            threading.Thread(target=dnx_systray.run, args=(server, LAUNCHER, RUN, args.port), daemon=True).start()
            systray_ok = True
            log("icono de bandeja activo")
        except Exception as exc:
            log(f"systray desactivado (instala pystray+pillow): {exc}")
    try:
        while True:
            time.sleep(1)
            if systray_ok and not dnx_systray.alive():
                break
    except KeyboardInterrupt:
        pass
    server.shutdown()
    log("launcher finalizado")


if __name__ == "__main__":
    main()
