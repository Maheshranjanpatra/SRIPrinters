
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

  const result = document.getElementById("demo-gateway-result");

  if (result?.dataset.result === "failed") {
    window.showErrorToast?.("payment");
  }
});
