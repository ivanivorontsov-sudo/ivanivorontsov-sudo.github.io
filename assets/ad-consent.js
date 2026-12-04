/* Yandex auto-placement loader. The official page ID is kept unchanged. */
(() => {
  "use strict";
  if (window.__yandexAutoPlacementLoaded) return;
  window.__yandexAutoPlacementLoaded = true;

  const context = document.createElement("script");
  context.src = "https://yandex.ru/ads/system/context.js";
  context.async = true;

  const placement = document.createElement("script");
  placement.dataset.pageId = "20576417";
  placement.src = "https://yandex.ru/ads/system/ap-loader.js";
  placement.async = true;

  context.addEventListener("load", () => {
    document.head.appendChild(placement);
  }, { once: true });

  document.head.appendChild(context);
})();