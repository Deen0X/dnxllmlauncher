/* DNX LLM Launcher — UI (vanilla, i18n EN/ES con locales/strings.tsv) */
"use strict";

const state = {
  lang: "en",
  strings: {},
  catalog: null,
  engineId: null,
  modelId: null,
  running: null, // snapshot de /api/status
  live: null,    // métricas en vivo del motor (/api/metrics)
};

// ---------- i18n ----------

function t(key, values) {
  let text = state.strings[state.lang] && state.strings[state.lang][key];
  if (text === undefined) text = state.strings.en && state.strings.en[key];
  if (text === undefined) text = key;
  if (values) {
    for (const [k, v] of Object.entries(values)) {
      text = text.split("%" + k + "%").join(v);
    }
  }
  return text;
}

function applyI18n() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.getAttribute("data-i18n"));
  });
  renderStatusChip();
  renderEngines();
  renderModels();
}

async function loadStrings() {
  const res = await fetch("locales/strings.tsv", { cache: "no-store" });
  const text = await res.text();
  const lines = text.replace(/^\uFEFF/, "").split(/\r?\n/).filter((l) => l.trim());
  const header = lines[0].split("\t").map((c) => c.replace(/^"|"$/g, "").split("|")[0]);
  state.strings = { en: {}, es: {} };
  for (const line of lines.slice(1)) {
    const cells = line.split("\t").map((c) => c.replace(/^"|"$/g, ""));
    if (cells[0]) state.strings.en[cells[0]] = cells[0];
    if (cells[1]) state.strings.es[cells[0]] = cells[1];
  }
  void header;
}

// ---------- datos ----------

async function loadCatalog() {
  const res = await fetch("api/catalog", { cache: "no-store" });
  state.catalog = await res.json();
  if (!state.engineId) state.engineId = state.catalog.engines[0].id;
  if (!state.modelId) state.modelId = state.catalog.engines[0].models[0].id;
}

function currentEngine() {
  return state.catalog.engines.find((e) => e.id === state.engineId) || state.catalog.engines[0];
}

function currentModel() {
  const e = currentEngine();
  return e.models.find((m) => m.id === state.modelId) || e.models[0];
}

// ---------- render ----------

function renderEngines() {
  const box = document.getElementById("engine-list");
  box.textContent = "";
  if (!state.catalog) return;
  for (const engine of state.catalog.engines) {
    const btn = document.createElement("button");
    btn.className = "option";
    btn.setAttribute("role", "radio");
    btn.setAttribute("aria-checked", String(engine.id === state.engineId));
    const body = document.createElement("span");
    body.className = "opt-body";
    const name = document.createElement("span");
    name.className = "opt-name";
    name.textContent = engine.name;
    const meta = document.createElement("span");
    meta.className = "opt-meta";
    meta.textContent = engine.version || "";
    body.append(name, meta);
    btn.append(body);
    btn.addEventListener("click", () => {
      state.engineId = engine.id;
      state.modelId = engine.models[0].id;
      renderEngines();
      renderModels();
    });
    box.appendChild(btn);
  }
}

function renderModels() {
  const box = document.getElementById("model-list");
  box.textContent = "";
  if (!state.catalog) return;
  const engine = currentEngine();
  for (const model of engine.models) {
    const btn = document.createElement("button");
    btn.className = "option";
    btn.setAttribute("role", "radio");
    btn.setAttribute("aria-checked", String(model.id === state.modelId));
    const body = document.createElement("span");
    body.className = "opt-body";
    const name = document.createElement("span");
    name.className = "opt-name";
    name.textContent = model.name;
    const meta = document.createElement("span");
    meta.className = "opt-meta";
    const ref = model.reference || {};
    meta.textContent = [model.quant, model.size_gb ? model.size_gb + " GB" : null]
      .filter(Boolean).join(" · ");
    body.append(name, meta);
    const speed = document.createElement("span");
    speed.className = "opt-speed";
    const mrec = (state.metricsAll || {})[engine.id + "/" + model.id];
    if (mrec && mrec.n) {
      speed.textContent = t("average") + " " + (mrec.sum / mrec.n).toFixed(1) +
        " · " + t("max") + " " + mrec.max.toFixed(1);
    } else {
      speed.textContent = "—";
    }
    btn.append(body, speed);
    btn.addEventListener("click", () => {
      state.modelId = model.id;
      renderModels();
    });
    box.appendChild(btn);
  }
}

function renderStatusChip() {
  const chip = document.getElementById("status-chip");
  const phase = state.running ? state.running.phase : "stopped";
  chip.dataset.phase = phase;
  const labels = { stopped: "Stopped", starting: "Starting", ready: "Ready", error: "Error" };
  chip.textContent = t(labels[phase] || phase);
  const busy = phase === "starting" || phase === "ready";
  document.getElementById("btn-launch").disabled = busy;
  document.getElementById("btn-stop").disabled = !busy;
}

function renderStatus() {
  const r = state.running;
  const engine = r && r.engine_id ? state.catalog.engines.find((e) => e.id === r.engine_id) : null;
  const model = engine && r.model_id ? engine.models.find((m) => m.id === r.model_id) : null;
  document.getElementById("st-port").textContent = r && r.port ? r.port : "—";
  const m = state.live;
  const live = !!(m && m.available);
  const cur = live && m.tok_s ? m.tok_s : null;
  const mean = live && m.tok_s_mean ? m.tok_s_mean : null;
  const max = m && m.max_tok_s ? m.max_tok_s : null;
  document.getElementById("st-speed").textContent = cur ? cur.toFixed(1) + " tok/s" : "—";
  document.getElementById("st-avg").textContent = mean ? mean.toFixed(1) + " tok/s" : "—";
  document.getElementById("st-max").textContent = max ? max.toFixed(1) + " tok/s" : "—";
  const base = engine && engine.launch && engine.launch.api_base
    ? engine.launch.api_base.replace("18888", String(r.port || 18888)) : "—";
  document.getElementById("st-api").textContent = base;
}

