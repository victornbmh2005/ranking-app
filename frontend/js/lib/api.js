export const API = "http://localhost:8000";

export async function apiPing() {
  try {
    const r = await fetch(`${API}/candidates`);
    return r.ok;
  } catch {
    return false;
  }
}

export async function getJSON(path) {
  const res = await fetch(`${API}${path}`);
  if (!res.ok) throw new Error(`Erro em ${path}`);
  return await res.json();
}

export async function postJSON(path, body) {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const txt = await res.text().catch(() => "");
    throw new Error(txt || `Erro ao POST em ${path}`);
  }
  return await res.json().catch(() => ({}));
}
