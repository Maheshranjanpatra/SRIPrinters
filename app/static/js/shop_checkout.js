
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", async () => {
    if (document.body.dataset.page !== "shop-checkout") return;
    if (!document.getElementById("checkout-form")) return;

    const form = document.getElementById("checkout-form");
    const addressInput = document.getElementById("checkout-address");
    const submitButton = document.getElementById("checkout-submit");
    const submitLabel = document.getElementById("checkout-submit-label");
    const errorBox = document.getElementById("checkout-error");

    let products = [];
    let cartItems = [];
    let latestQuote = null;
    let quoteRequestNumber = 0;
    let quoteTimer = null;

    const money = window.SriCart.formatMoney;

    function showError(message) {
      errorBox.textContent = message;
      errorBox.hidden = false;
    }

    function clearError() {
      errorBox.textContent = "";
      errorBox.hidden = true;
    }

    function renderItems() {
      const container = document.getElementById("checkout-items");

      container.innerHTML = cartItems.map((item) => `
        <div class="summary-line checkout-product-line">
          <span>${escapeHTML(item.product.name)} × ${item.quantity}</span>
          <strong>${money(item.line_total)}</strong>
        </div>
      `).join("");

      const subtotal = cartItems.reduce((sum, item) => sum + item.line_total, 0);
      document.getElementById("checkout-subtotal").textContent = money(subtotal);
    }

    function escapeHTML(value) {
      return String(value).replace(/[&<>"']/g, (char) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
      })[char]);
    }

    async function refreshQuote() {
      const address = addressInput.value.trim();

      latestQuote = null;
      document.getElementById("checkout-distance").textContent = "Calculating...";
      document.getElementById("checkout-delivery").textContent = "Calculating...";
      document.getElementById("checkout-total").textContent = "Calculating...";

      if (!address) {
        document.getElementById("checkout-distance").textContent = "Enter address";
        document.getElementById("checkout-delivery").textContent = "—";
        document.getElementById("checkout-total").textContent = "—";
        return;
      }

      const requestNumber = ++quoteRequestNumber;

      try {
        const response = await fetch("/stationery/api/quote", {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-CSRFToken": window.SriCart.getCsrfToken()
          },
          body: JSON.stringify({
            items: cartItems.map((item) => ({
              product_id: item.product_id,
              quantity: item.quantity
            })),
            address
          })
        });

        const data = await response.json();

        if (requestNumber !== quoteRequestNumber) return;
        if (!response.ok) {
          throw new Error(data.error || data.message || "Could not calculate delivery charges.");
        }

        latestQuote = data;

        const distance = Number(data.distance_km);
        const delivery = Number(data.delivery_charge);
        const subtotal = Number(data.subtotal);
        const total = Number(data.total_amount);

        document.getElementById("checkout-distance").textContent =
          Number.isFinite(distance) ? `${distance.toFixed(2)} km` : "Calculated";

        document.getElementById("checkout-delivery").textContent =
          money(delivery);

        document.getElementById("checkout-total").textContent =
          money(total || (subtotal + delivery));
      } catch (error) {
        if (requestNumber !== quoteRequestNumber) return;
        latestQuote = null;
        document.getElementById("checkout-distance").textContent = "Unavailable";
        document.getElementById("checkout-delivery").textContent = "—";
        document.getElementById("checkout-total").textContent = "—";
        showError(error.message);
      }
    }

    try {
      products = await window.SriCart.getProducts();
      cartItems = window.SriCart.getCartItems(products);

      if (!cartItems.length) {
        window.location.replace("/stationery/cart");
        return;
      }

      renderItems();
      await refreshQuote();

      addressInput.addEventListener("input", () => {
        clearTimeout(quoteTimer);
        quoteTimer = setTimeout(refreshQuote, 700);
      });

      addressInput.addEventListener("blur", refreshQuote);
    } catch (error) {
      showError(error.message);
      submitButton.disabled = true;
      return;
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearError();

      if (!cartItems.length) {
        showError("Your cart is empty.");
        return;
      }

      if (!addressInput.value.trim()) {
        showError("Please enter your delivery address.");
        addressInput.focus();
        return;
      }

      submitButton.disabled = true;
      submitLabel.textContent = "Creating your order...";

      const payload = {
        customer_name: document.getElementById("checkout-name").value.trim(),
        customer_phone: document.getElementById("checkout-phone").value.trim(),
        delivery_address: addressInput.value.trim(),
        customer_note: document.getElementById("checkout-note").value.trim(),
        items: cartItems.map((item) => ({
          product_id: item.product_id,
          quantity: item.quantity
        }))
      };

      try {
        const response = await fetch("/stationery/api/place-order", {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-CSRFToken": window.SriCart.getCsrfToken()
          },
          body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
          if (data.login_url) {
            window.location.href = data.login_url;
            return;
          }
          throw new Error(data.error || data.message || "Unable to place your order.");
        }

        window.SriCart.clearCart();

        const destination =
          data.order_url ||
          data.redirect_url ||
          (data.order_number
            ? `/stationery/order/${encodeURIComponent(data.order_number)}`
            : null);

        if (!destination) {
          throw new Error("The order was created, but the confirmation URL was not returned. Contact the shop with your order details.");
        }

        window.location.assign(destination);
      } catch (error) {
        showError(error.message);
        submitButton.disabled = false;
        submitLabel.textContent = "Place order";
      }
    });
  });
})();
