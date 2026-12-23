(() => {
  "use strict";

  function initHomeServiceRotation() {
    const section = document.getElementById("home-services-section");
    const rows = document.getElementById("home-services-rows");
    const config = window.SITE_CONFIG;
    const services = Array.isArray(config?.homeServices) ? config.homeServices : [];

    if (!section || !rows || services.length < 4) return;

    const cardContents = [0, 1, 2, 3].map((index) =>
      document.getElementById(`card-content-${index}`),
    );
    if (cardContents.some((card) => !card)) return;

    const previousButton = document.getElementById("prev-btn");
    const nextButton = document.getElementById("next-btn");
    if (!previousButton || !nextButton) return;

    const ROTATION_INTERVAL = 3200;
    const OUT_DURATION = 300;
    const IN_DURATION = 500;
    const REDUCED_MOTION = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;

    const serviceIndices = [0, 1, 2, 3];
    let nextCardIndex = 0;
    let autoTimer = null;
    let paused = false;
    let animating = false;

    function escapeHTML(value) {
      return String(value ?? "").replace(/[&<>"']/g, (character) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      })[character]);
    }

    function renderCardContent(cardIndex) {
      const container = cardContents[cardIndex];
      const serviceIndex = serviceIndices[cardIndex];
      const service = services[serviceIndex];
      if (!container || !service) return;

      const href = typeof service.href === "string" && service.href.startsWith("/") && !service.href.startsWith("//")
        ? service.href
        : "/contact/";

      container.innerHTML = `
        <div class="service-card-body">
          <div>
            <div class="service-card-top">
              <span class="service-icon-badge" data-icon="${escapeHTML(service.icon)}" aria-hidden="true"></span>
              <span class="service-number">${String(serviceIndex + 1).padStart(2, "0")}</span>
            </div>
            <h3 class="service-card-title">${escapeHTML(service.title)}</h3>
            <p class="service-card-desc">${escapeHTML(service.description)}</p>
          </div>
          <a class="action-link" href="${escapeHTML(href)}">
            <span>${escapeHTML(service.actionLabel || "Get assistance")}</span>
            <span class="link-arrow" data-icon="arrowRight" aria-hidden="true"></span>
          </a>
        </div>
      `;

      if (typeof window.SriHydrateIcons === "function") {
        window.SriHydrateIcons(container);
      }
    }

    function renderAllCards() {
      cardContents.forEach((_, cardIndex) => renderCardContent(cardIndex));
    }

    function changeCard(cardIndex, direction) {
      const container = cardContents[cardIndex];
      if (!container) return;

      serviceIndices[cardIndex] =
        (serviceIndices[cardIndex] + direction + services.length) % services.length;

      if (REDUCED_MOTION) {
        renderCardContent(cardIndex);
        return;
      }

      const outgoingClass = direction > 0 ? "is-slide-out" : "is-slide-out--back";
      const incomingClass = direction > 0 ? "is-slide-in" : "is-slide-in--back";
      container.classList.remove(
        "is-slide-out",
        "is-slide-out--back",
        "is-slide-in",
        "is-slide-in--back",
      );
      void container.offsetWidth;
      container.classList.add(outgoingClass);

      window.setTimeout(() => {
        renderCardContent(cardIndex);
        container.classList.remove(outgoingClass);
        container.classList.add(incomingClass);
        void container.offsetWidth;
        window.requestAnimationFrame(() => container.classList.remove(incomingClass));
      }, OUT_DURATION);
    }

    function advanceOneCard(direction) {
      if (animating) return false;

      const cardIndex = direction > 0
        ? nextCardIndex
        : (nextCardIndex + cardContents.length - 1) % cardContents.length;

      animating = true;
      changeCard(cardIndex, direction);
      nextCardIndex = direction > 0
        ? (cardIndex + 1) % cardContents.length
        : cardIndex;

      if (REDUCED_MOTION) {
        animating = false;
      } else {
        window.setTimeout(() => {
          animating = false;
        }, OUT_DURATION + IN_DURATION);
      }

      return true;
    }

    function stopAutoRotation() {
      if (autoTimer !== null) {
        window.clearInterval(autoTimer);
        autoTimer = null;
      }
    }

    function startAutoRotation() {
      stopAutoRotation();
      if (REDUCED_MOTION || services.length <= 4) return;

      autoTimer = window.setInterval(() => {
        if (!paused && !document.hidden) {
          advanceOneCard(1);
        }
      }, ROTATION_INTERVAL);
    }

    function resetAutoRotation() {
      startAutoRotation();
    }

    section.addEventListener("pointerenter", () => {
      paused = true;
    });
    section.addEventListener("pointerleave", () => {
      paused = false;
    });
    section.addEventListener("focusin", () => {
      paused = true;
    });
    section.addEventListener("focusout", () => {
      window.setTimeout(() => {
        paused = section.matches(":hover") || section.contains(document.activeElement);
      }, 0);
    });

    previousButton.addEventListener("click", () => {
      if (advanceOneCard(-1)) resetAutoRotation();
    });
    nextButton.addEventListener("click", () => {
      if (advanceOneCard(1)) resetAutoRotation();
    });

    document.addEventListener("visibilitychange", () => {
      if (document.hidden) {
        stopAutoRotation();
      } else {
        startAutoRotation();
      }
    });

    renderAllCards();
    startAutoRotation();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initHomeServiceRotation, { once: true });
  } else {
    initHomeServiceRotation();
  }
})();
