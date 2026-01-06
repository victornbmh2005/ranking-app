import { onReady } from "./lib/dom.js";
import { initRouter } from "./lib/router.js";
import { apiPing } from "./lib/api.js";
import { setApiStatus } from "./lib/ui.js";
import { initCandidates } from "./features/candidates.js";
import { initTournaments } from "./features/tournaments.js";

onReady(async () => {
  initRouter();

  initCandidates();
  initTournaments();

  // Ping inicial
  const ok = await apiPing();
  setApiStatus(ok);
});
