(function () {
  "use strict";

  var ATTR_KEY = "asiakoz_ad_attribution";
  var ATTR_FIELDS = [
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_content",
    "utm_term",
    "gclid",
    "gbraid",
    "wbraid",
  ];

  function readAttr() {
    try {
      var raw = sessionStorage.getItem(ATTR_KEY) || sessionStorage.getItem("asiakoz_laser_utm");
      return raw ? JSON.parse(raw) : {};
    } catch (e) {
      return {};
    }
  }

  function writeAttr(data) {
    try {
      sessionStorage.setItem(ATTR_KEY, JSON.stringify(data));
    } catch (e) {}
  }

  function captureAttribution() {
    var params = new URLSearchParams(location.search);
    var stored = readAttr();
    var next = {};
    var k;
    for (k in stored) if (Object.prototype.hasOwnProperty.call(stored, k)) next[k] = stored[k];
    var found = false;
    ATTR_FIELDS.forEach(function (key) {
      var value = params.get(key);
      if (value) {
        next[key] = value;
        found = true;
      }
    });
    if (!next.landing_page) next.landing_page = location.pathname;
    if (found || !stored.landing_page) writeAttr(next);
    return next;
  }

  function attrLine(attr, lang) {
    var parts = [];
    if (attr.utm_source) parts.push("source=" + attr.utm_source);
    if (attr.utm_medium) parts.push("medium=" + attr.utm_medium);
    if (attr.utm_campaign) parts.push("campaign=" + attr.utm_campaign);
    if (attr.gclid) parts.push("gclid=" + String(attr.gclid).slice(0, 12) + "…");
    if (!parts.length) return "";
    return (lang === "kk" ? "Жарнама: " : "Реклама: ") + parts.join(" · ");
  }

  function appendAttrToText(text, lang) {
    var attr = readAttr();
    var lines = [text];
    var line = attrLine(attr, lang);
    if (line) lines.push("", line);
    if (attr.landing_page) {
      lines.push((lang === "kk" ? "Бет: " : "Страница: ") + attr.landing_page);
    }
    return lines.join("\n");
  }

  function pageLang() {
    var l = (document.documentElement.lang || "ru").toLowerCase();
    return l.indexOf("kk") === 0 ? "kk" : "ru";
  }

  // Generic greetings that say nothing about the page (site default, branch default, KK default).
  var GENERIC_WA =
    /^(Здравствуйте! Хочу записаться в (AsiaKoz|клинику Азиякоз (Алматы|Актау|Шымкент))\.|Сәлеметсіз бе! (AsiaKoz|Азиякөз) клиникасына жазылғым келеді\.?( \((Алматы|Ақтау|Шымкент)\))?)$/;
  var CITY_KK = { "Алматы": "Алматы", "Актау": "Ақтау", "Шымкент": "Шымкент" };

  function decodeWaText(href) {
    var m = String(href || "").match(/[?&]text=([^&]*)/);
    if (!m) return "";
    try {
      return decodeURIComponent(m[1].replace(/\+/g, " "));
    } catch (e) {
      return "";
    }
  }

  function isGenericWa(text) {
    return !text || GENERIC_WA.test(String(text).split("\n")[0].trim());
  }

  function h1Topic(full) {
    var h = document.querySelector("h1");
    var t = h ? (h.textContent || "").replace(/\s+/g, " ").trim() : "";
    if (!full) {
      var head = t.split(/[:?]| — /)[0].trim();
      if (head.length >= 12) t = head;
    }
    return t.slice(0, 90);
  }

  // Page-specific first line for pages whose buttons carry no topic of their own.
  function pageTopicText(lang) {
    var kk = lang === "kk";
    var hi = kk ? "Сәлеметсіз бе! " : "Здравствуйте! ";
    var p = location.pathname.replace(/^\/kk\//, "/");
    var h = h1Topic(false);
    var T = {
      "/doctors/": ["Хочу записаться к врачу. Подскажите, к кому лучше обратиться.", "Дәрігерге жазылғым келеді. Қай дәрігерге барған дұрыс, кеңес беріңізші."],
      "/uslugi/": ["Хочу записаться. Подскажите, какая услуга мне нужна.", "Жазылғым келеді. Маған қай қызмет керек екенін айтып беріңізші."],
      "/prices/": ["Хочу уточнить цену и записаться.", "Бағасын нақтылап, жазылғым келеді."],
      "/kontakty/": ["Хочу записаться на приём.", "Қабылдауға жазылғым келеді."],
      "/o-klinike/": ["Хочу записаться на приём.", "Қабылдауға жазылғым келеді."],
      "/otzyvy-asiakoz-almaty/": ["По отзывам на сайте: хочу записаться на приём.", "Сайттағы пікірлерді оқыдым, қабылдауға жазылғым келеді."],
      "/smile-lasik-prk/": ["Хочу узнать, какая лазерная коррекция мне подходит: SMILE, LASIK или PRK.", "Маған қай лазерлік түзету келетінін білгім келеді: SMILE, LASIK немесе PRK."],
      "/news/": ["Хочу записаться на консультацию.", "Кеңеске жазылғым келеді."],
      "/stati/": ["Хочу записаться на консультацию.", "Кеңеске жазылғым келеді."],
      "/news/smile-aksiya-dekabr-2026/": ["Хочу записаться на ReLEx SMILE по акции в Алматы (600 000 ₸).", "Алматыдағы ReLEx SMILE акциясына (600 000 ₸) жазылғым келеді."],
      "/news/shymkent-ashyldy/": ["Хочу записаться в филиал в Шымкенте.", "Шымкент филиалына жазылғым келеді."],
    };
    if (T[p]) return hi + T[p][kk ? 1 : 0];
    if (/^\/(doctor-[^/]+|[a-z]+\/doctor\/[^/]+)\/$/.test(p) && h) {
      return hi + (kk ? "Дәрігерге жазылғым келеді: " + h + "." : "Хочу записаться к врачу: " + h + ".");
    }
    if (/^\/(stati|news)\/[^/]+\/$/.test(p) && h) {
      return hi + (kk ? "«" + h + "» бойынша сұрағым бар, кеңеске жазылғым келеді." : "Вопрос по теме «" + h + "». Хочу записаться на консультацию.");
    }
    return "";
  }

  // KK pages: turn a Russian generic greeting into Kazakh, keeping the branch name.
  function kkGeneric(text) {
    var m = String(text).match(/Азиякоз (Алматы|Актау|Шымкент)/);
    return "Сәлеметсіз бе! Азиякөз клиникасына жазылғым келеді." + (m ? " (" + CITY_KK[m[1]] + ")" : "");
  }

  function pageFallbackText(lang) {
    var topic = pageTopicText(lang);
    if (topic) return topic;
    // otherwise reuse the most common page-specific text already on the page
    var counts = {};
    var best = "";
    document.querySelectorAll('a[href*="wa.me"]').forEach(function (a) {
      var t = decodeWaText(a.getAttribute("href")).split("\n")[0].trim();
      if (!t || isGenericWa(t)) return;
      if (lang === "kk" && /^Здравствуйте/.test(t)) return;
      counts[t] = (counts[t] || 0) + 1;
      if (!best || counts[t] > counts[best]) best = t;
    });
    return best;
  }

  function enhanceWaLinks() {
    var lang = pageLang();
    var fallback = pageFallbackText(lang);
    document.querySelectorAll('a[href*="wa.me"]').forEach(function (a) {
      var href = a.getAttribute("href") || "";
      if (href.indexOf("wa.me") === -1) return;
      var base = decodeWaText(href);
      if (isGenericWa(base) && base.indexOf("\n") === -1) {
        if (fallback) base = fallback;
        else if (lang === "kk") base = kkGeneric(base);
        else if (!base) base = "Здравствуйте! Хочу записаться в AsiaKoz.";
      }
      if (base.indexOf("Реклама:") !== -1 || base.indexOf("Жарнама:") !== -1) return;
      if (base.indexOf("\nСтраница: ") !== -1 || base.indexOf("\nБет: ") !== -1) return;
      var text = encodeURIComponent(appendAttrToText(base, lang));
      var phone = href.match(/wa\.me\/(\d+)/);
      if (!phone) return;
      a.setAttribute("href", "https://wa.me/" + phone[1] + "?text=" + text);
    });
  }

  function isAdTraffic() {
    var attr = readAttr();
    if (attr.gclid || attr.gbraid || attr.wbraid) return true;
    if (!attr.utm_source) return false;
    var source = String(attr.utm_source).toLowerCase();
    var medium = String(attr.utm_medium || "").toLowerCase();
    return (
      source.indexOf("google") !== -1 ||
      source.indexOf("gads") !== -1 ||
      medium === "cpc" ||
      medium === "ppc" ||
      medium === "paid"
    );
  }

  function injectAdBar() {
    if (document.getElementById("root") || document.getElementById("asiakoz-ad-bar")) return;
    if (!isAdTraffic()) return;
    var lang = pageLang();
    var copy =
      lang === "kk"
        ? {
            title: "Онлайн · 5 минутта жауап",
            sub: "Тегін WhatsApp кеңес",
            cta: "Жазылу",
          }
        : {
            title: "Онлайн · ответ за 5 минут",
            sub: "Бесплатная консультация в WhatsApp",
            cta: "Записаться",
          };
    var wa = document.querySelector('a[href*="wa.me"]');
    if (!wa) return;
    var bar = document.createElement("div");
    bar.id = "asiakoz-ad-bar";
    bar.className = "asiakoz-ad-bar";
    bar.innerHTML =
      '<div class="asiakoz-ad-bar__inner">' +
      '<div><strong>' +
      copy.title +
      "</strong><span>" +
      copy.sub +
      '</span></div><a href="' +
      wa.getAttribute("href") +
      '" target="_blank" rel="noopener" class="asiakoz-ad-bar__btn">' +
      copy.cta +
      "</a></div>";
    document.body.insertBefore(bar, document.body.firstChild);
  }

  function injectStyles() {
    if (document.getElementById("asiakoz-conversion-style")) return;
    var style = document.createElement("style");
    style.id = "asiakoz-conversion-style";
    style.textContent =
      ".asiakoz-ad-bar{position:sticky;top:0;z-index:9998;background:#e8f9fc;border-bottom:1px solid rgba(0,169,193,.2);font-family:system-ui,sans-serif}" +
      ".asiakoz-ad-bar__inner{max-width:1100px;margin:0 auto;padding:8px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px}" +
      ".asiakoz-ad-bar__inner strong{display:block;font-size:13px;color:#0f172a}" +
      ".asiakoz-ad-bar__inner span{display:block;font-size:11px;color:#64748b}" +
      ".asiakoz-ad-bar__btn{background:#15803D;color:#fff!important;text-decoration:none;padding:8px 14px;border-radius:999px;font-size:13px;font-weight:700;white-space:nowrap}" +
      ".wa-funnel{margin:24px 0;padding:20px 16px;border-radius:16px;background:#f8fafc;border:1px solid rgba(15,23,42,.06)}" +
      ".wa-funnel h2{margin:0 0 8px;font-size:1.25rem}" +
      ".wa-funnel ol{display:grid;gap:10px;list-style:none;padding:0;margin:16px 0 0}" +
      "@media(min-width:768px){.wa-funnel ol{grid-template-columns:repeat(3,1fr)}}" +
      ".wa-funnel li{background:#fff;border-radius:12px;padding:14px;border:1px solid rgba(15,23,42,.06)}" +
      ".wa-funnel .step-num{display:inline-flex;width:28px;height:28px;align-items:center;justify-content:center;border-radius:50%;background:#007c8f;color:#fff;font-weight:700;font-size:12px;margin-bottom:8px}";
    document.head.appendChild(style);
  }

  // ~30 pages have no Google Ads tag in their HTML: load it here so gclid is kept and conversions count
  if (typeof window.gtag !== "function") {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {
      window.dataLayer.push(arguments);
    };
    window.gtag("js", new Date());
    window.gtag("config", "AW-17817733574");
    var gs = document.createElement("script");
    gs.async = true;
    gs.src = "https://www.googletagmanager.com/gtag/js?id=AW-17817733574";
    (document.head || document.documentElement).appendChild(gs);
  }

  // ---- Google Search → WhatsApp: own prefill so the ad panel counts these chats (codes П01/П02) ----
  var GOOGLE_KEY = "asiakoz_google_click";
  var GOOGLE_TTL = 30 * 86400000;
  var GOOGLE_PREFILL = {
    ru: "Здравствуйте! Хочу записаться в AsiaKoz. Нашёл вас в Google.",
    kk: "Сәлеметсіз бе! AsiaKoz клиникасына жазылғым келеді. Google-дан таптым.",
  };
  var SITE_PREFILL = [
    "Здравствуйте! Хочу записаться в AsiaKoz.",
    "Сәлеметсіз бе! AsiaKoz клиникасына жазылғым келеді.",
  ];

  function isGoogleAttr(attr) {
    if (attr.gclid || attr.gbraid || attr.wbraid) return true;
    var source = String(attr.utm_source || "").toLowerCase();
    var medium = String(attr.utm_medium || "").toLowerCase();
    return source.indexOf("google") !== -1 && (medium === "cpc" || medium === "ppc" || medium === "paid");
  }

  function rememberGoogle(attr) {
    if (!isGoogleAttr(attr)) return;
    try {
      localStorage.setItem(GOOGLE_KEY, JSON.stringify({ at: Date.now(), gclid: attr.gclid || attr.gbraid || attr.wbraid || "" }));
    } catch (e) {}
  }

  function cameFromGoogle() {
    if (isGoogleAttr(readAttr())) return true;
    try {
      var g = JSON.parse(localStorage.getItem(GOOGLE_KEY) || "null");
      return !!(g && g.at && Date.now() - g.at < GOOGLE_TTL);
    } catch (e) {
      return false;
    }
  }

  function googleText(text, lang) {
    var t = String(text || "");
    if (t.indexOf(GOOGLE_PREFILL.ru) === 0 || t.indexOf(GOOGLE_PREFILL.kk) === 0) return t;
    var useLang = lang;
    for (var i = 0; i < SITE_PREFILL.length; i++) {
      if (t.indexOf(SITE_PREFILL[i]) === 0) {
        useLang = i === 0 ? "ru" : "kk";
        t = t.slice(SITE_PREFILL[i].length).replace(/^\s+/, "");
        break;
      }
    }
    // page-specific text: keep it, without a second greeting
    t = t.replace(/^(Здравствуйте|Сәлеметсіз бе|Салеметсиз бе)!?\s*/i, "");
    return GOOGLE_PREFILL[useLang] + (t ? "\n\n" + t : "");
  }

  function rewriteForGoogle(a) {
    var href = a.getAttribute("href") || "";
    var phone = href.match(/wa\.me\/\+?(\d+)/) || href.match(/[?&]phone=%2B?\+?(\d+)/);
    if (!phone) return;
    var m = href.match(/[?&]text=([^&]*)/);
    var text = "";
    try {
      text = m ? decodeURIComponent(m[1].replace(/\+/g, " ")) : "";
    } catch (e) {}
    var next = googleText(text, pageLang());
    if (next === text) return;
    a.setAttribute("href", "https://wa.me/" + phone[1] + "?text=" + encodeURIComponent(next));
  }

  // capture phase: runs before the click opens WhatsApp, on static pages and SPAs alike
  document.addEventListener(
    "click",
    function (e) {
      var a = e.target && e.target.closest ? e.target.closest('a[href*="wa.me"], a[href*="api.whatsapp.com/send"]') : null;
      if (!a || !cameFromGoogle()) return;
      rewriteForGoogle(a);
    },
    true
  );

  // SPA sticky bar opens WhatsApp with window.open (no link to click): rewrite and count it here
  var nativeOpen = window.open;
  window.open = function (url) {
    var args = Array.prototype.slice.call(arguments);
    var u = String(url || "");
    if (/wa\.me\/|api\.whatsapp\.com\/send/.test(u)) {
      if (cameFromGoogle()) {
        var tmp = document.createElement("a");
        tmp.setAttribute("href", u);
        rewriteForGoogle(tmp);
        args[0] = tmp.getAttribute("href");
      }
      if (typeof window.gtag === "function") {
        window.gtag("event", "conversion", { send_to: "AW-17817733574/ls3DCIGy0ccdEMaTlLBC" });
      }
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({ event: "whatsapp_click", link_url: args[0], page_path: location.pathname });
    }
    return nativeOpen.apply(window, args);
  };

  window.asiakozGoogleWa = { fromGoogle: cameFromGoogle, text: googleText };

  rememberGoogle(captureAttribution());

  document.addEventListener("DOMContentLoaded", function () {
    if (document.getElementById("root")) return;
    captureAttribution();
    injectStyles();
    enhanceWaLinks();
    injectAdBar();
  });

  window.asiakozCaptureAttribution = captureAttribution;
  window.asiakozEnhanceWaLinks = enhanceWaLinks;
})();
