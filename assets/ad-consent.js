/* Yandex.Metrika counter 114858216 (webvisor disabled) + small site footer note. */
(() => {
  "use strict";

  const METRIKA_ID = 114858216;

  const loadMetrika = () => {
    if (window.__siteMetrikaLoaded) return;
    window.__siteMetrikaLoaded = true;
    (function (m, e, t, r, i, k, a) {
      m[i] = m[i] || function () { (m[i].a = m[i].a || []).push(arguments); };
      m[i].l = 1 * new Date();
      for (let j = 0; j < document.scripts.length; j++) {
        if (document.scripts[j].src === r) return;
      }
      k = e.createElement(t);
      a = e.getElementsByTagName(t)[0];
      k.async = 1;
      k.src = r;
      a.parentNode.insertBefore(k, a);
    })(window, document, "script", "https://mc.yandex.ru/metrika/tag.js?id=" + METRIKA_ID, "ym");
    window.ym(METRIKA_ID, "init", {
      ssr: true, webvisor: false, clickmap: true, ecommerce: "dataLayer",
      referrer: document.referrer, url: location.href,
      accurateTrackBounce: true, trackLinks: true
    });
    if (document.body && !document.querySelector('img[src="https://mc.yandex.ru/watch/' + METRIKA_ID + '"]')) {
      const ns = document.createElement("noscript");
      const div = document.createElement("div");
      const img = document.createElement("img");
      img.src = "https://mc.yandex.ru/watch/" + METRIKA_ID;
      img.style.cssText = "position:absolute; left:-9999px;";
      img.alt = "";
      div.appendChild(img);
      ns.appendChild(div);
      document.body.appendChild(ns);
    }
  };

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
      ? "Free hobby project maintained by one enthusiast with extensive AI assistance. The author sets tasks but cannot continuously supervise or manually verify every AI step or change; errors may occur. GitHub Pages may independently process technical request data under its own policy. Please do not email personal or confidential information. The site uses Yandex Metrica visit statistics (Session Replay/Webvisor is not used); details are in the "
      : "Бесплатный любительский проект одного энтузиаста, создаваемый с активным использованием ИИ. Автор задаёт задачи, но не может непрерывно контролировать каждый шаг ИИ и вручную проверять все промежуточные действия и изменения; возможны ошибки. GitHub Pages может самостоятельно обрабатывать технические сведения запросов по своей политике. Не отправляйте на контактную почту персональные и конфиденциальные данные. На сайте используется Яндекс.Метрика для статистики посещений (Вебвизор не используется); подробнее — в ");
    const link = document.createElement("a");
    link.href = "/privacy.html";
    link.style.color = "inherit";
    link.textContent = isEnglish ? "privacy policy" : "политике конфиденциальности";
    note.append(link, ".");

    const footer = document.querySelector("footer");
    (footer || document.body).appendChild(note);
  };

  loadMetrika();

  const init = () => {
    addFooterNote();
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();
