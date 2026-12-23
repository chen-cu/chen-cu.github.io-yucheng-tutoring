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
   預約前先在站內選年級、科目,再帶進 Google 表單
   - 載入時把預約連結的 href 收進 data-booking-href,點下去只會開選單,
     不會被瀏覽器或外層的 App 搶先開成表單;選好後的連結保留原本的來源參數
   - 測驗結果頁的 #cta-book 已帶年級,不收,直接去表單
   - 沒有 JavaScript 時 href 還在,照舊直接到表單;不支援 showModal 時改用固定定位顯示
   - 選項文字要和表單選項一模一樣,表單改選項時這裡也要改
   -------------------------------------------------------------------------- */
(function bookingPicker() {
  var GRADE_KEY = "entry.2010676688";
  var SUBJECT_KEY = "entry.498788554";
  var GRADES = ["小六", "國一", "國二", "國三", "高一", "高二", "高三"];
  var SUBJECTS = ["國文", "英文", "數學", "社會", "自然", "還不確定"];
  var UNSURE = "還不確定";
  if (!("URL" in window)) return;

  var dialog, go, opener, baseHref = "";

  Array.prototype.forEach.call(document.querySelectorAll('a[href*="docs.google.com/forms"]'), function (a) {
    if (a.id === "cta-book") return;
    a.setAttribute("data-booking-href", a.href);
    a.removeAttribute("href");
    a.removeAttribute("target");
    a.setAttribute("role", "button");
    a.setAttribute("aria-haspopup", "dialog");
    a.tabIndex = 0;
  });

  function options(type, name, values) {
    return values.map(function (v) {
      return '<label><input type="' + type + '" name="' + name + '" value="' + v + '"><span>' + v + "</span></label>";
    }).join("");
  }

  function build() {
    dialog = document.createElement("dialog");
    dialog.className = "booking";
    dialog.setAttribute("aria-labelledby", "booking-title");
    dialog.innerHTML =
      '<div class="booking-inner">' +
      '<div class="booking-head"><h2 id="booking-title" tabindex="-1">先選年級和科目</h2>' +
      '<button type="button" class="booking-close">關閉</button></div>' +
      '<fieldset><legend>孩子幾年級</legend><div class="booking-options">' + options("radio", "booking-grade", GRADES) + "</div></fieldset>" +
      '<fieldset><legend>想補哪一科<small>可以選好幾科</small></legend><div class="booking-options">' + options("checkbox", "booking-subject", SUBJECTS) + "</div></fieldset>" +
      '<a class="btn btn-primary booking-go" target="_blank" rel="noopener">下一步，留聯絡方式</a>' +
      '<p class="booking-hint">選好的會直接帶進 Google 表單，不用再填一次。</p>' +
      "</div>";
    document.body.appendChild(dialog);
    go = dialog.querySelector(".booking-go");

    dialog.addEventListener("change", function (e) {
      if (e.target.name === "booking-subject" && e.target.checked) {
        each('[name="booking-subject"]', function (box) {
          if ((e.target.value === UNSURE) !== (box.value === UNSURE)) box.checked = false;
        });
      }
      update();
    });
    dialog.querySelector(".booking-close").addEventListener("click", close);
    dialog.addEventListener("click", function (e) { if (e.target === dialog) close(); });
    dialog.addEventListener("close", closed);
    go.addEventListener("click", function () { setTimeout(close, 0); });
  }

  var modal = typeof HTMLDialogElement === "function" && Boolean(HTMLDialogElement.prototype.showModal);

  function close() {
    if (modal) { dialog.close(); return; }
    dialog.removeAttribute("open");
    closed();
    if (opener) opener.focus();
  }
  function closed() { document.documentElement.classList.remove("booking-open"); }

  function each(sel, fn) { Array.prototype.forEach.call(dialog.querySelectorAll(sel), fn); }

  function update() {
    var url = new URL(baseHref);
    url.searchParams.delete(GRADE_KEY);
    url.searchParams.delete(SUBJECT_KEY);
    each('[name="booking-grade"]:checked', function (i) { url.searchParams.set(GRADE_KEY, i.value); });
    each('[name="booking-subject"]:checked', function (i) { url.searchParams.append(SUBJECT_KEY, i.value); });
    go.href = url.toString();
  }

  function open(a) {
    if (!dialog) build();
    opener = a;
    baseHref = a.getAttribute("data-booking-href");
    go.setAttribute("data-link-text", (a.textContent || "").trim());
    update();
    if (modal) dialog.showModal();
    else { dialog.classList.add("is-fallback"); dialog.setAttribute("open", ""); }
    dialog.querySelector("#booking-title").focus();
    document.documentElement.classList.add("booking-open");
    if (typeof window.gtag === "function") {
      window.gtag("event", "booking_open", { link_text: (a.textContent || "").trim().slice(0, 40), page_path: location.pathname });
    }
  }

  document.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("[data-booking-href]") : null;
    if (!a) return;
    e.preventDefault();
    open(a);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !modal && dialog && dialog.hasAttribute("open")) { close(); return; }
    if ((e.key === "Enter" || e.key === " ") && e.target.hasAttribute && e.target.hasAttribute("data-booking-href")) {
      e.preventDefault();
      open(e.target);
    }
  });
})();

