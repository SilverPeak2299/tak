import { renderBoard, type BoardSnapshot } from "../ui/Board";
import { TakSocket } from "../ws";
import { createToastContainer, showToast } from "../ui/Toast";
import { renderMoveLog } from "../ui/MoveLog";
import type { MoveRecord } from "../api";

interface PlayOptions {
  gameId: string;
  seat: string;
  token?: string;
}

export function renderPlay(root: HTMLElement, options: PlayOptions) {
  const { gameId, seat, token } = options;
  const heading = document.createElement("h1");
  heading.textContent = `Game ${gameId}`;
  root.appendChild(heading);

  const toastContainer = createToastContainer();
  document.body.appendChild(toastContainer);

  const boardContainer = document.createElement("div");
  root.appendChild(boardContainer);

  const controls = document.createElement("div");
  controls.style.marginTop = "1rem";
  controls.innerHTML = `
    <h2>Make a Move</h2>
    <form id="place-form">
      <label>Row <input name="row" type="number" min="0" /></label>
      <label>Column <input name="col" type="number" min="0" /></label>
      <label>Piece
        <select name="piece">
          <option value="flat">Flat</option>
          <option value="wall">Wall</option>
          <option value="capstone">Capstone</option>
        </select>
      </label>
      <button type="submit">Place</button>
    </form>
  `;
  root.appendChild(controls);

  const logContainer = document.createElement("div");
  logContainer.innerHTML = "<h2>Events</h2>";
  root.appendChild(logContainer);

  let snapshot: BoardSnapshot | null = null;
  const moves: MoveRecord[] = [];

  const scheme = window.location.protocol === "https:" ? "wss" : "ws";
  const params = new URLSearchParams({ seat });
  if (token) params.set("token", token);
  const wsUrl = `${scheme}://${window.location.host}/ws/${gameId}?${params.toString()}`;
  const socket = new TakSocket(wsUrl);

  socket.onMessage((message) => {
    if (message.type === "state") {
      snapshot = message.snapshot;
      renderBoard(boardContainer, snapshot);
    } else if (message.type === "event") {
      const event = message.event;
      showToast(toastContainer, `${event.type} – seat ${event.seat}`);
      if (event.type === "move" && snapshot) {
        moves.push({
          ply: event.ply ?? 0,
          move: { type: "place", row: 0, col: 0 },
          createdAt: new Date().toISOString(),
        });
        renderMoveLog(logContainer, moves);
      }
    } else if (message.code) {
      showToast(toastContainer, message.message ?? "Error", "error");
    }
  });

  const form = controls.querySelector<HTMLFormElement>("#place-form");
  form?.addEventListener("submit", (event) => {
    event.preventDefault();
    const formData = new FormData(form);
    const row = Number(formData.get("row"));
    const col = Number(formData.get("col"));
    const pieceType = String(formData.get("piece"));
    socket.send({
      type: "move",
      move: {
        type: "place",
        row,
        col,
        pieceType,
      },
    });
  });

  window.addEventListener("beforeunload", () => socket.close(), { once: true });
}
