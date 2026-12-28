(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("adminLoginForm");

    if (!form) return;

    const authCard = document.getElementById("authCard");
    const stepAccount = document.getElementById("stepAccount");
    const stepPassword = document.getElementById("stepPassword");
    const authSubtitle = document.getElementById("authSubtitle");
    const alertCollapse = document.getElementById("alertCollapse");
    const authAlert = document.getElementById("authAlert");
    const authAlertIcon = document.getElementById("authAlertIcon");
    const authAlertText = document.getElementById("authAlertText");

    const usernameSection = document.getElementById("usernameSection");
    const verifiedSection = document.getElementById("verifiedSection");
    const passwordSection = document.getElementById("passwordSection");

    const usernameInput = document.getElementById("usernameInput");
    const passwordInput = document.getElementById("passwordInput");
    const rememberInput = document.getElementById("rememberInput");

    const usernameWrap = document.getElementById("usernameWrap");
    const passwordWrap = document.getElementById("passwordWrap");

    const usernameError = document.getElementById("usernameError");
    const passwordError = document.getElementById("passwordError");

    const verifiedAccountText = document.getElementById("verifiedAccountText");
    const changeUsernameBtn = document.getElementById("changeUsernameBtn");

    const togglePasswordBtn = document.getElementById("togglePasswordBtn");
    const togglePasswordIcon = document.getElementById("togglePasswordIcon");

    const submitBtn = document.getElementById("submitBtn");
    const submitLabelText = document.getElementById("submitLabelText");
    const submitLabelPrimary = document.getElementById("submitLabelPrimary");
    const submitLabelSecondary = document.getElementById(
      "submitLabelSecondary",
    );
    const submitLabelSecondaryText = document.getElementById(
      "submitLabelSecondaryText",
    );

    const stageAnnouncer = document.getElementById("stageAnnouncer");
    const toastContainer = document.getElementById("toastContainer");

    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
    const csrfInput = document.getElementById("csrfTokenInput");

    const URLs = {
      verify: form.dataset.verifyUrl,
      login: form.dataset.loginUrl,
      reset: form.dataset.resetUrl,
    };

    let currentStage = "username";
    let isSubmitting = false;
    let cooldownTimer = null;

    const ALERT_ICONS = {
      error: "alert",
      warning: "alert",
      success: "check",
      info: "info",
    };

    function getCsrfToken() {
      const metaValue = csrfMeta?.content?.trim();

      if (metaValue) return metaValue;

      return csrfInput?.value?.trim() || "";
    }

    function showAlert(variant, message) {
      authAlert.dataset.variant = variant;
      authAlertText.textContent = message;

      const iconName = ALERT_ICONS[variant] || "info";
      authAlertIcon.innerHTML = `<span data-icon="${iconName}"></span>`;

      window.SriHydrateIcons?.(authAlertIcon);
      alertCollapse.classList.add("is-open");
    }

    function hideAlert() {
      alertCollapse.classList.remove("is-open");
      authAlertText.textContent = "";
    }

    function showToast(variant, message) {
      const toast = document.createElement("div");
      toast.className = "sri-auth-toast";
      toast.dataset.variant = variant;

      const icon = document.createElement("span");
      icon.className = "sri-auth-toast-icon";
      icon.innerHTML = `<span data-icon="${ALERT_ICONS[variant] || "info"}"></span>`;

      const text = document.createElement("p");
      text.className = "sri-auth-toast-message";
      text.textContent = message;

      const close = document.createElement("button");
      close.type = "button";
      close.className = "sri-auth-toast-close";
      close.setAttribute("aria-label", "Dismiss notification");
      close.innerHTML = '<span data-icon="close"></span>';

      function dismiss() {
        toast.classList.remove("is-visible");

        window.setTimeout(function () {
          toast.remove();
        }, 280);
      }

      close.addEventListener("click", dismiss);

      toast.append(icon, text, close);
      toastContainer.appendChild(toast);

      window.SriHydrateIcons?.(toast);

      requestAnimationFrame(function () {
        toast.classList.add("is-visible");
      });

      window.setTimeout(dismiss, 4500);
    }

    function setFieldError(input, errorElement, message) {
      input.setAttribute("aria-invalid", "true");
      errorElement.textContent = message;
    }

    function clearFieldError(input, errorElement) {
      input.removeAttribute("aria-invalid");
      errorElement.textContent = "";
    }

    function shake(element) {
      element.classList.remove("is-shaking");
      void element.offsetWidth;
      element.classList.add("is-shaking");

      window.setTimeout(function () {
        element.classList.remove("is-shaking");
      }, 360);
    }

    function setSectionAccessible(section, controls, accessible) {
      section.classList.toggle("is-open", accessible);
      section.setAttribute("aria-hidden", accessible ? "false" : "true");

      if (accessible) {
        section.removeAttribute("inert");
      } else {
        section.setAttribute("inert", "");
      }

      controls.forEach(function (control) {
        control.disabled = !accessible;
        control.tabIndex = accessible ? 0 : -1;
      });
    }

    function resetPasswordVisibility() {
      passwordInput.type = "password";
      togglePasswordBtn.setAttribute("aria-pressed", "false");
      togglePasswordBtn.setAttribute("aria-label", "Show password");
      togglePasswordIcon.innerHTML = '<span data-icon="eye"></span>';
      window.SriHydrateIcons?.(togglePasswordIcon);
    }

    function updateSubmitLabel() {
      const isUsernameStage = currentStage === "username";

      submitLabelPrimary.classList.toggle("is-hidden", !isUsernameStage);
      submitLabelPrimary.setAttribute("aria-hidden", String(!isUsernameStage));

      submitLabelSecondary.classList.toggle("is-hidden", isUsernameStage);
      submitLabelSecondary.setAttribute("aria-hidden", String(isUsernameStage));
    }

    function setLoading(loading, label) {
      isSubmitting = loading;
      submitBtn.disabled = loading;
      submitBtn.setAttribute("aria-busy", String(loading));

      if (currentStage === "username") {
        submitLabelText.textContent = loading ? label : "Continue";
      } else {
        submitLabelSecondaryText.textContent = loading ? label : "Sign in";
      }
    }

    function clearCooldown() {
      if (cooldownTimer !== null) {
        window.clearInterval(cooldownTimer);
        cooldownTimer = null;
      }
    }

    function startCooldown(seconds, message) {
      clearCooldown();

      let remaining = Math.max(1, Math.floor(seconds));
      submitBtn.disabled = true;

      showAlert("warning", `${message} Try again in ${remaining}s.`);

      cooldownTimer = window.setInterval(function () {
        remaining -= 1;

        if (remaining <= 0) {
          clearCooldown();
          submitBtn.disabled = false;
          hideAlert();
          return;
        }

        showAlert("warning", `${message} Try again in ${remaining}s.`);
      }, 1000);
    }

    function getRetryAfter(response, data) {
      const value = Number(data?.retry_after);

      if (Number.isFinite(value) && value > 0) {
        return value;
      }

      const header = Number(response.headers.get("Retry-After"));

      return Number.isFinite(header) && header > 0 ? header : 0;
    }

    async function postJson(url, payload) {
      const csrfToken = getCsrfToken();

      if (!csrfToken) {
        throw new Error(
          "Security token is missing. Refresh the page and try again.",
        );
      }

      const response = await fetch(url, {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify(payload),
      });

      let data = {};

      try {
        data = await response.json();
      } catch (error) {
        data = {};
      }

      return { response, data };
    }

    function transitionToPasswordStage(accountLabel) {
      currentStage = "password";
      authCard.dataset.stage = "password";

      stepAccount.dataset.state = "completed";
      stepAccount.removeAttribute("aria-current");

      stepPassword.dataset.state = "active";
      stepPassword.setAttribute("aria-current", "step");

      authSubtitle.textContent =
        "Your account is verified. Enter your password to continue.";
      verifiedAccountText.textContent = accountLabel;

      setSectionAccessible(usernameSection, [usernameInput], false);
      setSectionAccessible(verifiedSection, [changeUsernameBtn], true);
      setSectionAccessible(
        passwordSection,
        [passwordInput, togglePasswordBtn],
        true,
      );

      updateSubmitLabel();
      stageAnnouncer.textContent = "Account verified. Enter your password.";

      window.setTimeout(function () {
        passwordInput.focus();
      }, 390);
    }

    function transitionToUsernameStage(clearMessage) {
      clearCooldown();

      currentStage = "username";
      authCard.dataset.stage = "username";

      stepAccount.dataset.state = "active";
      stepAccount.setAttribute("aria-current", "step");

      stepPassword.dataset.state = "pending";
      stepPassword.removeAttribute("aria-current");

      authSubtitle.textContent =
        "Enter your administrator username or email to continue.";

      clearFieldError(passwordInput, passwordError);
      passwordInput.value = "";
      resetPasswordVisibility();

      setSectionAccessible(
        passwordSection,
        [passwordInput, togglePasswordBtn],
        false,
      );
      setSectionAccessible(verifiedSection, [changeUsernameBtn], false);
      setSectionAccessible(usernameSection, [usernameInput], true);

      verifiedAccountText.textContent = "";
      updateSubmitLabel();

      if (clearMessage) hideAlert();

      stageAnnouncer.textContent = "Returned to account verification.";

      window.setTimeout(function () {
        usernameInput.focus();
      }, 390);
    }

    async function resetServerVerification() {
      if (!URLs.reset) return;

      try {
        await postJson(URLs.reset, {});
      } catch (error) {
        showToast(
          "warning",
          "The server verification could not be cleared immediately.",
        );
      }
    }

    function handleRateLimit(response, data, fallbackMessage) {
      const retryAfter = getRetryAfter(response, data);
      const message = data.error || fallbackMessage;

      if (retryAfter > 0) {
        startCooldown(retryAfter, message);
      } else {
        showAlert("warning", message);
      }
    }

    togglePasswordBtn.addEventListener("click", function () {
      if (togglePasswordBtn.disabled) return;

      const visible = passwordInput.type === "password";
      passwordInput.type = visible ? "text" : "password";

      togglePasswordBtn.setAttribute("aria-pressed", String(visible));
      togglePasswordBtn.setAttribute(
        "aria-label",
        visible ? "Hide password" : "Show password",
      );

      togglePasswordIcon.innerHTML = visible
        ? '<span data-icon="eyeOff"></span>'
        : '<span data-icon="eye"></span>';

      window.SriHydrateIcons?.(togglePasswordIcon);
      passwordInput.focus();
    });

    changeUsernameBtn.addEventListener("click", async function () {
      if (isSubmitting || changeUsernameBtn.disabled) return;

      changeUsernameBtn.disabled = true;
      await resetServerVerification();
      transitionToUsernameStage(true);
    });

    usernameInput.addEventListener("input", function () {
      if (usernameInput.hasAttribute("aria-invalid")) {
        clearFieldError(usernameInput, usernameError);
      }
    });

    passwordInput.addEventListener("input", function () {
      if (passwordInput.hasAttribute("aria-invalid")) {
        clearFieldError(passwordInput, passwordError);
      }
    });

    form.addEventListener("submit", async function (event) {
      event.preventDefault();

      if (isSubmitting || submitBtn.disabled) return;

      hideAlert();

      if (currentStage === "username") {
        clearFieldError(usernameInput, usernameError);

        const username = usernameInput.value.trim();

        if (!username) {
          setFieldError(
            usernameInput,
            usernameError,
            "Please enter your administrator username or email.",
          );
          shake(usernameWrap);
          usernameInput.focus();
          return;
        }

        if (!URLs.verify) {
          showAlert(
            "error",
            "The username verification endpoint is not configured.",
          );
          return;
        }

        setLoading(true, "Verifying account...");

        try {
          const result = await postJson(URLs.verify, { username });
          const { response, data } = result;

          if (response.ok && data.ok === true) {
            setLoading(false, "");
            transitionToPasswordStage(
              typeof data.account === "string" && data.account.trim()
                ? data.account.trim()
                : username,
            );
            return;
          }

          setLoading(false, "");

          if (response.status === 429) {
            handleRateLimit(response, data, "Too many verification attempts.");
            return;
          }

          if (response.status >= 500) {
            showAlert(
              "error",
              "The verification service is temporarily unavailable.",
            );
            showToast("error", "Unable to verify the account right now.");
            return;
          }

          const message =
            data.error || "This administrator account could not be verified.";

          setFieldError(usernameInput, usernameError, message);
          showAlert("error", message);
          showToast("error", message);
          shake(usernameWrap);
          usernameInput.focus();
        } catch (error) {
          setLoading(false, "");
          showAlert(
            "error",
            error.message || "Unable to contact the verification service.",
          );
          showToast(
            "error",
            error.message || "Network error. Please try again.",
          );
        }

        return;
      }

      clearFieldError(passwordInput, passwordError);

      const password = passwordInput.value;

      if (!password) {
        setFieldError(
          passwordInput,
          passwordError,
          "Please enter your password.",
        );
        shake(passwordWrap);
        passwordInput.focus();
        return;
      }

      if (!URLs.login) {
        showAlert("error", "The login endpoint is not configured.");
        return;
      }

      setLoading(true, "Signing in...");

      try {
        const result = await postJson(URLs.login, {
          password,
          remember: rememberInput.checked,
        });

        const { response, data } = result;

        if (response.ok && data.ok === true) {
          showAlert(
            "success",
            "Authentication successful. Opening your dashboard...",
          );
          stageAnnouncer.textContent = "Authentication successful.";

          const destination = data.redirect_url;

          if (
            typeof destination === "string" &&
            destination.startsWith("/") &&
            !destination.startsWith("//")
          ) {
            window.location.assign(destination);
            return;
          }

          setLoading(false, "");
          showAlert(
            "error",
            "The server returned an invalid redirect address.",
          );
          return;
        }

        setLoading(false, "");

        if (response.status === 410 || data.code === "verification_expired") {
          const message =
            data.error ||
            "Your verification expired. Verify your username again.";
          transitionToUsernameStage(false);
          showAlert("warning", message);
          showToast("warning", message);
          return;
        }

        if (response.status === 429) {
          handleRateLimit(response, data, "Too many login attempts.");
          return;
        }

        if (response.status >= 500) {
          showAlert("error", "The login service is temporarily unavailable.");
          showToast("error", "Unable to sign in right now.");
          return;
        }

        const message = data.error || "Incorrect password. Please try again.";

        setFieldError(passwordInput, passwordError, message);
        showAlert("error", message);
        shake(passwordWrap);
        passwordInput.select();
        passwordInput.focus();
      } catch (error) {
        setLoading(false, "");
        showAlert(
          "error",
          error.message || "Unable to contact the login service.",
        );
        showToast("error", error.message || "Network error. Please try again.");
      }
    });

    const serverFlash = document.querySelector("#serverFlashData p");

    if (serverFlash) {
      const variant =
        serverFlash.dataset.variant === "success" ? "success" : "error";

      showAlert(variant, serverFlash.textContent.trim());
    }

    updateSubmitLabel();
    usernameInput.focus();
  });
})();
