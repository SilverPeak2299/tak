import { renderLobby } from "./pages/Lobby";
import { renderPlay } from "./pages/Play";
import { renderReplay } from "./pages/Replay";

function mount() {
  const root = document.getElementById("app");
  if (!root) return;
  root.innerHTML = "";
  const path = window.location.pathname;
  if (path.startsWith("/play/")) {
    const [, , gameId] = path.split("/");
    const params = new URLSearchParams(window.location.search);
    const seat = params.get("seat") ?? "S";
    const token = params.get("token") ?? undefined;
    renderPlay(root, { gameId, seat, token });
  } else if (path.startsWith("/replay/")) {
    const [, , gameId] = path.split("/");
    renderReplay(root, { gameId });
  } else {
    renderLobby(root);
  }
}

window.addEventListener("popstate", mount);
window.addEventListener("DOMContentLoaded", mount);
