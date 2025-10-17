import { createSession, fetchOpenGames, type SessionLinks } from "../api";
import { createToastContainer, showToast } from "../ui/Toast";
import { renderToolbar } from "../ui/Toolbar";

export async function renderLobby(root: HTMLElement) {
  const heading = document.createElement("h1");
  heading.textContent = "Tak Online Lobby";
  root.appendChild(heading);

  const form = document.createElement("form");
  form.innerHTML = `
    <label>Board Size
      <select name="boardSize">
        <option value="5">5x5</option>
        <option value="4">4x4</option>
        <option value="6">6x6</option>
      </select>
    </label>
    <label>TTL Minutes
      <input name="ttl" type="number" min="5" max="1440" placeholder="Optional" />
    </label>
    <button type="submit">Create Session</button>
  `;
  form.style.display = "flex";
  form.style.gap = "1rem";
  form.style.flexWrap = "wrap";
  root.appendChild(form);

  const result = document.createElement("div");
  root.appendChild(result);

  const toastContainer = createToastContainer();
  document.body.appendChild(toastContainer);

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(form);
    const boardSize = Number(formData.get("boardSize"));
    const ttlRaw = formData.get("ttl");
    const ttl = ttlRaw ? Number(ttlRaw) : undefined;
    try {
      const session = await createSession(boardSize, ttl);
      renderSessionLinks(result, session, toastContainer);
    } catch (err) {
      showToast(toastContainer, "Failed to create session", "error");
    }
  });

  const listHeading = document.createElement("h2");
  listHeading.textContent = "Open Games";
  root.appendChild(listHeading);
  const openList = document.createElement("ul");
  root.appendChild(openList);

  const games = await fetchOpenGames();
  games.forEach((game) => {
    const item = document.createElement("li");
    item.textContent = `${game.id} – ${game.boardSize}x${game.boardSize}`;
    openList.appendChild(item);
  });
}

function renderSessionLinks(container: HTMLElement, links: SessionLinks, toastContainer: HTMLElement) {
  container.innerHTML = "";
  const heading = document.createElement("h2");
  heading.textContent = "Session Links";
  container.appendChild(heading);
  renderToolbar({
    container,
    toastHost: toastContainer,
    links: [
      { label: "Player A", url: links.playerAUrl },
      { label: "Player B", url: links.playerBUrl },
      { label: "Spectator", url: links.spectatorUrl },
      { label: "Replay", url: links.shareUrl },
    ],
  });
}
