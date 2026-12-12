// Light/dark theme. The choice is stored in localStorage; with no stored choice we follow the OS.
// base.html also runs a tiny inline script in <head> that applies the class before the first paint,
// so the page never flashes the wrong theme. This file handles the toggle button afterwards.
type Theme = "light" | "dark";

const STORAGE_KEY = "theme";
const root = document.documentElement;
const prefersDark = window.matchMedia("(prefers-color-scheme: dark)");

function apply(theme: Theme): void {
  root.classList.toggle("dark", theme === "dark");
}

function stored(): Theme | null {
  try {
    const value = localStorage.getItem(STORAGE_KEY);
    return value === "light" || value === "dark" ? value : null;
  } catch {
    return null; // storage can be blocked (private mode); the toggle still works for this page view
  }
}

export function initTheme(): void {
  document.querySelectorAll<HTMLElement>("[data-theme-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
      const next: Theme = root.classList.contains("dark") ? "light" : "dark";
      apply(next);
      try {
        localStorage.setItem(STORAGE_KEY, next);
      } catch {
        /* ignore */
      }
    });
  });

  // If the person never chose, keep following the OS setting live.
  prefersDark.addEventListener("change", (event) => {
    if (!stored()) apply(event.matches ? "dark" : "light");
  });
}
