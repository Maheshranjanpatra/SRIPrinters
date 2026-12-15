document.addEventListener("DOMContentLoaded", () => {
  const button = document.getElementById("google-login-btn");
  const overlay = document.getElementById("google-auth-overlay");

  if (!button || !overlay) return;

  let isRedirecting = false;

  button.addEventListener("click", (event) => {
    if (isRedirecting) {
      event.preventDefault();
      return;
    }

    event.preventDefault();
    isRedirecting = true;

    button.classList.add("is-loading");
    button.setAttribute("aria-disabled", "true");

    overlay.classList.add("active");
    overlay.setAttribute("aria-hidden", "false");

    window.setTimeout(() => {
      window.location.assign(button.href);
    }, 1200);
  });
});
