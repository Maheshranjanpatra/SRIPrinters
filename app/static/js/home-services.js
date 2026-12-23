(() => {
  "use strict";

  function initHomeServiceRotation() {
    const section = document.getElementById("home-services-section");
    const rows = document.getElementById("home-services-rows");
    const config = window.SITE_CONFIG;
    const services = Array.isArray(config?.homeServices)
      ? config.homeServices
      : [];

    if (!section || !rows || services.length < 4) return;

    const cardContents = [0, 1, 2, 3].map((index) =>
      document.getElementById(`card-content-${index}`),
    );
    if (cardContents.some((card) => !card)) return;

    const previousButton = document.getElementById("prev-btn");
    const nextButton = document.getElementById("next-btn");
    if (!previousButton || !nextButton) return;

    const ROTATION_INTERVAL = 3200;
    const CARD_STAGGER = 150;
    const OUT_DURATION = 300;
    const IN_DURATION = 600;
    const REDUCED_MOTION = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;

    const serviceIndices = [0, 1, 2, 3];
    let autoTimer = null;
    let paused = false;
    let animating = false;

    function escapeHTML(value) {
      return String(value ?? "").replace(
        /[&<>"']/g,
        (character) =>
          ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;",
          })[character],
      );
    }

    function renderCardContent(cardIndex) {
      const container = cardContents[cardIndex];
      const serviceIndex = serviceIndices[cardIndex];
      const service = services[serviceIndex];
      if (!container || !service) return;

      const href =
        typeof service.href === "string" &&
        service.href.startsWith("/") &&
        !service.href.startsWith("//")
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

    const order = [0, 1, 2, 3];

    function animateSingleCard(cardIndex, direction) {
      const container = cardContents[cardIndex];
      const outgoingClass =
        direction > 0 ? "is-slide-out" : "is-slide-out--back";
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
        serviceIndices[cardIndex] =
          (serviceIndices[cardIndex] + direction + services.length) %
          services.length;
        renderCardContent(cardIndex);
        container.classList.remove(outgoingClass);
        container.classList.add(incomingClass);
        void container.offsetWidth;
        window.requestAnimationFrame(() =>
          container.classList.remove(incomingClass),
        );
      }, OUT_DURATION);
    }

    function advanceAllCards(direction) {
      if (animating) return false;

      if (REDUCED_MOTION) {
        order.forEach((cardIndex) => {
          serviceIndices[cardIndex] =
            (serviceIndices[cardIndex] + direction + services.length) %
            services.length;
          renderCardContent(cardIndex);
        });
        return true;
      }

      animating = true;
      const sequence = direction > 0 ? order : [...order].reverse();
      sequence.forEach((cardIndex, step) => {
        window.setTimeout(
          () => animateSingleCard(cardIndex, direction),
          step * CARD_STAGGER,
        );
      });

      window.setTimeout(
        () => {
          animating = false;
        },
        3 * CARD_STAGGER + OUT_DURATION + IN_DURATION,
      );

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
        if (!paused && !animating && !document.hidden) {
          advanceAllCards(1);
        }
      }, ROTATION_INTERVAL);
    }

    [rows, section.querySelector(".offer-nav")].forEach((element) => {
      if (!element) return;
      element.addEventListener("mouseenter", () => {
        paused = true;
      });
      element.addEventListener("mouseleave", () => {
        paused = false;
      });
      element.addEventListener("focusin", () => {
        paused = true;
      });
      element.addEventListener("focusout", () => {
        paused = false;
      });
    });

    previousButton.addEventListener("click", () => {
      if (advanceAllCards(-1)) startAutoRotation();
    });
    nextButton.addEventListener("click", () => {
      if (advanceAllCards(1)) startAutoRotation();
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
    document.addEventListener("DOMContentLoaded", initHomeServiceRotation, {
      once: true,
    });
  } else {
    initHomeServiceRotation();
  }
})();
