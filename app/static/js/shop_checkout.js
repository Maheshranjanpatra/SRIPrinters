(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", async () => {
    if (document.body.dataset.page !== "shop-checkout") return;

    const form = document.getElementById("checkout-form");
    if (!form || !window.SriCart) return;

    const addressInput = document.getElementById("checkout-address");
    const latitudeInput = document.getElementById("checkout-latitude");
    const longitudeInput = document.getElementById("checkout-longitude");
    const locationStatus = document.getElementById("delivery-location-status");
    const locationButton = document.getElementById("use-current-location");
    const submitButton = document.getElementById("checkout-submit");
    const submitLabel = document.getElementById("checkout-submit-label");
    const errorBox = document.getElementById("checkout-error");
    const mapElement = document.getElementById("delivery-map");

    let cartItems = [];
    let latestQuote = null;
    let quoteRequestNumber = 0;
    let quoteTimer = null;
    let isSubmitting = false;
    let map = null;
    let marker = null;
    let routeLine = null;

    const money = window.SriCart.formatMoney;

    function showError(message) {
      errorBox.textContent = message;
      errorBox.hidden = false;
      window.showErrorToast?.("Checkout error", message);
    }

    function clearError() {
      errorBox.textContent = "";
      errorBox.hidden = true;
    }

    function setSummary(id, value) {
      const element = document.getElementById(id);
      if (element) element.textContent = value;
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

    function renderItems() {
      const container = document.getElementById("checkout-items");
      container.innerHTML = cartItems.map((item) => `
        <div class="summary-line checkout-product-line">
          <span>${escapeHTML(item.product.name)} × ${item.quantity}</span>
          <strong>${money(item.line_total)}</strong>
        </div>
      `).join("");
    }

    function formatDuration(seconds) {
      const total = Math.max(0, Number(seconds) || 0);
      const hours = Math.floor(total / 3600);
      const minutes = Math.max(1, Math.round((total % 3600) / 60));
      if (hours > 0) return `${hours} hr ${minutes} min`;
      return `${minutes} min`;
    }

    function decodePolyline(encoded) {
      let index = 0;
      let lat = 0;
      let lng = 0;
      const coordinates = [];

      while (index < encoded.length) {
        let result = 0;
        let shift = 0;
        let byte;
        do {
          byte = encoded.charCodeAt(index++) - 63;
          result |= (byte & 0x1f) << shift;
          shift += 5;
        } while (byte >= 0x20);
        const deltaLat = (result & 1) ? ~(result >> 1) : (result >> 1);
        lat += deltaLat;

        result = 0;
        shift = 0;
        do {
          byte = encoded.charCodeAt(index++) - 63;
          result |= (byte & 0x1f) << shift;
          shift += 5;
        } while (byte >= 0x20);
        const deltaLng = (result & 1) ? ~(result >> 1) : (result >> 1);
        lng += deltaLng;
        coordinates.push([lat / 1e5, lng / 1e5]);
      }
      return coordinates;
    }

    function updateRouteLine(encodedPolyline) {
      if (routeLine) {
        map.removeLayer(routeLine);
        routeLine = null;
      }
      if (!encodedPolyline) return;
      routeLine = L.polyline(decodePolyline(encodedPolyline), {
        color: "#2563eb",
        weight: 5,
        opacity: 0.85
      }).addTo(map);
      map.fitBounds(routeLine.getBounds(), { padding: [20, 20] });
    }

    async function refreshQuote() {
      const latitude = Number(latitudeInput.value);
      const longitude = Number(longitudeInput.value);
      const requestNumber = ++quoteRequestNumber;

      latestQuote = null;
      if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) {
        throw new Error("Please pin your delivery location on the map.");
      }

      setSummary("checkout-distance", "Calculating...");
      setSummary("checkout-duration", "Calculating...");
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
          latitude,
          longitude
        })
      });

      let data;
      try {
        data = await response.json();
      } catch {
        throw new Error("Unable to calculate the delivery route.");
      }

      if (requestNumber !== quoteRequestNumber) return null;
      if (!response.ok || !data.success || !data.quote) {
        throw new Error(data.message || "Unable to calculate delivery charges.");
      }

      latestQuote = data.quote;
      const quote = data.quote;
      const estimateLabel = quote.is_estimate ? " (estimate)" : "";
      setSummary("checkout-distance", `${Number(quote.distance_km).toFixed(2)} km${estimateLabel}`);
      setSummary("checkout-duration", `${formatDuration(quote.duration_seconds)}${estimateLabel}`);
      setSummary("checkout-delivery", money(quote.delivery_charge));
      setSummary("checkout-total", money(quote.total));
      locationStatus.textContent = quote.is_estimate
        ? "Local route estimate selected. Road distance and ETA are approximations."
        : "Driving route selected.";
      updateRouteLine(quote.encoded_polyline);
      return quote;
    }

    function selectLocation(lat, lng, options = {}) {
      if (!Number.isFinite(lat) || !Number.isFinite(lng)) return;
      latitudeInput.value = lat.toFixed(7);
      longitudeInput.value = lng.toFixed(7);
      if (marker) marker.setLatLng([lat, lng]);
      locationStatus.textContent = `Location pinned: ${lat.toFixed(5)}, ${lng.toFixed(5)}`;

      clearTimeout(quoteTimer);
      quoteTimer = setTimeout(async () => {
        try {
          await refreshQuote();
          clearError();
        } catch (error) {
          latestQuote = null;
          setSummary("checkout-distance", "Unavailable");
          setSummary("checkout-duration", "Unavailable");
          setSummary("checkout-delivery", "—");
          setSummary("checkout-total", "—");
          showError(error.message);
        }
      }, options.immediate ? 0 : 350);
    }

    function initMap() {
      if (!window.L || !mapElement) {
        showError("The map could not load. Check your internet connection and retry.");
        submitButton.disabled = true;
        return false;
      }

      const shopLat = Number(mapElement.dataset.shopLat);
      const shopLng = Number(mapElement.dataset.shopLng);
      map = L.map(mapElement).setView([shopLat, shopLng], 13);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: "&copy; OpenStreetMap contributors"
      }).addTo(map);

      L.marker([shopLat, shopLng]).addTo(map).bindPopup("SRI Printers");
      marker = L.marker([shopLat, shopLng], { draggable: true }).addTo(map);
      marker.on("dragend", (event) => {
        const point = event.target.getLatLng();
        selectLocation(point.lat, point.lng);
      });
      map.on("click", (event) => selectLocation(event.latlng.lat, event.latlng.lng));

      setTimeout(() => map.invalidateSize(), 100);
      return true;
    }

    locationButton.addEventListener("click", () => {
      if (!navigator.geolocation) {
        showError("Geolocation is unavailable in this browser.");
        return;
      }
      locationButton.disabled = true;
      locationButton.textContent = "Locating...";
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const lat = position.coords.latitude;
          const lng = position.coords.longitude;
          map.setView([lat, lng], 16);
          selectLocation(lat, lng, { immediate: true });
          locationButton.disabled = false;
          locationButton.textContent = "Use my location";
        },
        (error) => {
          const message = error.code === error.PERMISSION_DENIED
            ? "Location permission was denied. Enable it or pin the location manually."
            : "Your current location could not be determined.";
          showError(message);
          locationButton.disabled = false;
          locationButton.textContent = "Use my location";
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 300000 }
      );
    });

    async function loadCheckout() {
      const products = await window.SriCart.getProducts();
      cartItems = window.SriCart.getCartItems(products);
      if (!cartItems.length) {
        window.location.replace("/stationery/cart");
        return false;
      }
      renderItems();
      initMap();
      return true;
    }

    try {
      if (!await loadCheckout()) return;
    } catch (error) {
      showError(error.message);
      submitButton.disabled = true;
      return;
    }

    addressInput.addEventListener("input", clearError);

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (isSubmitting) return;
      clearError();

      const name = document.getElementById("checkout-name").value.trim();
      const phone = document.getElementById("checkout-phone").value.trim();
      const address = addressInput.value.trim();
      if (!name) return showError("Please enter your full name.");
      if (!phone || !/^[0-9+\-\s()]{7,20}$/.test(phone)) {
        return showError("Please enter a valid phone number.");
      }
      if (!address) return showError("Please enter your delivery address.");
      if (!latitudeInput.value || !longitudeInput.value) {
        return showError("Please pin your exact delivery location on the map.");
      }

      isSubmitting = true;
      submitButton.disabled = true;
      submitButton.classList.add("is-processing");
      submitLabel.textContent = "Preparing payment...";

      const payload = {
        customer_name: name,
        customer_phone: phone,
        address,
        note: document.getElementById("checkout-note").value.trim(),
        latitude: Number(latitudeInput.value),
        longitude: Number(longitudeInput.value),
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
          throw new Error(data.message || "Unable to prepare your order.");
        }
        if (!data.payment_url) throw new Error("The payment gateway URL was not returned.");
        window.location.assign(data.payment_url);
      } catch (error) {
        showError(error.message);
        isSubmitting = false;
        submitButton.disabled = false;
        submitButton.classList.remove("is-processing");
        submitLabel.textContent = "Proceed to pay";
      }
    });
  });
})();
