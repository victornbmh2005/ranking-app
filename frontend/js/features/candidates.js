import { $, } from "../lib/dom.js";
import { getJSON, postJSON } from "../lib/api.js";
import { setMsg } from "../lib/ui.js";

function youtubeThumb(url) {
  try {
    const u = new URL(url);
    let id = u.searchParams.get("v");
    if (!id && u.hostname.includes("youtu.be")) id = u.pathname.replace("/", "");
    if (!id && u.pathname.includes("/shorts/")) id = u.pathname.split("/shorts/")[1]?.split("/")[0];
    return id ? `https://img.youtube.com/vi/${id}/hqdefault.jpg` : null;
  } catch {
    return null;
  }
}

function syncCandidateForm() {
  const type = $("type")?.value;
  const imageRow = $("imageRow");
  const youtubeRow = $("youtubeRow");

  if (!imageRow || !youtubeRow) return;

  if (type === "IMAGE") {
    imageRow.classList.remove("hidden");
    youtubeRow.classList.add("hidden");
  } else {
    imageRow.classList.add("hidden");
    youtubeRow.classList.remove("hidden");
  }
}

function setupDragDrop() {
  const dz = $("dropzone");
  const fileInput = $("fileInput");
  const preview = $("previewImg");
  const info = $("uploadInfo");

  if (!dz || !fileInput || !preview || !info) return;

  const openPicker = () => fileInput.click();

  dz.addEventListener("click", openPicker);
  dz.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") openPicker();
  });

  dz.addEventListener("dragover", (e) => {
    e.preventDefault();
    dz.classList.add("dragover");
  });

  dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));

  dz.addEventListener("drop", (e) => {
    e.preventDefault();
    dz.classList.remove("dragover");
    const f = e.dataTransfer.files?.[0];
    if (f) handleFile(f);
  });

  fileInput.addEventListener("change", () => {
    const f = fileInput.files?.[0];
    if (f) handleFile(f);
  });

  function handleFile(file) {
    const url = URL.createObjectURL(file);
    preview.src = url;
    preview.classList.remove("hidden");
    info.textContent = `Selecionado: ${file.name} (apenas preview; para salvar, use URL da imagem ou implemente upload no backend)`;
  }
}

async function fetchCandidates() {
  return await getJSON("/candidates");
}

function renderCandidates(items) {
  const list = $("list");
  if (!list) return;

  list.innerHTML = "";

  if (!items.length) {
    list.innerHTML = `<div class="muted">Nenhum candidato ainda.</div>`;
    return;
  }

  for (const it of items) {
    const card = document.createElement("div");
    card.className = "item";

    let thumb = null;
    if (it.type === "IMAGE") thumb = it.image_url;
    if (it.type === "YOUTUBE") thumb = youtubeThumb(it.youtube_url);

    if (thumb) {
      const img = document.createElement("img");
      img.src = thumb;
      img.className = "thumb";
      card.appendChild(img);
    }

    const h3 = document.createElement("h3");
    h3.textContent = it.name;
    card.appendChild(h3);

    list.appendChild(card);
  }
}

async function refreshCandidates() {
  try {
    setMsg("");
    const items = await fetchCandidates();
    renderCandidates(items);
  } catch (e) {
    setMsg(e.message, true);
  }
}

async function onCreateCandidate(e) {
  e.preventDefault();

  try {
    setMsg("");

    const type = $("type").value;
    const name = $("name").value.trim();

    if (!name) throw new Error("Nome obrigatório");

    let payload = { type, name };

    if (type === "IMAGE") {
      const image_url = $("image_url").value.trim();
      if (image_url) payload.image_url = image_url;
      else throw new Error("Para IMAGE, informe uma URL da imagem (ou implemente upload no backend).");
    } else {
      const youtube_url = $("youtube_url").value.trim();
      if (!youtube_url) throw new Error("Para YOUTUBE, informe a URL do YouTube.");
      payload.youtube_url = youtube_url;
    }

    await postJSON("/candidates", payload);

    // limpa
    e.target.reset();
    $("previewImg")?.classList.add("hidden");
    $("uploadInfo") && ($("uploadInfo").textContent = "");

    syncCandidateForm();
    await refreshCandidates();
    setMsg("Candidato criado!");
  } catch (err) {
    setMsg(err.message, true);
  }
}

export function initCandidates() {
  // reage quando trocar pra view candidatos
  window.addEventListener("viewchange", (ev) => {
    if (ev.detail.view === "candidates") {
      syncCandidateForm();
      setupDragDrop();
      refreshCandidates();
    }
  });

  // refresh global
  window.addEventListener("refresh", () => {
    // só recarrega se estiver na tela
    const v = document.querySelector("#view-candidates:not(.hidden)");
    if (v) refreshCandidates();
  });

  $("type")?.addEventListener("change", syncCandidateForm);
  $("createForm")?.addEventListener("submit", onCreateCandidate);
}
