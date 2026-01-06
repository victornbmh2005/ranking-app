import { API, getJSON } from "./lib/api.js";
import { $ } from "./lib/dom.js";
import { buildInitialBracket, buildNextRound } from "./features/bracket.js";

let activeTournamentId = null;
let rounds = [];

function getQueryId() {
  const p = new URLSearchParams(window.location.search);
  const id = p.get("id");
  return id ? Number(id) : null;
}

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

async function loadTournament() {
  // pega lista e acha o campeonato (simples e funciona com seu backend atual)
  const all = await getJSON("/tournaments");
  const t = all.find(x => x.id === activeTournamentId);
  if (!t) throw new Error("Campeonato não encontrado");

  $("tTitle").textContent = t.name;
  $("tSub").textContent = `${t.candidate_type} • ${API}`;

  await loadBracket();
}

async function loadBracket() {
  const [participants, candidates] = await Promise.all([
    getJSON(`/tournaments/${activeTournamentId}/participants`),
    getJSON("/candidates"),
  ]);

  const byId = new Map(candidates.map(c => [c.id, c]));
  const ids = participants.map(p => p.candidate_id);

  rounds = buildInitialBracket(ids);

  // cria rodadas futuras
  let current = rounds[0];
  while (true) {
    const nxt = buildNextRound(current);
    if (!nxt) break;
    rounds.push(nxt);
    current = nxt;
  }

  renderBracket(byId);
}

function renderBracket(byId) {
  const root = $("bracket");
  root.innerHTML = "";

  rounds.forEach((round, roundIndex) => {
    const col = document.createElement("div");
    col.className = "bracket-col";

    const head = document.createElement("div");
    head.className = "bracket-head";
    head.textContent = `Rodada ${roundIndex + 1}`;
    col.appendChild(head);

    round.forEach((m, matchIndex) => {
      const card = document.createElement("div");
      card.className = "bracket-match";

      ["a", "b"].forEach((side) => {
        const id = m[side];
        const btn = document.createElement("button");
        btn.className = "bracket-slot";

        if (!id) {
          btn.textContent = "BYE";
          btn.disabled = true;
        } else {
          const c = byId.get(id);
          btn.textContent = c?.name ?? `#${id}`;
          btn.disabled = false;
          if (m.winner === id) btn.classList.add("win");

          btn.addEventListener("click", () => {
            m.winner = id;
            propagate(roundIndex, matchIndex);
            renderBracket(byId);
          });
        }

        card.appendChild(btn);
      });

      col.appendChild(card);
    });

    root.appendChild(col);
  });
}

function propagate(roundIndex, matchIndex) {
  const nextRound = rounds[roundIndex + 1];
  if (!nextRound) return;

  const targetMatchIndex = Math.floor(matchIndex / 2);
  const target = nextRound[targetMatchIndex];
  if (!target) return;

  const side = (matchIndex % 2 === 0) ? "a" : "b";
  target[side] = rounds[roundIndex][matchIndex].winner;
  target.winner = null;

  // zera as rodadas seguintes
  for (let r = roundIndex + 2; r < rounds.length; r++) {
    rounds[r].forEach(m => { m.a = null; m.b = null; m.winner = null; });
  }
}

function wire() {
  $("btnBack").addEventListener("click", () => {
    // volta pro seu dashboard
    window.location.href = "./index.html";
  });

  $("btnReload").addEventListener("click", async () => {
    $("tSub").textContent = "Recarregando…";
    await loadTournament();
  });

  // atalho: ESC volta
  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape") window.location.href = "./index.html";
  });
}

(async function boot() {
  wire();

  activeTournamentId = getQueryId();
  if (!activeTournamentId) {
    $("tSub").textContent = "ID do campeonato não informado na URL (?id=...)";
    return;
  }

  try {
    await loadTournament();
  } catch (e) {
    $("tSub").textContent = String(e.message || e);
  }
})();
