(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("adminLoginForm");
    if (!form) return;

    const submit = document.getElementById("submitBtn");
    const label = document.getElementById("submitLabelText");
    const csrfInput = document.getElementById("csrfTokenInput");

    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      submit.disabled = true;
      submit.setAttribute("aria-busy", "true");
      label.textContent = "Signing in...";

      const response = await fetch(form.action, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfInput?.value || "",
        },
        body: JSON.stringify({
          username: document.getElementById("usernameInput").value,
          password: document.getElementById("passwordInput").value,
        }),
      });
      const data = await response.json().catch(() => ({
        ok: false,
        error: "Unable to sign in.",
      }));

      if (response.ok && data.ok) {
        window.location.assign(data.redirect_url);
        return;
      }

      const alertText = document.getElementById("authAlertText");
      if (alertText) alertText.textContent = data.error || "Unable to sign in.";
      submit.disabled = response.status === 429;
      submit.setAttribute("aria-busy", "false");
      label.textContent = "Sign in";
    });
  });
})();
