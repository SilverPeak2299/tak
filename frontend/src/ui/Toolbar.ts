import { showToast } from "./Toast";

interface ToolbarOptions {
  container: HTMLElement;
  links: { label: string; url: string }[];
  toastHost: HTMLElement;
}

export function renderToolbar({ container, links, toastHost }: ToolbarOptions) {
  const wrapper = document.createElement("div");
  wrapper.style.display = "flex";
  wrapper.style.gap = "0.5rem";
  wrapper.style.flexWrap = "wrap";

  links.forEach((link) => {
    const button = document.createElement("button");
    button.textContent = `Copy ${link.label}`;
    button.addEventListener("click", async () => {
      await navigator.clipboard.writeText(link.url);
      showToast(toastHost, `${link.label} link copied`);
    });
    wrapper.appendChild(button);
  });

  container.appendChild(wrapper);
}
