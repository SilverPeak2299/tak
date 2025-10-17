export function createToastContainer(): HTMLElement {
  const container = document.createElement("div");
  container.className = "toast-container";
  container.style.position = "fixed";
  container.style.right = "1rem";
  container.style.bottom = "1rem";
  container.style.display = "flex";
  container.style.flexDirection = "column";
  container.style.gap = "0.5rem";
  return container;
}

export function showToast(container: HTMLElement, message: string, type: "info" | "error" = "info") {
  const toast = document.createElement("div");
  toast.textContent = message;
  toast.style.padding = "0.75rem 1rem";
  toast.style.borderRadius = "6px";
  toast.style.color = "#fff";
  toast.style.background = type === "error" ? "#c0392b" : "#2ecc71";
  container.appendChild(toast);
  setTimeout(() => {
    container.removeChild(toast);
  }, 3000);
}
