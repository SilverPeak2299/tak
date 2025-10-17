export type MessageHandler = (data: any) => void;

export class TakSocket {
  private ws: WebSocket;
  private listeners: Set<MessageHandler> = new Set();

  constructor(private url: string) {
    this.ws = new WebSocket(url);
    this.ws.addEventListener("message", (event) => {
      try {
        const data = JSON.parse(event.data);
        this.listeners.forEach((listener) => listener(data));
      } catch (err) {
        console.error("Invalid message", err);
      }
    });
  }

  send(data: unknown) {
    this.ws.send(JSON.stringify(data));
  }

  onMessage(handler: MessageHandler) {
    this.listeners.add(handler);
  }

  offMessage(handler: MessageHandler) {
    this.listeners.delete(handler);
  }

  close() {
    this.ws.close();
  }
}
