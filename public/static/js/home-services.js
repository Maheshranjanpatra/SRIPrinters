(() => {
  "use strict";

  function initHomeServiceRotation() {
    const section = document.getElementById("home-services-section");
    const rows = document.getElementById("home-services-rows");
    const dataElement = document.getElementById("home-services-data");
    let services = [];

    try {
      const parsed = JSON.parse(dataElement?.textContent || "[]");
      services = Array.isArray(parsed) ? parsed : [];
    } catch (error) {
      console.error("Unable to read homepage services:", error);
    }

    if (!section || !rows) return;

    const navigation = section.querySelector(".offer-nav");

    if (!services.length) {
      rows.innerHTML =
        '<p class="empty-services-state">No services are currently available.</p>';
      if (navigation) navigation.hidden = true;
      return;
    }

    const cardContents = [0, 1, 2, 3].map((index) =>
      document.getElementById(`card-content-${index}`),
    );

    if (cardContents.some((card) => !card)) return;

    const visibleCardCount = Math.min(4, services.length);

    const serviceCards = [0, 1, 2, 3].map((index) =>
      rows.querySelector(`[data-card-index="${index}"]`),
    );

    serviceCards.forEach((card, index) => {
      if (card) card.hidden = index >= visibleCardCount;
    });

    rows.querySelectorAll(".services-row").forEach((row) => {
      row.hidden = !Array.from(
        row.querySelectorAll("[data-card-index]"),
      ).some((card) => !card.hidden);
    });

    if (navigation) navigation.hidden = services.length <= 4;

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

    const order = Array.from(
      { length: visibleCardCount },
      (_, index) => index,
    );
    const serviceIndices = [...order];

    let autoTimer = null;
    let paused = false;
    let animating = false;
    let lastRandomCard = -1;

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
      const service = services[serviceIndices[cardIndex]];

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
      cardContents.forEach((_, index) => renderCardContent(index));
    }

    function getDirectionalServiceIndex(cardIndex, direction) {
      const occupied = new Set(
        serviceIndices.filter((_, index) => index !== cardIndex),
      );

      let candidate = serviceIndices[cardIndex];

      for (let step = 0; step < services.length; step++) {
        candidate = (candidate + direction + services.length) % services.length;

        if (!occupied.has(candidate)) return candidate;
      }

      return serviceIndices[cardIndex];
    }

    function getRandomServiceIndex(cardIndex) {
      const occupied = new Set(
        serviceIndices.filter((_, index) => index !== cardIndex),
      );

      const available = services
        .map((_, index) => index)
        .filter(
          (index) =>
            index !== serviceIndices[cardIndex] && !occupied.has(index),
        );

      if (!available.length) return serviceIndices[cardIndex];

      return available[Math.floor(Math.random() * available.length)];
    }

    function animateSingleCard(cardIndex, direction, random = false) {
      const container = cardContents[cardIndex];

      if (!container) return;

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
        serviceIndices[cardIndex] = random
          ? getRandomServiceIndex(cardIndex)
          : getDirectionalServiceIndex(cardIndex, direction);

        renderCardContent(cardIndex);

        container.classList.remove(outgoingClass);
        container.classList.add(incomingClass);

        void container.offsetWidth;

        window.requestAnimationFrame(() => {
          container.classList.remove(incomingClass);
        });
      }, OUT_DURATION);
    }

    function advanceAllCards(direction) {
      if (animating) return false;

      const sequence = direction > 0 ? order : [...order].reverse();

      if (REDUCED_MOTION) {
        sequence.forEach((cardIndex) => {
          serviceIndices[cardIndex] = getDirectionalServiceIndex(
            cardIndex,
            direction,
          );
          renderCardContent(cardIndex);
        });

        return true;
      }

      animating = true;

      sequence.forEach((cardIndex, step) => {
        window.setTimeout(() => {
          animateSingleCard(cardIndex, direction);
        }, step * CARD_STAGGER);
      });

      window.setTimeout(
        () => {
          animating = false;
        },
        3 * CARD_STAGGER + OUT_DURATION + IN_DURATION,
      );

      return true;
    }

    function chooseRandomCard() {
      const choices = order.filter((index) => index !== lastRandomCard);

      const selected = choices[Math.floor(Math.random() * choices.length)];

      lastRandomCard = selected;
      return selected;
    }

    function advanceRandomCard() {
      if (animating) return;

      const cardIndex = chooseRandomCard();

      if (REDUCED_MOTION) {
        serviceIndices[cardIndex] = getRandomServiceIndex(cardIndex);
        renderCardContent(cardIndex);
        return;
      }

      animating = true;
      animateSingleCard(cardIndex, 1, true);

      window.setTimeout(() => {
        animating = false;
      }, OUT_DURATION + IN_DURATION);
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
          advanceRandomCard();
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