/* --------------------------------------------------------------------------
   師資頁:科目篩選、介紹先露三行
   -------------------------------------------------------------------------- */
(function teacherList() {
  var filter = document.getElementById("teacher-filter");
  if (!filter) return;
  var status = document.getElementById("teacher-filter-status");
  var cards = Array.prototype.slice.call(document.querySelectorAll(".teacher-card"));
  var buttons = Array.prototype.slice.call(filter.querySelectorAll("button"));

  cards.forEach(function (card, i) {
    var bio = card.querySelector(".teacher-bio");
    var name = card.querySelector(".teacher-name").textContent;
    bio.id = "teacher-bio-" + (i + 1);
    card.classList.add("is-short");
    var toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "teacher-toggle";
    toggle.textContent = "看完整介紹";
    toggle.setAttribute("aria-expanded", "false");
    toggle.setAttribute("aria-controls", bio.id);
    toggle.setAttribute("aria-label", "看" + name + "的完整介紹");
    toggle.addEventListener("click", function () {
      var open = card.classList.toggle("is-short") === false;
      toggle.setAttribute("aria-expanded", String(open));
      toggle.textContent = open ? "收起" : "看完整介紹";
      toggle.setAttribute("aria-label", (open ? "收起" : "看") + name + "的完整介紹");
    });
    card.appendChild(toggle);
  });

  /* 三行以內就放得下的介紹,不需要展開按鈕 */
  function measure() {
    cards.forEach(function (card) {
      if (card.hidden || !card.classList.contains("is-short")) return;
      var bio = card.querySelector(".teacher-bio");
      card.classList.toggle("fits", bio.scrollHeight <= bio.clientHeight + 2);
    });
  }

  filter.addEventListener("click", function (e) {
    var btn = e.target.closest("button");
    if (!btn) return;
    var subject = btn.getAttribute("data-subject");
    var shown = 0;
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b === btn)); });
    cards.forEach(function (card) {
      card.hidden = Boolean(subject) && card.getAttribute("data-subjects").split(" ").indexOf(subject) === -1;
      if (!card.hidden) shown++;
    });
    status.textContent = subject ? "目前顯示 " + shown + " 位" + subject + "老師" : "目前顯示全部老師";
    measure();
  });

  filter.hidden = false;
  measure();
  window.addEventListener("resize", measure);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
})();

/* --------------------------------------------------------------------------
   首頁紅筆考卷:一次只開一題(舊瀏覽器不認得 details 的 name 時補上)
   電腦版說明固定在考卷右邊,所以永遠留一題打開;手機先全部收起,三個紅圈才會同時看到
   -------------------------------------------------------------------------- */
(function examNotes() {
  var items = document.querySelectorAll(".exam-wrong");
  if (!items.length) return;
  var wide = window.matchMedia ? window.matchMedia("(min-width: 900px)") : { matches: false };
  if (!wide.matches) items[0].open = false;
  if (wide.addEventListener) wide.addEventListener("change", function () {
    if (wide.matches && !document.querySelector(".exam-wrong[open]")) items[0].open = true;
  });
  Array.prototype.forEach.call(items, function (item) {
    item.querySelector("summary").addEventListener("click", function (e) {
      if (item.open && wide.matches) e.preventDefault();
    });
    item.addEventListener("toggle", function () {
      if (!item.open) return;
      Array.prototype.forEach.call(items, function (other) { if (other !== item) other.open = false; });
    });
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
      link_text: (a.getAttribute("data-link-text") || a.textContent || "").trim().slice(0, 40),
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
    ".method-facts li", ".teacher-mini", ".step-item", ".faq-item", ".more-link"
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
