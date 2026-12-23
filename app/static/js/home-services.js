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

    const ROTATION_INTERVAL = 4200;
    const OUT_DURATION = 300;
    const IN_DURATION = 420;
    const REDUCED_MOTION = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;

    const serviceIndices = [0, 1, 2, 3];
    let remainingServices = [];
    let autoTimer = null;
    let paused = false;
    let animating = false;
    let lastRandomCard = -1;
    let manualCardIndex = 3;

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

    function shuffle(items) {
      const shuffled = [...items];

      for (let index = shuffled.length - 1; index > 0; index--) {
        const randomIndex = Math.floor(Math.random() * (index + 1));
        [shuffled[index], shuffled[randomIndex]] = [
          shuffled[randomIndex],
          shuffled[index],
        ];
      }

      return shuffled;
    }

    function refillRemainingServices() {
      const visibleServices = new Set(serviceIndices);

      remainingServices = shuffle(
        services
          .map((_, index) => index)
          .filter((index) => !visibleServices.has(index)),
      );
    }

    function renderCardContent(cardIndex) {
      const container = cardContents[cardIndex];
      const service = services[serviceIndices[cardIndex]];

      if (!container || !service) return;

      const href =
        typeof service.href === "string" && /^\/(?!\/)/.test(service.href)
          ? service.href
          : "/contact/";

      const icon = /^[A-Za-z][A-Za-z0-9]*$/.test(service.icon || "")
        ? service.icon
        : "grid";

      container.innerHTML = `
        <div class="service-card-body">
          <div>
            <div class="service-card-top">
              <span class="service-icon-badge" data-icon="${icon}" aria-hidden="true"></span>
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
      cardContents.forEach((_, cardIndex) => {
        renderCardContent(cardIndex);
      });
    }

    function replaceCardContent(cardIndex) {
      const previousIndex = serviceIndices[cardIndex];

      if (!remainingServices.length) {
        refillRemainingServices();
      }

      const nextIndex = remainingServices.shift();

      if (typeof nextIndex !== "number") return;

      serviceIndices[cardIndex] = nextIndex;
      remainingServices.push(previousIndex);
      renderCardContent(cardIndex);
    }

    function swapCard(cardIndex, direction = 1) {
      if (animating) return false;

      const container = cardContents[cardIndex];

      if (!container) return false;

      if (REDUCED_MOTION) {
        replaceCardContent(cardIndex);
        return true;
      }

      animating = true;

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
        replaceCardContent(cardIndex);

        container.classList.remove(outgoingClass);
        container.classList.add(incomingClass);

        void container.offsetWidth;

        window.requestAnimationFrame(() => {
          container.classList.remove(incomingClass);
        });

        window.setTimeout(() => {
          animating = false;
        }, IN_DURATION);
      }, OUT_DURATION);

      return true;
    }

    function chooseRandomCard() {
      const choices = [0, 1, 2, 3].filter((index) => index !== lastRandomCard);

      const selected = choices[Math.floor(Math.random() * choices.length)];

      lastRandomCard = selected;
      return selected;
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
        if (paused || animating || document.hidden) return;

        swapCard(chooseRandomCard(), 1);
      }, ROTATION_INTERVAL);
    }

    function advanceManually(direction) {
      if (animating) return;

      manualCardIndex =
        (manualCardIndex + direction + cardContents.length) %
        cardContents.length;

      if (swapCard(manualCardIndex, direction)) {
        startAutoRotation();
      }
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
      advanceManually(-1);
    });

    nextButton.addEventListener("click", () => {
      advanceManually(1);
    });

    document.addEventListener("visibilitychange", () => {
      if (document.hidden) {
        stopAutoRotation();
      } else {
        startAutoRotation();
      }
    });

    refillRemainingServices();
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
