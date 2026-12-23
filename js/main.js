/* ==========================================================================
   宇誠文理家教團 — 網站腳本
   ========================================================================== */

/* --------------------------------------------------------------------------
   手機版右下角浮動泡泡按鈕:捲動到最終 CTA(表單)區塊時自動隱藏,避免重複
   -------------------------------------------------------------------------- */
(function mobileCtaVisibility() {
  var bar = document.getElementById("mobile-cta");
  var contact = document.getElementById("contact");
  var hero = document.getElementById("hero");
  if (!bar || !contact || !("IntersectionObserver" in window)) return;
  if (hero) {
    bar.classList.add("is-hidden");
    var heroObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        bar.classList.toggle("is-hidden", entry.isIntersecting);
      });
    }, { threshold: 0.05 });
    heroObserver.observe(hero);
  }
  var contactObserver = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) bar.classList.add("is-hidden");
      else if (!hero || hero.getBoundingClientRect().bottom < 0) bar.classList.remove("is-hidden");
    });
  }, { threshold: 0.1 });
  contactObserver.observe(contact);
})();

/* --------------------------------------------------------------------------
   表單來源歸因:依網址 UTM 對應並存於 sessionStorage,改寫預約表單來源參數
   -------------------------------------------------------------------------- */
(function syncLeadSource() {
  var STORAGE_KEY = "yc_lead_source";
  var ENTRY_KEY = "entry.1670616827";

  function mapLeadSource(source, campaign) {
    if (campaign === "a1" || campaign === "a2") return "家教社團";
    if (campaign === "c_level") return "地區社團";
    if (source === "facebook" && campaign === "page") return "Facebook 主頁";
    if (source === "instagram") return "Instagram";
    return null;
  }

  var leadSource = null;

  if ("URLSearchParams" in window) {
    var params = new URLSearchParams(location.search);
    var source = (params.get("utm_source") || "").trim().toLowerCase();
    var campaign = (params.get("utm_campaign") || "").trim().toLowerCase();
    var mapped = mapLeadSource(source, campaign);
    if (mapped) {
      leadSource = mapped;
      try {
        sessionStorage.setItem(STORAGE_KEY, mapped);
      } catch (e) {}
    }
  }

  if (!leadSource) {
    try {
      leadSource = sessionStorage.getItem(STORAGE_KEY);
    } catch (e) {}
  }

  if (!leadSource) return;

  var links = document.querySelectorAll('a[href*="docs.google.com/forms"]');
  Array.prototype.forEach.call(links, function (a) {
    try {
      var url = new URL(a.href);
      if (!url.searchParams.has(ENTRY_KEY)) return;
      url.searchParams.set(ENTRY_KEY, leadSource);
      a.href = url.toString();
    } catch (e) {}
  });
})();

/* --------------------------------------------------------------------------
   GA4 轉換事件:點 LINE、點預約表單時各送一個事件
   - line_click:所有 lin.ee 連結
   - booking_click:所有 Google 表單連結
   - ig_click:所有 Instagram 連結
   兩個事件會自動出現在 GA4「事件」報表;要當成「關鍵事件」計算轉換,
   需到 GA4 後台「管理 → 事件」把這兩個事件標記為關鍵事件(一次性設定)。
   -------------------------------------------------------------------------- */
(function trackCtaClicks() {
  document.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a[href]") : null;
    if (!a || typeof window.gtag !== "function") return;
    var href = a.getAttribute("href") || "";
    var name = null;
    if (href.indexOf("lin.ee/") !== -1) name = "line_click";
    else if (href.indexOf("docs.google.com/forms") !== -1) name = "booking_click";
    else if (href.indexOf("instagram.com/") !== -1) name = "ig_click";
    if (!name) return;
    window.gtag("event", name, {
      link_text: (a.textContent || "").trim().slice(0, 40),
      page_path: location.pathname
    });
  });
})();

/* --------------------------------------------------------------------------
   捲動進場動畫(僅首頁 body[data-reveal];減少動態效果或不支援時完全不啟用)
   -------------------------------------------------------------------------- */
(function scrollReveal() {
  if (!document.body.hasAttribute("data-reveal")) return;
  if (!("IntersectionObserver" in window)) return;
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var groups = [
    ".section-title", ".section-lead", ".freebie", ".pain-item", ".hand-note",
    ".method-item", ".teacher-mini", ".step-item", ".faq-item", ".more-link"
  ];
  var targets = [];
  groups.forEach(function (sel) {
    var list = document.querySelectorAll("section:not(.hero) " + sel);
    Array.prototype.forEach.call(list, function (el, i) {
      var sibIndex = Array.prototype.indexOf.call(el.parentNode.children, el);
      el.style.setProperty("--reveal-delay", Math.min(sibIndex, 5) * 0.08 + "s");
      el.classList.add("reveal");
      targets.push(el);
    });
  });

  document.documentElement.classList.add("reveal-ready");
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); }
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });
  targets.forEach(function (el) { io.observe(el); });
})();


/* 老師的紅筆:點圖放大,支援鍵盤與點擊背景關閉 */
(function redPenLightbox() {
  var images = document.querySelectorAll(".redpen-grid img");
  if (!images.length || !document.body) return;
  var dialog = document.createElement("dialog");
  dialog.className = "image-lightbox";
  dialog.setAttribute("aria-label", "放大檢視老師的紅筆");
  dialog.innerHTML = '<button type="button" class="lightbox-close" aria-label="關閉圖片">關閉 ✕</button><img alt=""><p class="lightbox-caption"></p>';
  document.body.appendChild(dialog);
  var largeImage = dialog.querySelector("img");
  var caption = dialog.querySelector(".lightbox-caption");
  var close = dialog.querySelector(".lightbox-close");
  function openImage(image) {
    largeImage.src = image.currentSrc || image.src;
    largeImage.alt = image.alt || "老師的紅筆筆記放大圖片";
    caption.textContent = image.alt || "";
    if (typeof dialog.showModal === "function") dialog.showModal();
  }
  images.forEach(function (image) {
    image.setAttribute("tabindex", "0");
    image.setAttribute("role", "button");
    image.setAttribute("aria-label", (image.alt || "老師的紅筆筆記") + "，點擊放大");
    image.addEventListener("click", function () { openImage(image); });
    image.addEventListener("keydown", function (event) {
      if (event.key === "Enter" || event.key === " ") { event.preventDefault(); openImage(image); }
    });
  });
  close.addEventListener("click", function () { dialog.close(); });
  dialog.addEventListener("click", function (event) { if (event.target === dialog) dialog.close(); });
})();
