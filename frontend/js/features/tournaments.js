import { $ } from "../lib/dom.js";
import { getJSON, postJSON } from "../lib/api.js";
import { setTMsg } from "../lib/ui.js";

// ✅ Agora a chave full screen fica em tournament.html
const TOURNAMENT_PAGE = "./tournament.html";

let activeTournament = null; // ainda usado só para consistência (não abre painel)
let rounds = []; // não usado aqui (vai pra tournament-page.js)

async function fetchTournaments() {
  return await getJSON("/tournaments");
}

function renderTournaments(items) {
  const box = $("t_list");
  if (!box) return;

  box.innerHTML = "";

  if (!items.length) {
    box.innerHTML = `<div class="muted">Nenhum campeonato ainda.</div>`;
    return;
  }

  items.forEach((t) => {
    const card = document.createElement("div");
    card.className = "item";
    card.innerHTML = `<h3>${t.name}</h3><div class="muted">${t.candidate_type}</div>`;

    // ✅ Clique abre página própria full screen
    card.addEventListener("click", () => {
      window.location.href = `${TOURNAMENT_PAGE}?id=${t.id}`;
    });

    box.appendChild(card);
  });
}

async function refreshTournaments() {
  try {
    setTMsg("");
    const items = await fetchTournaments();
    renderTournaments(items);
  } catch (e) {
    setTMsg(e.message, true);
  }
}

// (Opcional) Se você ainda tiver o painel no HTML, escondemos pra não confundir
function closePanel() {
  activeTournament = null;
  rounds = [];
  $("t_panel")?.classList.add("hidden");
}

async function onCreateTournament(e) {
  e.preventDefault();

  try {
    setTMsg("");

    const name = $("t_name").value.trim();
    const candidate_type = $("t_type").value;
    const format = $("t_format").value;

    if (!name) throw new Error("Nome obrigatório");

    await postJSON("/tournaments", { name, candidate_type, format });

    e.target.reset();
    await refreshTournaments();
    setTMsg("Campeonato criado!");
  } catch (err) {
    setTMsg(err.message, true);
  }
}

export function initTournaments() {
  // entrar na tela
  window.addEventListener("viewchange", (ev) => {
    if (ev.detail.view === "tournaments") refreshTournaments();
  });

  // refresh global
  window.addEventListener("refresh", () => {
    const v = document.querySelector("#view-tournaments:not(.hidden)");
    if (v) refreshTournaments();
  });

  $("tCreateForm")?.addEventListener("submit", onCreateTournament);
  $("btnReloadT")?.addEventListener("click", refreshTournaments);

  // Se ainda existir o painel antigo, deixa o botão fechar funcionando
  $("btnClosePanel")?.addEventListener("click", closePanel);

  // Se você ainda tem esses botões no HTML, não deixa “morto”
  $("btnSaveParticipants")?.addEventListener("click", () => {
    setTMsg("Agora o campeonato abre em tela cheia. Participantes serão gerenciados na página do campeonato.");
  });

  $("btnGenerateMatches")?.addEventListener("click", () => {
    setTMsg("Agora a chave é exibida na página do campeonato (tournament.html).");
  });

  // ✅ evita o painel aparecer por acidente
  closePanel();
}
