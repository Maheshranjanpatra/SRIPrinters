(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", async () => {
    if (document.body.dataset.page !== "shop-checkout") return;

    const form = document.getElementById("checkout-form");

    if (!form || !window.SriCart) return;

    const nameInput = document.getElementById("checkout-name");
    const phoneInput = document.getElementById("checkout-phone");
    const noteInput = document.getElementById("checkout-note");
    const submitButton = document.getElementById("checkout-submit");
    const submitLabel = document.getElementById("checkout-submit-label");
    const errorBox = document.getElementById("checkout-error");

    let cartItems = [];
    let isSubmitting = false;

    const money = window.SriCart.formatMoney;

    function escapeHTML(value) {
      return String(value).replace(
        /[&<>"']/g,
        (char) =>
          ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;",
          })[char],
      );
    }

    function showError(message) {
      errorBox.textContent = message;
      errorBox.hidden = false;
      window.showErrorToast?.("Checkout error", message);
    }

    function clearError() {
      errorBox.textContent = "";
      errorBox.hidden = true;
    }

    function renderItems() {
      const container = document.getElementById("checkout-items");

      container.innerHTML = cartItems
        .map(
          (item) => `
        <div class="summary-line checkout-product-line">
          <span>
            ${escapeHTML(item.product.name)} × ${item.quantity}
          </span>
          <strong>${money(item.line_total)}</strong>
        </div>
      `,
        )
        .join("");

      const subtotal = cartItems.reduce(
        (sum, item) => sum + item.line_total,
        0,
      );

      document.getElementById("checkout-subtotal").textContent =
        money(subtotal);

      document.getElementById("checkout-total").textContent = money(subtotal);
    }

    async function loadCheckout() {
      const products = await window.SriCart.getProducts();

      cartItems = window.SriCart.getCartItems(products);

      if (!cartItems.length) {
        window.location.replace("/stationery/cart");
        return false;
      }

      renderItems();
      return true;
    }

    try {
      if (!(await loadCheckout())) return;
    } catch (error) {
      showError(error.message || "Unable to load your cart.");
      submitButton.disabled = true;
      return;
    }

    form.addEventListener("input", clearError);

    form.addEventListener("submit", async (event) => {
      event.preventDefault();

      if (isSubmitting) return;

      clearError();

      const name = nameInput.value.trim();
      const phone = phoneInput.value.trim();
      const note = noteInput.value.trim();

      if (!name || name.length > 150) {
        showError("Please enter your full name.");
        nameInput.focus();
        return;
      }

      if (!/^[0-9+\-\s()]{7,20}$/.test(phone)) {
        showError("Please enter a valid phone number.");
        phoneInput.focus();
        return;
      }

      if (note.length > 1000) {
        showError("Your order note is too long.");
        noteInput.focus();
        return;
      }

      if (!cartItems.length) {
        showError("Your cart is empty.");
        return;
      }

      isSubmitting = true;
      submitButton.disabled = true;
      submitButton.classList.add("is-processing");
      submitLabel.textContent = "Preparing payment...";

      const payload = {
        customer_name: name,
        customer_phone: phone,
        note,
        items: cartItems.map((item) => ({
          id: item.product_id,
          quantity: item.quantity,
        })),
      };

      try {
        const response = await fetch("/stationery/api/place-order", {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            Accept: "application/json",
            "X-CSRFToken": window.SriCart.getCsrfToken(),
          },
          body: JSON.stringify(payload),
        });

        let data;

        try {
          data = await response.json();
        } catch {
          throw new Error("The server returned an invalid response.");
        }

        if (!response.ok || !data.success) {
          if (data.redirect) {
            window.location.assign(data.redirect);
            return;
          }

          throw new Error(data.message || "Unable to prepare your order.");
        }

        if (!data.payment_url) {
          throw new Error("The payment gateway URL was not returned.");
        }

        window.location.assign(data.payment_url);
      } catch (error) {
        showError(error.message || "Unable to continue to payment.");

        isSubmitting = false;
        submitButton.disabled = false;
        submitButton.classList.remove("is-processing");
        submitLabel.textContent = "Pay now";
      }
    });
  });
})();
