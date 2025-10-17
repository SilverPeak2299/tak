import type { MoveRecord } from "../api";

export function renderMoveLog(container: HTMLElement, moves: MoveRecord[]) {
  container.innerHTML = "";
  const list = document.createElement("ol");
  moves.forEach((record) => {
    const item = document.createElement("li");
    item.textContent = `${record.ply}: ${record.move.type} (${record.move.row},${record.move.col})`;
    list.appendChild(item);
  });
  container.appendChild(list);
}
