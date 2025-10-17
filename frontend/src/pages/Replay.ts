import { fetchMoves } from "../api";
import { renderMoveLog } from "../ui/MoveLog";

interface ReplayOptions {
  gameId: string;
}

export async function renderReplay(root: HTMLElement, options: ReplayOptions) {
  const heading = document.createElement("h1");
  heading.textContent = `Replay ${options.gameId}`;
  root.appendChild(heading);

  const container = document.createElement("div");
  root.appendChild(container);

  try {
    const moves = await fetchMoves(options.gameId);
    renderMoveLog(container, moves);
  } catch (err) {
    container.textContent = "Unable to load replay.";
  }
}
