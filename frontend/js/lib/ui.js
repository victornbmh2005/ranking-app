import { $ } from "./dom.js";

export function setMsg(text, isError = false) {
  const el = $("msg");
  if (!el) return;
  el.textContent = text || "";
  el.style.color = isError ? "#fecaca" : "rgba(231,233,238,.75)";
}

export function setTMsg(text, isError = false) {
  const el = $("t_msg");
  if (!el) return;
  el.textContent = text || "";
  el.style.color = isError ? "#fecaca" : "rgba(231,233,238,.75)";
}

export function setApiStatus(ok) {
  const el = $("apiStatus");
  if (!el) return;
  el.textContent = ok ? "API: online" : "API: offline";
  el.style.borderColor = ok ? "rgba(34,197,94,.45)" : "rgba(239,68,68,.45)";
  el.style.color = ok ? "rgba(187,247,208,.9)" : "rgba(254,202,202,.9)";
}
