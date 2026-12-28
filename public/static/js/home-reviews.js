(() => {
  "use strict";

  const widget = document.querySelector(
    ".elfsight-app-17f60ff7-275c-489d-9b29-af3e5f3a001b",
  );
  if (!widget) return;

  const platformUrl = "https://elfsightcdn.com/platform.js";
  const existingScript = Array.from(document.scripts).some(
    (script) => script.src === platformUrl,
  );
  if (existingScript) return;

  const script = document.createElement("script");
  script.src = platformUrl;
  script.async = true;
  script.dataset.elfsightPlatform = "true";
  document.head.appendChild(script);
})();
