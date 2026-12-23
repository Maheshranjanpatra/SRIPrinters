/* ==========================================================================
   SRI Printers — Shared Error-Page System Script
   Lightweight Vanilla JavaScript | Zero External Dependencies
   ========================================================================== */
(function () {
  "use strict";

  var THEME_KEY = "sri-printers-theme";
  var reducedMotionQuery = window.matchMedia
    ? window.matchMedia("(prefers-reduced-motion: reduce)")
    : null;

  function prefersReducedMotion() {
    return Boolean(reducedMotionQuery && reducedMotionQuery.matches);
  }

  function safeStorageGet(key) {
    try {
      return window.localStorage.getItem(key);
    } catch (_err) {
      return null;
    }
  }

  function safeStorageSet(key, value) {
    try {
      window.localStorage.setItem(key, value);
    } catch (_err) {
      /* Ignore storage restrictions */
    }
  }

  /* 1. Theme Management (Light #F7F8FC / Dark #0F1523) */
  function applyTheme(theme, toggleBtn) {
    var normalized = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", normalized);
    if (toggleBtn) {
      var isDark = normalized === "dark";
      toggleBtn.setAttribute("aria-pressed", String(isDark));
      toggleBtn.setAttribute(
        "aria-label",
        isDark ? "Switch to light theme" : "Switch to dark theme",
      );
    }
  }

  function initTheme() {
    var toggleBtn = document.querySelector('[data-action="toggle-theme"]');
    var saved = safeStorageGet(THEME_KEY);
    var systemDark =
      window.matchMedia &&
      window.matchMedia("(prefers-color-scheme: dark)").matches;
    var initial = saved || (systemDark ? "dark" : "light");

    applyTheme(initial, toggleBtn);

    if (!toggleBtn) return;
    toggleBtn.addEventListener("click", function () {
      var current = document.documentElement.getAttribute("data-theme");
      var next = current === "dark" ? "light" : "dark";
      applyTheme(next, toggleBtn);
      safeStorageSet(THEME_KEY, next);
    });
  }

  /* 2. Safe Go Back with Homepage Fallback */
  function initBackButtons() {
    var buttons = document.querySelectorAll('[data-action="go-back"]');
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        var homeUrl = button.getAttribute("data-home-url") || "../index.html";
        var hasHistory = window.history.length > 1;
        var sameOriginReferrer = false;

        if (document.referrer) {
          try {
            var ref = new URL(document.referrer);
            sameOriginReferrer =
              ref.origin === window.location.origin ||
              (window.location.protocol === "file:" &&
                ref.protocol === "file:");
          } catch (_err) {
            sameOriginReferrer = false;
          }
        }

        if (!hasHistory || (document.referrer && !sameOriginReferrer)) {
          window.location.href = homeUrl;
          return;
        }

        var navigated = false;
        var cancelFallback = function () {
          navigated = true;
        };

        window.addEventListener("pagehide", cancelFallback, { once: true });
        window.addEventListener("beforeunload", cancelFallback, { once: true });

        window.history.back();

        window.setTimeout(function () {
          if (!navigated) {
            window.location.href = homeUrl;
          }
        }, 450);
      });
    });
  }

  /* 3. Retry Buttons (500, 502, 503, 504) */
  function initRetryButtons() {
    var buttons = document.querySelectorAll('[data-action="retry"]');
    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        var label = button.querySelector("[data-label]");
        button.classList.add("is-loading");
        button.setAttribute("aria-busy", "true");
        button.disabled = true;
        if (label) {
          label.textContent = "Retrying...";
        }
        window.setTimeout(function () {
          window.location.reload();
        }, 280);
      });
    });
  }

  /* 4. Polite Cooldown Retry Button (429) */
  function initCooldownButtons() {
    var buttons = document.querySelectorAll('[data-action="cooldown-retry"]');
    buttons.forEach(function (button) {
      var remaining = parseInt(button.getAttribute("data-cooldown"), 10);
      var label = button.querySelector("[data-label]");
      if (!Number.isFinite(remaining) || remaining <= 0) {
        remaining = 15;
      }

      button.disabled = true;
      button.setAttribute("aria-live", "polite");

      var updateText = function () {
        if (!label) return;
        label.textContent =
          remaining > 0 ? "Try Again in " + remaining + "s" : "Try Again";
      };

      updateText();

      var timer = window.setInterval(function () {
        remaining -= 1;
        if (remaining <= 0) {
          window.clearInterval(timer);
          button.disabled = false;
          updateText();
        } else {
          updateText();
        }
      }, 1000);

      button.addEventListener("click", function () {
        if (button.disabled) return;
        button.classList.add("is-loading");
        button.disabled = true;
        if (label) {
          label.textContent = "Reloading...";
        }
        window.setTimeout(function () {
          window.location.reload();
        }, 220);
      });
    });
  }

  /* 5. Client-Side File Size Pre-Check (413) */
  function formatFileSize(bytes) {
    if (bytes < 1024 * 1024) {
      return (bytes / 1024).toFixed(1) + " KB";
    }
    return (bytes / (1024 * 1024)).toFixed(2) + " MB";
  }

  function initFileSizeChecker() {
    var trigger = document.querySelector('[data-action="choose-file"]');
    var input = document.querySelector("[data-file-input]");
    var feedback = document.querySelector("[data-feedback]");
    if (!trigger || !input || !feedback) return;

    var maxMb = parseFloat(trigger.getAttribute("data-max-mb")) || 25;
    var maxBytes = maxMb * 1024 * 1024;

    trigger.addEventListener("click", function () {
      input.value = "";
      input.click();
    });

    input.addEventListener("change", function () {
      if (!input.files || !input.files.length) return;
      var file = input.files[0];
      var sizeLabel = formatFileSize(file.size);

      feedback.hidden = false;
      feedback.classList.remove("is-ok", "is-warn");

      if (file.size <= maxBytes) {
        feedback.classList.add("is-ok");
        feedback.textContent =
          '"' +
          file.name +
          '" (' +
          sizeLabel +
          ") is ready to go. Use Go Back or return to the homepage to continue printing.";
      } else {
        feedback.classList.add("is-warn");
        feedback.textContent =
          '"' +
          file.name +
          '" (' +
          sizeLabel +
          ") is still larger than the suggested " +
          maxMb +
          " MB guide. Try compressing the file and checking again.";
      }
    });
  }

  /* 6. Directory Filter Tabs (index.html) */
  function initDirectoryFilters() {
    var buttons = document.querySelectorAll("[data-filter]");
    var cards = document.querySelectorAll(".dir-card[data-group]");
    var status = document.querySelector("[data-filter-status]");
    if (!buttons.length || !cards.length) return;

    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        var filter = button.getAttribute("data-filter");
        var visibleCount = 0;

        buttons.forEach(function (btn) {
          var active = btn === button;
          btn.classList.toggle("is-active", active);
          btn.setAttribute("aria-pressed", String(active));
        });

        cards.forEach(function (card) {
          var match =
            filter === "all" || card.getAttribute("data-group") === filter;
          card.hidden = !match;
          if (match) visibleCount += 1;
        });

        if (status) {
          status.textContent = "Showing " + visibleCount + " error pages.";
        }
      });
    });
  }

  /* 7. Subtle Background Parallax (Desktop Pointer + Motion Allowed) */
  function initParallax() {
    if (prefersReducedMotion()) return;
    if (!window.matchMedia || !window.matchMedia("(pointer: fine)").matches) {
      return;
    }

    var layers = document.querySelectorAll("[data-parallax]");
    if (!layers.length) return;

    var rafId = null;
    var targetX = 0;
    var targetY = 0;

    function update() {
      layers.forEach(function (el) {
        var speed = parseFloat(el.getAttribute("data-parallax")) || 0;
        var moveX = (targetX * speed * 100).toFixed(2);
        var moveY = (targetY * speed * 100).toFixed(2);
        el.style.setProperty("--px", moveX + "px");
        el.style.setProperty("--py", moveY + "px");
      });
      rafId = null;
    }

    window.addEventListener(
      "pointermove",
      function (event) {
        targetX = event.clientX / window.innerWidth - 0.5;
        targetY = event.clientY / window.innerHeight - 0.5;
        if (!rafId) {
          rafId = window.requestAnimationFrame(update);
        }
      },
      { passive: true },
    );
  }

  /* 8. Dynamic Copyright Year */
  function initYear() {
    var year = String(new Date().getFullYear());
    document.querySelectorAll("[data-year]").forEach(function (el) {
      el.textContent = year;
    });
  }

  /* Bootstrap */
  document.addEventListener("DOMContentLoaded", function () {
    initTheme();
    initBackButtons();
    initRetryButtons();
    initCooldownButtons();
    initFileSizeChecker();
    initDirectoryFilters();
    initParallax();
    initYear();
  });
})();
