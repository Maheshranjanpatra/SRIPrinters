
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
        decodeURIComponent(entry.substring(COOKIE_NAME.length + 1))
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
    const value = encodeURIComponent(JSON.stringify(cart));

    document.cookie =
      `${COOKIE_NAME}=${value}; Max-Age=${60 * 60 * 24 * 30}; Path=/; SameSite=Lax`;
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
    const next = (Number(cart[id]) || 0) + Number(difference);
    setQuantity(id, next);
  }

  function clearCart() {
    document.cookie =
      `${COOKIE_NAME}=; Max-Age=0; Path=/; SameSite=Lax`;
  }

  function getCsrfToken() {
    return document.querySelector('meta[name="csrf-token"]')?.content || "";
  }

  async function getProducts() {
    const response = await fetch(PRODUCTS_URL, {
      headers: { Accept: "application/json" },
      credentials: "same-origin"
    });

    if (!response.ok) {
      throw new Error("Unable to load stationery products.");
    }

    const data = await response.json();
    const products = Array.isArray(data) ? data : data.products;

    if (!Array.isArray(products)) {
      throw new Error("The product response has an unexpected format.");
    }

    return products.map((product) => ({
      id: Number(product.id),
      name: product.name || product.title || "Product",
      title: product.title || product.name || "Product",
      description: product.description || "",
      price: Number(product.price),
      category: product.category || "other",
      categoryLabel: product.categoryLabel || "OTHER",
      icon: product.icon || "document",
      image: product.image_url || product.image_path || ""
    })).filter((product) =>
      Number.isInteger(product.id) &&
      product.id > 0 &&
      Number.isFinite(product.price)
    );
  }

  function getCartItems(products) {
    const cart = readCookie();

    return Object.entries(cart).map(([id, quantity]) => {
      const product = products.find((item) => item.id === Number(id));

      if (!product) return null;

      return {
        product_id: product.id,
        quantity,
        product,
        line_total: product.price * quantity
      };
    }).filter(Boolean);
  }

  function formatMoney(value) {
    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2
    }).format(Number(value) || 0);
  }

  window.SriCart = {
    getCart,
    setQuantity,
    changeQuantity,
    clearCart,
    getCsrfToken,
    getProducts,
    getCartItems,
    formatMoney
  };

  async function initCartPage() {
    if (document.body.dataset.page !== "shop-cart") return;

    const loading = document.getElementById("cart-loading");
    const empty = document.getElementById("cart-empty");
    const content = document.getElementById("cart-content");
    const list = document.getElementById("cart-items-list");
    const error = document.getElementById("cart-error");

    function showEmpty() {
      loading.hidden = true;
      content.hidden = true;
      empty.hidden = false;
      if (error) error.hidden = true;
    }

    function render(items) {
      loading.hidden = true;

      if (!items.length) {
        showEmpty();
        return;
      }

      empty.hidden = true;
      content.hidden = false;
      if (error) error.hidden = true;

      list.innerHTML = items.map((item) => `
        <article class="cart-item-row" data-product-id="${item.product_id}">
          <div class="cart-item-main">
            <h3>${escapeHTML(item.product.name)}</h3>
            <p>${escapeHTML(item.product.category)}</p>
            <span>${formatMoney(item.product.price)} each</span>
          </div>

          <div class="cart-item-controls">
            <div class="cart-quantity-control">
              <button type="button" data-cart-decrease="${item.product_id}" aria-label="Decrease quantity">−</button>
              <span>${item.quantity}</span>
              <button type="button" data-cart-increase="${item.product_id}" aria-label="Increase quantity">+</button>
            </div>
            <strong>${formatMoney(item.line_total)}</strong>
            <button type="button" class="text-button" data-cart-remove="${item.product_id}">
              Remove
            </button>
          </div>
        </article>
      `).join("");

      const count = items.reduce((sum, item) => sum + item.quantity, 0);
      const subtotal = items.reduce((sum, item) => sum + item.line_total, 0);

      document.getElementById("cart-item-count").textContent = count;
      document.getElementById("cart-subtotal").textContent = formatMoney(subtotal);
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

    try {
      const products = await getProducts();

      function refresh() {
        render(getCartItems(products));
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

      refresh();
    } catch (err) {
      console.error("Cart loading failed:", err);
      loading.hidden = true;
      empty.hidden = true;
      content.hidden = true;

      if (error) {
        error.hidden = false;
      } else {
        loading.textContent = err.message;
        loading.hidden = false;
      }
    }
  }
  document.addEventListener("DOMContentLoaded", initCartPage);
})();
