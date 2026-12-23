/* Shared site footer note. */
(() => {
  "use strict";

  const addFooterNote = () => {
    if (!document.body || document.querySelector("[data-site-footer-note]")) return;
    // Drive Horizon is a fullscreen canvas, so skip the footer note on that page.
    if (/\/games\/drive(?:\/|\/index\.html)?$/.test(location.pathname)) return;

    const note = document.createElement("p");
    note.dataset.siteFooterNote = "true";
    note.style.cssText =
      "max-width:1100px;margin:12px auto 0;padding:0 12px 8px;" +
      "font:12px/1.45 system-ui,sans-serif;text-align:center;" +
      "opacity:.68;overflow-wrap:anywhere";

    const isEnglish = (document.documentElement.lang || "").toLowerCase().startsWith("en");
    note.append(isEnglish
      ? "Free hobby project maintained by one enthusiast with extensive AI assistance. The author sets tasks but cannot continuously supervise or manually verify every AI step or change; errors may occur. GitHub Pages may independently process technical request data under its own policy. Please do not email personal or confidential information. Details are in the "
      : "Бесплатный любительский проект одного энтузиаста, создаваемый с активным использованием ИИ. Автор задаёт задачи, но не может непрерывно контролировать каждый шаг ИИ и вручную проверять все промежуточные действия и изменения; возможны ошибки. GitHub Pages может самостоятельно обрабатывать технические сведения запросов по своей политике. Не отправляйте на контактную почту персональные и конфиденциальные данные. Подробнее — в ");
    const link = document.createElement("a");
    link.href = "/privacy.html";
    link.style.color = "inherit";
    link.textContent = isEnglish ? "privacy policy" : "политике конфиденциальности";
    note.append(link, ".");

    const footer = document.querySelector("footer");
    (footer || document.body).appendChild(note);
  };

  const init = () => {
    addFooterNote();
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();
