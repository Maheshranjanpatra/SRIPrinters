(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("adminLoginForm");
    if (!form) return;

    const submit = document.getElementById("submitBtn");
    const label = document.getElementById("submitLabelText");
    const csrfInput = document.getElementById("csrfTokenInput");
    const usernameSection = document.getElementById("usernameSection");
    const passwordSection = document.getElementById("passwordSection");
    const usernameInput = document.getElementById("usernameInput");
    const passwordInput = document.getElementById("passwordInput");
    const usernameError = document.getElementById("usernameError");
    let passwordStage = false;

    form.addEventListener("submit", async function (event) {
      event.preventDefault();

      if (!passwordStage) {
        if (!usernameInput.value.trim()) {
          usernameError.textContent = "Enter your username.";
          usernameInput.setAttribute("aria-invalid", "true");
          usernameInput.focus();
          return;
        }

        usernameError.textContent = "";
        usernameInput.removeAttribute("aria-invalid");
        passwordStage = true;
        usernameSection.classList.remove("is-open");
        usernameSection.setAttribute("aria-hidden", "true");
        usernameSection.setAttribute("inert", "");
        usernameInput.disabled = true;
        passwordSection.classList.add("is-open");
        passwordSection.setAttribute("aria-hidden", "false");
        passwordSection.removeAttribute("inert");
        passwordInput.disabled = false;
        passwordInput.tabIndex = 0;
        label.textContent = "Sign in";
        passwordInput.focus();
        return;
      }

      if (!passwordInput.value) {
        document.getElementById("passwordError").textContent = "Enter your password.";
        passwordInput.setAttribute("aria-invalid", "true");
        passwordInput.focus();
        return;
      }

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
