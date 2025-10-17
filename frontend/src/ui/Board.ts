export interface SnapshotState {
  board_size: number;
  board: {
    owner: string;
    type: string;
  }[][];
  turn: string;
}

export interface BoardSnapshot {
  ply: number;
  state: SnapshotState;
}

export type CellClickHandler = (row: number, col: number) => void;

export function renderBoard(
  container: HTMLElement,
  snapshot: BoardSnapshot | null,
  onClick?: CellClickHandler,
) {
  container.innerHTML = "";
  if (!snapshot) {
    container.textContent = "Waiting for state...";
    return;
  }

  const table = document.createElement("table");
  table.style.borderCollapse = "collapse";
  table.style.marginTop = "1rem";

  const size = snapshot.state.board_size;
  for (let r = 0; r < size; r += 1) {
    const rowEl = document.createElement("tr");
    for (let c = 0; c < size; c += 1) {
      const cell = document.createElement("td");
      cell.style.width = "3rem";
      cell.style.height = "3rem";
      cell.style.border = "1px solid #ccc";
      cell.style.textAlign = "center";
      cell.style.verticalAlign = "middle";
      const stack = snapshot.state.board[r][c];
      cell.textContent = stack.length ? `${stack[stack.length - 1].owner[0]}-${stack[stack.length - 1].type[0]}` : "";
      if (onClick) {
        cell.style.cursor = "pointer";
        cell.addEventListener("click", () => onClick(r, c));
      }
      rowEl.appendChild(cell);
    }
    table.appendChild(rowEl);
  }

  container.appendChild(table);
}
