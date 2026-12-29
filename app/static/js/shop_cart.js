(function () {
  "use strict";

  const COOKIE_NAME = "sri_stationery_cart_v1";
  const PRODUCTS_URL = "/stationery/api/products";

  function readCookie() {
    const entry = document.cookie
      .split("; ")
      .find((part) => part.startsWith(COOKIE_NAME + "="));

    if (!entry) return {};

    try {
      const parsed = JSON.parse(
        decodeURIComponent(entry.substring(COOKIE_NAME.length + 1)),
      );

      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
        return {};
      }

      const clean = {};

      Object.entries(parsed).forEach(([id, quantity]) => {
        const productId = Number(id);
        const qty = Number(quantity);

        if (
          Number.isInteger(productId) &&
          productId > 0 &&
          Number.isInteger(qty) &&
          qty > 0 &&
          qty <= 99
        ) {
          clean[String(productId)] = qty;
        }
      });

      return clean;
    } catch {
      return {};
    }
  }

  function writeCookie(cart) {
    document.cookie = `${COOKIE_NAME}=${encodeURIComponent(JSON.stringify(cart))}; Max-Age=${60 * 60 * 24 * 30}; Path=/; SameSite=Lax`;
  }

  function getCart() {
    return readCookie();
  }

  function setQuantity(productId, quantity) {
    const cart = readCookie();
    const id = String(Number(productId));
    const qty = Number(quantity);

    if (!Number.isInteger(Number(id)) || Number(id) < 1) return;

    if (!Number.isInteger(qty) || qty <= 0) {
      delete cart[id];
    } else {
      cart[id] = Math.min(qty, 99);
    }

    writeCookie(cart);
  }

  function changeQuantity(productId, difference) {
    const cart = readCookie();
    const id = String(Number(productId));
    setQuantity(id, (Number(cart[id]) || 0) + Number(difference));
  }

  function clearCart() {
    document.cookie = `${COOKIE_NAME}=; Max-Age=0; Path=/; SameSite=Lax`;
  }

  async function getProducts() {
    const response = await fetch(PRODUCTS_URL, {
      headers: { Accept: "application/json" },
      credentials: "same-origin",
    });

    if (!response.ok) {
      throw new Error("Unable to load stationery products.");
    }

    const data = await response.json();
    const products = Array.isArray(data) ? data : data.products;

    if (!Array.isArray(products)) {
      throw new Error("The product response has an unexpected format.");
    }

    return products
      .map((product) => ({
        id: Number(product.id),
        name: product.name || product.title || "Product",
        title: product.title || product.name || "Product",
        description: product.description || "",
        price: Number(product.price),
        category: product.category || "other",
        categoryLabel: product.categoryLabel || "OTHER",
        icon: product.icon || "document",
        image: product.image_url || product.image_path || "",
        available: product.available !== false,
        isFeatured: product.is_featured === true,
      }))
      .filter(
        (product) =>
          Number.isInteger(product.id) &&
          product.id > 0 &&
          Number.isFinite(product.price) &&
          product.price >= 0,
      );
  }

  function getCartItems(products) {
    const cart = readCookie();
    const productsById = new Map(products.map((product) => [product.id, product]));
    const clean = {};

    const items = Object.entries(cart)
      .map(([id, quantity]) => {
        const product = productsById.get(Number(id));

        if (!product || !product.available) return null;

        clean[String(product.id)] = quantity;

        return {
          product_id: product.id,
          quantity,
          product,
          line_total: product.price * quantity,
        };
      })
      .filter(Boolean);

    if (JSON.stringify(cart) !== JSON.stringify(clean)) {
      writeCookie(clean);
    }

    return items;
  }

  function formatMoney(value) {
    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
    }).format(Number(value) || 0);
  }
  function buildWhatsAppOrderMessage(items) {
    const shopName = window.PUBLIC_CONTACT_CONFIG?.shopName || "SRI Printers";

    const totalQuantity = items.reduce((sum, item) => sum + item.quantity, 0);

    const subtotal = items.reduce((sum, item) => sum + item.line_total, 0);

    const itemLines = items.map((item, index) =>
      [
        `${index + 1}. *${item.product.name}*`,
        `   ${item.quantity} × ${formatMoney(item.product.price)} = *${formatMoney(item.line_total)}*`,
      ].join("\n"),
    );

    return [
      `Hello ${shopName},`,
      "",
      "I'd like to place a stationery order with the following items:",
      "",
      "*STATIONERY ORDER REQUEST*",
      "━━━━━━━━━━━━━━━━━━━━",
      ...itemLines,
      "━━━━━━━━━━━━━━━━━━━━",
      "",
      `*Total quantity:* ${totalQuantity} items`,
      `*Estimated total:* ${formatMoney(subtotal)}`,
      "",
      "Please confirm the availability of these items and the final amount.",
      "Also, kindly let me know when I can collect the order.",
      "",
      "Thank you!",
    ].join("\n");
  }

  function sendWhatsAppOrder(items) {
    const number = String(
      window.PUBLIC_CONTACT_CONFIG?.whatsappNumber || "",
    ).replace(/\D/g, "");

    if (!/^\d{10,15}$/.test(number)) {
      throw new Error(
        "The shop WhatsApp number is not configured. Please contact the shop directly.",
      );
    }

    const message = buildWhatsAppOrderMessage(items);
    const whatsappUrl = `https://wa.me/${number}?text=${encodeURIComponent(message)}`;

    const whatsappWindow = window.open("about:blank", "_blank");

    if (!whatsappWindow) {
      throw new Error(
        "Your browser blocked the WhatsApp window. Please allow pop-ups and try again.",
      );
    }

    whatsappWindow.opener = null;
    whatsappWindow.location.href = whatsappUrl;
  }

  window.SriCart = {
    getCart,
    setQuantity,
    changeQuantity,
    clearCart,
    getProducts,
    getCartItems,
    formatMoney,
  };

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

  async function initCartPage() {
    if (document.body.dataset.page !== "shop-cart") return;

    const page = document.getElementById("cart-page");
    const loading = document.getElementById("cart-loading");
    const empty = document.getElementById("cart-empty");
    const content = document.getElementById("cart-content");
    const list = document.getElementById("cart-items-list");
    const error = document.getElementById("cart-error");
    const errorMessage = document.getElementById("cart-error-message");
    const orderButton = document.getElementById("cart-order-now-btn");
    const orderError = document.getElementById("cart-order-error");

    let products = [];

    function showState(state) {
      loading.hidden = state !== "loading";
      empty.hidden = state !== "empty";
      content.hidden = state !== "content";
      error.hidden = state !== "error";
    }

    function renderItems(items) {
      if (!items.length) {
        showState("empty");
        return;
      }

      showState("content");

      list.innerHTML = items
        .map(
          (item) => `
        <article class="cart-item-row" data-product-id="${item.product_id}">
          <div class="cart-item-main">
            <h3>${escapeHTML(item.product.name)}</h3>
            <p>${escapeHTML(item.product.categoryLabel)}</p>
            <span>${formatMoney(item.product.price)} each</span>
          </div>

          <div class="cart-item-controls">
            <div class="cart-quantity-control">
              <button type="button"
                      data-cart-decrease="${item.product_id}"
                      aria-label="Decrease quantity">−</button>
              <span>${item.quantity}</span>
              <button type="button"
                      data-cart-increase="${item.product_id}"
                      aria-label="Increase quantity">+</button>
            </div>

            <strong class="cart-item-total">
              ${formatMoney(item.line_total)}
            </strong>

            <button type="button"
                    class="text-button"
                    data-cart-remove="${item.product_id}">
              Remove
            </button>
          </div>
        </article>
      `,
        )
        .join("");

      const count = items.reduce((sum, item) => sum + item.quantity, 0);
      const subtotal = items.reduce((sum, item) => sum + item.line_total, 0);

      document.getElementById("cart-item-count").textContent = count;
      document.getElementById("cart-subtotal").textContent =
        formatMoney(subtotal);
      document.getElementById("cart-items-caption").textContent =
        `${count} ${count === 1 ? "item" : "items"} in your cart`;
    }

    function refresh() {
      const items = getCartItems(products);
      renderItems(items);

      if (!items.length) return;

      const subtotal = items.reduce((sum, item) => sum + item.line_total, 0);

      document.getElementById("cart-total").textContent = formatMoney(subtotal);
    }

    async function loadCart() {
      showState("loading");

      try {
        products = await getProducts();
        refresh();
      } catch (err) {
        errorMessage.textContent = err.message;
        showState("error");
      }
    }

    list.addEventListener("click", (event) => {
      const decrease = event.target.closest("[data-cart-decrease]");
      const increase = event.target.closest("[data-cart-increase]");
      const remove = event.target.closest("[data-cart-remove]");

      if (decrease) changeQuantity(decrease.dataset.cartDecrease, -1);
      if (increase) changeQuantity(increase.dataset.cartIncrease, 1);
      if (remove) setQuantity(remove.dataset.cartRemove, 0);

      if (decrease || increase || remove) refresh();
    });

    document.getElementById("cart-clear-btn").addEventListener("click", () => {
      clearCart();
      refresh();
    });

    document
      .getElementById("cart-retry-btn")
      .addEventListener("click", loadCart);

    await loadCart();
    if (orderButton && orderError) {
      orderButton.addEventListener("click", () => {
        orderError.hidden = true;
        orderError.textContent = "";

        const items = getCartItems(products);

        if (!items.length) {
          showState("empty");
          return;
        }

        try {
          sendWhatsAppOrder(items);
        } catch (error) {
          orderError.textContent = error.message || "Unable to open WhatsApp.";

          orderError.hidden = false;
        }
      });
    }
  }

  document.addEventListener("DOMContentLoaded", initCartPage);
})();
