export interface SessionLinks {
  gameId: string;
  playerAUrl: string;
  playerBUrl: string;
  spectatorUrl: string;
  shareUrl: string;
}

export async function createSession(boardSize: number, ttlMinutes?: number): Promise<SessionLinks> {
  const response = await fetch("/api/session/new", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ boardSize, ttlMinutes }),
  });
  if (!response.ok) {
    throw new Error("Failed to create session");
  }
  return response.json();
}

export interface OpenGameSummary {
  id: string;
  boardSize: number;
  createdAt: string;
}

export async function fetchOpenGames(): Promise<OpenGameSummary[]> {
  const response = await fetch("/api/lobby/open");
  if (!response.ok) {
    return [];
  }
  return response.json();
}

export interface MoveRecord {
  ply: number;
  move: {
    type: "place" | "slide";
    row: number;
    col: number;
    pieceType?: string;
    direction?: string;
    drops?: number[];
  };
  createdAt: string;
}

export async function fetchMoves(gameId: string): Promise<MoveRecord[]> {
  const response = await fetch(`/api/game/${gameId}/moves`);
  if (!response.ok) {
    throw new Error("Unable to load moves");
  }
  return response.json();
}
