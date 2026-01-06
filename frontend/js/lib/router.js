import { $ } from "./dom.js";

let currentView = "home";

export function showView(view) {
  currentView = view;

  const titles = { home: "Início", candidates: "Candidatos", tournaments: "Campeonatos" };
  $("pageTitle").textContent = titles[view] || "Ranking";

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.view === view);
  });

  document.querySelectorAll(".view").forEach((v) => v.classList.add("hidden"));
  const target = $(`view-${view}`);
  if (target) target.classList.remove("hidden");

  // evento para features reagirem
  window.dispatchEvent(new CustomEvent("viewchange", { detail: { view } }));
}

export function getCurrentView() {
  return currentView;
}

export function initRouter() {
  // clique na sidebar
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => showView(btn.dataset.view));
  });

  // botões de jump (home)
  document.querySelectorAll("[data-jump]").forEach((btn) => {
    btn.addEventListener("click", () => showView(btn.dataset.jump));
  });

  // botão atualizar do topo
  const refresh = $("btnRefresh");
  if (refresh) {
    refresh.addEventListener("click", () => {
      window.dispatchEvent(new CustomEvent("refresh"));
    });
  }

  // view inicial
  showView("home");
}
