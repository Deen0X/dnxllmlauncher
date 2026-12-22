/* Chat mínimo contra el motor activo (streaming SSE vía /api/chat). */
"use strict";

const state = { lang: "en", strings: {} };

function t(key) {
  return (state.strings[state.lang] && state.strings[state.lang][key]) || key;
}

async function loadStrings() {
  const res = await fetch("locales/strings.tsv", { cache: "no-store" });
  const lines = (await res.text()).replace(/^﻿/, "").split(/\r?\n/).filter((l) => l.trim());
  state.strings = { en: {}, es: {} };
  for (const line of lines.slice(1)) {
    const cells = line.split("\t").map((c) => c.replace(/^"|"$/g, ""));
    if (cells[0]) state.strings.en[cells[0]] = cells[0];
    if (cells[1]) state.strings.es[cells[0]] = cells[1];
  }
  state.lang = localStorage.getItem("dnx-launcher-lang") ||
    ((navigator.language || "en").startsWith("es") ? "es" : "en");
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.getAttribute("data-i18n")); });
}

async function refreshModel() {
  try {
    const res = await fetch("api/status", { cache: "no-store" });
    const s = await res.json();
    const names = { stopped: "—", starting: "…", ready: s.model_api_id || "✓", error: "✗" };
    document.getElementById("chat-model").textContent = s.phase === "ready" ? (s.model_api_id || "✓") : "—";
    void names;
  } catch { /* noop */ }
}

function addBubble(text, cls) {
  const div = document.createElement("div");
  div.className = "bubble" + (cls ? " " + cls : "");
  div.textContent = text;
  document.getElementById("chat-log").appendChild(div);
  div.scrollIntoView({ block: "end" });
  return div;
}

document.getElementById("chat-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const input = document.getElementById("chat-input");
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  addBubble(text, "user");
  const out = addBubble("");
  try {
    const res = await fetch("api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: [{ role: "user", content: text }], stream: true }),
    });
    const reader = res.body.getReader();
    const dec = new TextDecoder();
    let buf = "";
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      let idx;
      while ((idx = buf.indexOf("\n")) >= 0) {
        const line = buf.slice(0, idx).trim();
        buf = buf.slice(idx + 1);
        if (!line.startsWith("data:")) continue;
        const payload = line.slice(5).trim();
        if (payload === "[DONE]") continue;
        try {
          const j = JSON.parse(payload);
          const delta = j.choices && j.choices[0] && j.choices[0].delta && j.choices[0].delta.content;
          if (delta) out.textContent += delta;
        } catch { /* línea parcial */ }
      }
    }
  } catch {
    out.textContent += " (error de conexión)";
  }
});

(async () => { await loadStrings(); await refreshModel(); setInterval(refreshModel, 3000); })();
