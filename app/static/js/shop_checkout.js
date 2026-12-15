
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", async () => {
    if (document.body.dataset.page !== "shop-checkout") return;

    const form = document.getElementById("checkout-form");
    if (!form || !window.SriCart) return;

    const addressInput = document.getElementById("checkout-address");
    const submitButton = document.getElementById("checkout-submit");
    const submitLabel = document.getElementById("checkout-submit-label");
    const errorBox = document.getElementById("checkout-error");

    let products = [];
    let cartItems = [];
    let latestQuote = null;
    let quotedAddress = "";
    let quoteRequestNumber = 0;
    let quoteTimer = null;

    const money = window.SriCart.formatMoney;

    function showError(message) {
      errorBox.textContent = message;
      errorBox.hidden = false;
      window.showErrorToast?.("Payment or checkout error", message);
    }

    function clearError() {
      errorBox.textContent = "";
      errorBox.hidden = true;
    }

    function setSummary(id, value) {
      document.getElementById(id).textContent = value;
    }

    function renderItems() {
      const container = document.getElementById("checkout-items");

      container.innerHTML = cartItems.map((item) => `
        <div class="summary-line checkout-product-line">
          <span>${escapeHTML(item.product.name)} × ${item.quantity}</span>
          <strong>${money(item.line_total)}</strong>
        </div>
      `).join("");

      const subtotal = cartItems.reduce(
        (sum, item) => sum + item.line_total,
        0
      );

      setSummary("checkout-subtotal", money(subtotal));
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
      const requestNumber = ++quoteRequestNumber;

      latestQuote = null;
      quotedAddress = "";

      if (!address) {
        setSummary("checkout-distance", "Enter address");
        setSummary("checkout-delivery", "—");
        setSummary("checkout-total", "—");
        return null;
      }

      setSummary("checkout-distance", "Calculating...");
      setSummary("checkout-delivery", "Calculating...");
      setSummary("checkout-total", "Calculating...");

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
            id: item.product_id,
            quantity: item.quantity
          })),
          address
        })
      });

      const data = await response.json();

      if (requestNumber !== quoteRequestNumber) return null;

      if (!response.ok || !data.success || !data.quote) {
        throw new Error(
          data.message || "Unable to calculate delivery charges."
        );
      }

      const quote = data.quote;

      latestQuote = quote;
      quotedAddress = address;

      setSummary(
        "checkout-distance",
        `${Number(quote.distance_km).toFixed(2)} km`
      );

      setSummary(
        "checkout-delivery",
        money(quote.delivery_charge)
      );

      setSummary(
        "checkout-total",
        money(quote.total)
      );

      return quote;
    }

    function validateCustomerDetails() {
      const name = document.getElementById("checkout-name").value.trim();
      const phone = document.getElementById("checkout-phone").value.trim();
      const address = addressInput.value.trim();

      if (!name) throw new Error("Please enter your full name.");
      if (!phone) throw new Error("Please enter your phone number.");
      if (!/^[0-9+\-\s()]{7,20}$/.test(phone)) {
        throw new Error("Please enter a valid phone number.");
      }
      if (!address) throw new Error("Please enter your delivery address.");

      return { name, phone, address };
    }

    async function loadCheckout() {
      products = await window.SriCart.getProducts();
      cartItems = window.SriCart.getCartItems(products);

      if (!cartItems.length) {
        window.location.replace("/stationery/cart");
        return false;
      }

      renderItems();

      try {
        await refreshQuote();
      } catch (error) {
        setSummary("checkout-distance", "Unavailable");
        setSummary("checkout-delivery", "—");
        setSummary("checkout-total", "—");
        showError(error.message);
      }

      return true;
    }

    try {
      const ready = await loadCheckout();
      if (!ready) return;
    } catch (error) {
      showError(error.message);
      submitButton.disabled = true;
      return;
    }

    addressInput.addEventListener("input", () => {
      clearError();
      clearTimeout(quoteTimer);

      quoteTimer = setTimeout(async () => {
        try {
          await refreshQuote();
        } catch (error) {
          latestQuote = null;
          showError(error.message);
        }
      }, 650);
    });

    addressInput.addEventListener("blur", async () => {
      clearTimeout(quoteTimer);

      try {
        await refreshQuote();
      } catch (error) {
        latestQuote = null;
        showError(error.message);
      }
    });

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearError();

      if (submitButton.disabled) return;

      let customer;

      try {
        customer = validateCustomerDetails();

        if (!latestQuote || quotedAddress !== customer.address) {
          await refreshQuote();
        }

        if (!latestQuote || quotedAddress !== customer.address) {
          throw new Error("Please wait for the delivery charge to be calculated.");
        }
      } catch (error) {
        showError(error.message);
        return;
      }

      submitButton.disabled = true;
      submitButton.classList.add("is-processing");
      submitLabel.textContent = "Preparing payment...";

      const payload = {
        customer_name: customer.name,
        customer_phone: customer.phone,
        address: customer.address,
        note: document.getElementById("checkout-note").value.trim(),
        items: cartItems.map((item) => ({
          id: item.product_id,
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

        if (!response.ok || !data.success) {
          if (data.redirect) {
            window.location.assign(data.redirect);
            return;
          }

          throw new Error(
            data.message || "Unable to prepare your order."
          );
        }

        if (!data.payment_url) {
          throw new Error("The demo payment gateway URL was not returned.");
        }

        window.location.assign(data.payment_url);
      } catch (error) {
        showError(error.message);
        submitButton.disabled = false;
        submitButton.classList.remove("is-processing");
        submitLabel.textContent = "Proceed to pay";
      }
    });
  });
})();
