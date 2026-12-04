/* Shared cookie consent manager. Optional services load only after explicit consent. */
(() => {
  "use strict";
  if (window.__siteCookieManagerLoaded) return;
  window.__siteCookieManagerLoaded = true;

  const KEY = "site_cookie_consent_v1";
  const VERSION = 1;
  const METRIKA_ID = 114858216;
  const RSYA_PAGE_ID = "20576417";
  let panel = null;

  const readConsent = () => {
    try {
      const value = JSON.parse(localStorage.getItem(KEY) || "null");
      if (value && value.version === VERSION &&
          typeof value.analytics === "boolean" &&
          typeof value.ads === "boolean") return value;
    } catch (_) {}
    return null;
  };

  const saveConsent = (analytics, ads) => {
    const value = {
      version: VERSION,
      analytics: Boolean(analytics),
      ads: Boolean(ads),
      updatedAt: new Date().toISOString()
    };
    try { localStorage.setItem(KEY, JSON.stringify(value)); } catch (_) {}
    return value;
  };

  const loadMetrika = () => {
    if (window.__siteMetrikaLoaded) return;
    window.__siteMetrikaLoaded = true;
    (function (m, e, t, r, i, k, a) {
      m[i] = m[i] || function () { (m[i].a = m[i].a || []).push(arguments); };
      m[i].l = 1 * new Date();
      k = e.createElement(t);
      a = e.getElementsByTagName(t)[0];
      k.async = 1;
      k.src = r;
      k.dataset.siteCookieService = "metrika";
      a.parentNode.insertBefore(k, a);
    })(window, document, "script", "https://mc.yandex.ru/metrika/tag.js?id=" + METRIKA_ID, "ym");
    window.ym(METRIKA_ID, "init", {
      ssr: true, webvisor: true, clickmap: true, ecommerce: "dataLayer",
      referrer: document.referrer, url: location.href,
      accurateTrackBounce: true, trackLinks: true
    });
  };

  const loadRsya = () => {
    if (window.__yandexAutoPlacementLoaded) return;
    window.__yandexAutoPlacementLoaded = true;
    const context = document.createElement("script");
    context.src = "https://yandex.ru/ads/system/context.js";
    context.async = true;
    context.dataset.siteCookieService = "rsya";
    const placement = document.createElement("script");
    placement.dataset.pageId = RSYA_PAGE_ID;
    placement.dataset.siteCookieService = "rsya";
    placement.src = "https://yandex.ru/ads/system/ap-loader.js";
    placement.async = true;
    context.addEventListener("load", () => document.head.appendChild(placement), { once: true });
    context.addEventListener("error", () => { window.__yandexAutoPlacementLoaded = false; }, { once: true });
    document.head.appendChild(context);
  };

  const clearYandexCookies = () => {
    try {
      document.cookie.split(";").map(part => part.split("=")[0].trim())
        .filter(name => /^_ym_/i.test(name))
        .forEach(name => {
          document.cookie = name + "=; Max-Age=0; path=/; SameSite=Lax";
          document.cookie = name + "=; Max-Age=0; path=/; domain=" + location.hostname + "; SameSite=Lax";
        });
    } catch (_) {}
  };

  const closePanel = () => {
    if (panel) panel.remove();
    panel = null;
  };

  const applyConsent = (analytics, ads) => {
    const next = saveConsent(analytics, ads);
    const revokingLoadedService =
      (window.__siteMetrikaLoaded && !next.analytics) ||
      (window.__yandexAutoPlacementLoaded && !next.ads);
    if (revokingLoadedService) {
      clearYandexCookies();
      location.reload();
      return;
    }
    closePanel();
    if (next.analytics) loadMetrika();
    if (next.ads) loadRsya();
  };

  const addStyles = () => {
    if (document.getElementById("site-cookie-styles")) return;
    const style = document.createElement("style");
    style.id = "site-cookie-styles";
    style.textContent =
      '.site-cookie-panel{position:fixed;z-index:2147483000;left:12px;bottom:calc(12px + env(safe-area-inset-bottom));width:min(620px,calc(100vw - 24px));max-height:min(82vh,720px);overflow:auto;padding:18px;border:1px solid #d6cbbd;border-radius:17px;background:#fffdf9;color:#29231d;box-shadow:0 12px 42px rgba(0,0,0,.24);font:14px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}' +
      '.site-cookie-panel *{box-sizing:border-box}.site-cookie-title{margin:0 0 7px;font-size:19px;line-height:1.25;font-weight:800}' +
      '.site-cookie-copy{margin:0 0 10px}.site-cookie-links{margin:0 0 14px;font-size:13px}.site-cookie-panel a{color:#8d4a25;text-decoration:underline;text-underline-offset:2px}' +
      '.site-cookie-actions{display:flex;flex-wrap:wrap;gap:8px}.site-cookie-btn{min-height:42px;padding:9px 13px;border:1px solid #a99a88;border-radius:10px;background:#fffdf9;color:#29231d;font:inherit;font-weight:700;cursor:pointer}' +
      '.site-cookie-btn:focus-visible,.site-cookie-settings:focus-visible{outline:3px solid #c68e4c;outline-offset:2px}.site-cookie-btn-primary{background:#fffdf9;border-color:#a99a88;color:#29231d}' +
      '.site-cookie-settings{position:fixed;z-index:2147482999;right:12px;bottom:calc(12px + env(safe-area-inset-bottom));min-height:36px;padding:7px 11px;border:1px solid #b9aa98;border-radius:999px;background:#fffdf9;color:#29231d;box-shadow:0 3px 14px rgba(0,0,0,.17);font:12px/1.2 system-ui,-apple-system,Segoe UI,sans-serif;font-weight:700;cursor:pointer}' +
      '.site-cookie-advanced{display:grid;gap:10px;margin:14px 0;padding:12px;border:1px solid #e1d8cd;border-radius:12px}.site-cookie-option{display:flex;align-items:flex-start;gap:9px}' +
      '.site-cookie-option input{width:18px;height:18px;margin:2px 0 0;accent-color:#874a2c;flex:0 0 auto}.site-cookie-option strong,.site-cookie-option small{display:block}.site-cookie-option small{color:#685f55;font-size:12px}' +
      '@media(max-width:560px){.site-cookie-panel{left:8px;bottom:calc(8px + env(safe-area-inset-bottom));width:calc(100vw - 16px);padding:15px}.site-cookie-actions{display:grid;grid-template-columns:1fr}.site-cookie-btn{width:100%}.site-cookie-settings{right:8px;bottom:calc(8px + env(safe-area-inset-bottom))}}' +
      '@media(prefers-color-scheme:dark){.site-cookie-panel,.site-cookie-settings{background:#29231e;color:#f5eee6;border-color:#655748}.site-cookie-panel a{color:#efb27b}.site-cookie-btn{background:#342c25;color:#f5eee6;border-color:#766756}.site-cookie-btn-primary{background:#342c25;border-color:#766756;color:#f5eee6}.site-cookie-option small{color:#c9bbaa}.site-cookie-advanced{border-color:#5b4e41}}';
    document.head.appendChild(style);
  };

  const makeButton = (label, className, action) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = className;
    button.textContent = label;
    button.addEventListener("click", action);
    return button;
  };

  const openPanel = (advancedOpen) => {
    closePanel();
    addStyles();
    const saved = readConsent();
    const box = document.createElement("section");
    box.className = "site-cookie-panel";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-label", "Настройки файлов cookie");

    const title = document.createElement("h2");
    title.className = "site-cookie-title";
    title.textContent = "Настройки cookie";
    const copy = document.createElement("p");
    copy.className = "site-cookie-copy";
    copy.textContent = "Сайт использует Яндекс.Метрику для статистики посещений и РСЯ для показа и оценки рекламы. Эти сервисы запускаются только после вашего согласия. Без него сайт продолжит работать, но статистика и реклама не будут подключены.";

    const links = document.createElement("p");
    links.className = "site-cookie-links";
    links.append("Подробнее: ");
    const privacy = document.createElement("a");
    privacy.href = "/privacy.html";
    privacy.textContent = "политика конфиденциальности";
    const yandex = document.createElement("a");
    yandex.href = "https://yandex.ru/legal/cookies_policy/ru/";
    yandex.target = "_blank";
    yandex.rel = "noopener noreferrer";
    yandex.textContent = "политика cookie Яндекса";
    links.append(privacy, " · ", yandex);
    box.append(title, copy, links);

    if (advancedOpen) {
      const advanced = document.createElement("div");
      advanced.className = "site-cookie-advanced";
      const option = (key, heading, description) => {
        const label = document.createElement("label");
        label.className = "site-cookie-option";
        const input = document.createElement("input");
        input.type = "checkbox";
        input.checked = Boolean(saved && saved[key]);
        const text = document.createElement("span");
        const strong = document.createElement("strong");
        strong.textContent = heading;
        const small = document.createElement("small");
        small.textContent = description;
        text.append(strong, small);
        label.append(input, text);
        return { label, input };
      };
      const analytics = option("analytics", "Статистика — Яндекс.Метрика", "Помогает оценивать посещаемость и работу страниц.");
      const ads = option("ads", "Реклама — РСЯ", "Разрешает загрузку рекламного кода и технологий показа рекламы.");
      advanced.append(analytics.label, ads.label);
      const save = makeButton("Сохранить выбор", "site-cookie-btn site-cookie-btn-primary", () => {
        applyConsent(analytics.input.checked, ads.input.checked);
      });
      box.append(advanced, save);
    }

    const actions = document.createElement("div");
    actions.className = "site-cookie-actions";
    actions.append(
      makeButton("Принять всё", "site-cookie-btn site-cookie-btn-primary", () => applyConsent(true, true)),
      makeButton("Отклонить необязательные", "site-cookie-btn", () => applyConsent(false, false)),
      makeButton(advancedOpen ? "Скрыть настройки" : "Настроить", "site-cookie-btn", () => openPanel(!advancedOpen))
    );
    box.append(actions);
    document.body.appendChild(box);
    panel = box;
  };

  const init = () => {
    addStyles();
    const settings = makeButton("Настройки cookie", "site-cookie-settings", () => openPanel(true));
    settings.setAttribute("aria-label", "Открыть настройки cookie");
    document.body.appendChild(settings);
    const saved = readConsent();
    if (!saved) {
      openPanel(false);
      return;
    }
    if (saved.analytics) loadMetrika();
    if (saved.ads) loadRsya();
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();