async function refreshStatus() {
  try {
    const res = await fetch("api/status", { cache: "no-store" });
    state.running = await res.json();
  } catch {
    /* servidor caído: mantener lo último */
  }
  try {
    const eng = currentEngine();
    const portEl = document.getElementById("port");
    const port = portEl && portEl.value ? portEl.value : "";
    const res = await fetch(`api/metrics?engine_id=${encodeURIComponent(eng ? eng.id : "")}&port=${encodeURIComponent(port)}&sel=${encodeURIComponent(state.modelId || "")}`,
                            { cache: "no-store" });
    state.live = await res.json();
  } catch {
    state.live = { available: false };
  }
  try {
    const res = await fetch("api/metrics/all", { cache: "no-store" });
    state.metricsAll = await res.json();
  } catch { /* noop */ }
  renderStatusChip();
  renderStatus();
  renderModels();
  updateWebHref();
}

async function refreshLogs() {
  try {
    const res = await fetch("api/logs?n=60", { cache: "no-store" });
    const data = await res.json();
    const box = document.getElementById("logs");
    box.textContent = data.lines && data.lines.length ? data.lines.join("\n") : t("No logs yet");
    box.scrollTop = box.scrollHeight;
  } catch { /* noop */ }
}

// ---------- acciones ----------

function setMsg(text, cls) {
  const el = document.getElementById("launch-msg");
  el.textContent = text;
  el.className = "msg" + (cls ? " " + cls : "");
}

async function launch() {
  const port = parseInt(document.getElementById("port").value, 10);
  if (!(port >= 1024 && port <= 65535)) {
    setMsg(t("Port must be between 1024 and 65535"), "error");
    return;
  }
  const engine = currentEngine();
  const model = currentModel();
  setMsg(t("Waiting for the engine to be ready..."));
  try {
    const res = await fetch("api/launch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ engine_id: engine.id, model_id: model.id, port }),
    });
    const data = await res.json();
    if (data.ok) {
      setMsg(t("Engine launched"), "ok");
    } else {
      setMsg(data.message || t("Launch failed"), "error");
    }
  } catch {
    setMsg(t("Launch failed"), "error");
  }
  await refreshStatus();
}

async function stop() {
  try {
    const res = await fetch("api/stop", { method: "POST" });
    const data = await res.json();
    setMsg(data.ok ? t("Engine stopped") : (data.message || t("Launch failed")), data.ok ? "ok" : "error");
  } catch {
    setMsg(t("Launch failed"), "error");
  }
  await refreshStatus();
}

// ---------- tema e idioma ----------

function applyTheme() {
  const theme = localStorage.getItem("dnx-launcher-theme") ||
    (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  document.documentElement.dataset.theme = theme;
}

document.getElementById("btn-theme").addEventListener("click", () => {
  const cur = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
  const next = cur === "dark" ? "light" : "dark";
  localStorage.setItem("dnx-launcher-theme", next);
  applyTheme();
});

document.getElementById("btn-lang").addEventListener("click", () => {
  state.lang = state.lang === "es" ? "en" : "es";
  localStorage.setItem("dnx-launcher-lang", state.lang);
  applyI18n();
});

document.getElementById("btn-launch").addEventListener("click", launch);
document.getElementById("btn-stop").addEventListener("click", stop);
document.getElementById("btn-reset-metrics").addEventListener("click", async () => {
  try { await fetch("api/metrics/reset", { method: "POST", cache: "no-store" }); } catch { /* noop */ }
  await refreshStatus();
});
document.getElementById("btn-quit").addEventListener("click", async () => {
  try { await fetch("api/quit", { method: "POST" }); } catch { /* el servidor cae */ }
  setMsg(t("Engine stopped"), "ok");
});

function webUrl() {
  const port = (state.running && state.running.port) ||
    parseInt(document.getElementById("port").value, 10) || 18888;
  const host = location.hostname || "127.0.0.1";
  return `http://${host}:${port}`;
}

function updateWebHref() {
  document.getElementById("btn-web").setAttribute("href", webUrl());
}

document.getElementById("btn-web").addEventListener("click", async (ev) => {
  const url = webUrl();
  document.getElementById("btn-web").setAttribute("href", url);
  try {
    const res = await fetch("api/probe?port=" + (state.running && state.running.port
      ? state.running.port
      : parseInt(document.getElementById("port").value, 10) || 18888), { cache: "no-store" });
    const data = await res.json();
    if (!data.reachable) {
      ev.preventDefault();
      setMsg(t("No interface at %URL%", { URL: url }), "error");
    }
  } catch {
    /* si el probe falla, dejamos que el enlace haga su curso */
  }
});
document.getElementById("port").addEventListener("change", updateWebHref);
document.getElementById("btn-copy").addEventListener("click", async () => {
  const text = document.getElementById("st-api").textContent;
  if (!text || text === "—") return;
  try {
    await navigator.clipboard.writeText(text);
    setMsg(t("Copied"), "ok");
    setTimeout(() => setMsg(""), 1500);
  } catch { /* noop */ }
});

// ---------- arranque ----------

async function init() {
  state.lang = localStorage.getItem("dnx-launcher-lang") ||
    ((navigator.language || "en").startsWith("es") ? "es" : "en");
  applyTheme();
  await loadStrings();
  await loadCatalog();
  applyI18n();
  updateWebHref();
  await refreshStatus();
  await refreshLogs();
  setInterval(refreshStatus, 2000);
  setInterval(refreshLogs, 3000);
}

init();
