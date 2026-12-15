
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-demo-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const choice = form.dataset.demoConfirm;

      const message = choice === "yes"
        ? "Confirm that you have independently checked and received this payment?"
        : "Mark this payment as not received?";

      if (!window.confirm(message)) {
        event.preventDefault();
      }
    });
  });
});
