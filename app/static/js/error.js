(function () {
  "use strict";

  const THEME_KEY = "sri_printers_theme_v1";
  const root = document.documentElement;

  function readTheme() {
    try {
      return localStorage.getItem(THEME_KEY);
    } catch {
      return null;
    }
  }

  function saveTheme(theme) {
    try {
      localStorage.setItem(THEME_KEY, theme);
    } catch {
      return;
    }
  }

  function setTheme(theme, button) {
    const selected = theme === "dark" ? "dark" : "light";
    const isDark = selected === "dark";

    root.setAttribute("data-theme", selected);

    if (button) {
      button.setAttribute("aria-pressed", String(isDark));
      button.setAttribute(
        "aria-label",
        isDark ? "Switch to light theme" : "Switch to dark theme",
      );
    }
  }

  function initTheme() {
    const button = document.querySelector('[data-error-action="theme"]');

    setTheme(readTheme() || root.getAttribute("data-theme"), button);

    if (!button) return;

    button.addEventListener("click", () => {
      const next =
        root.getAttribute("data-theme") === "dark" ? "light" : "dark";

      setTheme(next, button);
      saveTheme(next);
    });
  }

  function initBackButton() {
    document
      .querySelectorAll('[data-error-action="back"]')
      .forEach((button) => {
        button.addEventListener("click", () => {
          const fallback = button.dataset.homeUrl || "/";

          try {
            const referrer = new URL(document.referrer);

            if (
              history.length > 1 &&
              referrer.origin === window.location.origin
            ) {
              history.back();
              return;
            }
          } catch {
            // Use the homepage when the referrer is unavailable.
          }

          window.location.assign(fallback);
        });
      });
  }

  function initRetryButtons() {
    document
      .querySelectorAll('[data-error-action="retry"]')
      .forEach((button) => {
        const label = button.querySelector("[data-label]");
        let remaining = Math.max(
          0,
          Math.floor(Number(button.dataset.cooldown) || 0),
        );

        function updateLabel() {
          if (!label) return;

          label.textContent =
            remaining > 0 ? `Try again in ${remaining}s` : "Try again";
        }

        if (remaining > 0) {
          button.disabled = true;
          button.setAttribute("aria-live", "polite");
          updateLabel();

          const timer = window.setInterval(() => {
            remaining -= 1;

            if (remaining <= 0) {
              window.clearInterval(timer);
              button.disabled = false;
            }

            updateLabel();
          }, 1000);
        }

        button.addEventListener("click", () => {
          if (button.disabled) return;

          button.disabled = true;

          if (label) {
            label.textContent = "Retrying...";
          }

          window.location.reload();
        });
      });
  }

  function initYear() {
    const year = String(new Date().getFullYear());

    document.querySelectorAll("[data-error-year]").forEach((element) => {
      element.textContent = year;
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initBackButton();
    initRetryButtons();
    initYear();
  });
})();
