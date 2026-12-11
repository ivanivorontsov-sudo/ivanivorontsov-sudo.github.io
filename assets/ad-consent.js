/* Small site footer note only. No analytics, no tracking, no cookie consent panel. */
(() => {
  "use strict";

  const removeLegacyAnalyticsState = () => {
    try {
      const legacyNames = document.cookie
        .split(";")
        .map(part => part.split("=")[0].trim())
        .filter(name => /^_ym_/i.test(name));
      for (const name of legacyNames) {
        document.cookie = name + "=; Max-Age=0; path=/; SameSite=Lax";
        document.cookie = name + "=; Max-Age=0; path=/; domain=" + location.hostname + "; SameSite=Lax";
      }
      localStorage.removeItem("site_cookie_consent_v1");
    } catch (_) {
      // Storage may be unavailable; the page does not depend on it.
    }
  };

  const addFooterNote = () => {
    if (!document.body || document.querySelector("[data-site-footer-note]")) return;

    const note = document.createElement("p");
    note.dataset.siteFooterNote = "true";
    note.style.cssText =
      "max-width:1100px;margin:12px auto 0;padding:0 12px 8px;" +
      "font:12px/1.45 system-ui,sans-serif;text-align:center;" +
      "opacity:.68;overflow-wrap:anywhere";

    const isEnglish = (document.documentElement.lang || "").toLowerCase().startsWith("en");
    note.textContent = isEnglish
      ? "Free hobby project maintained by one enthusiast with extensive AI assistance. The author sets tasks but cannot continuously supervise or manually verify every AI step or change; errors may occur. GitHub Pages may independently process technical request data under its own policy. Please do not email personal or confidential information."
      : "Бесплатный любительский проект одного энтузиаста, создаваемый с активным использованием ИИ. Автор задаёт задачи, но не может непрерывно контролировать каждый шаг ИИ и вручную проверять все промежуточные действия и изменения; возможны ошибки. GitHub Pages может самостоятельно обрабатывать технические сведения запросов по своей политике. Не отправляйте на контактную почту персональные и конфиденциальные данные.";

    const footer = document.querySelector("footer");
    (footer || document.body).appendChild(note);
  };

  const init = () => {
    removeLegacyAnalyticsState();
    addFooterNote();
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();
