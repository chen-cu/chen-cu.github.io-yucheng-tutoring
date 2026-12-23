/* ==========================================================================
   五科測驗共用程式。各科頁面先設定 window.QUIZ（題目與文字），再載入這支。
   一定要放在 main.js 前面載入：main.js 會依 UTM 改寫頁面上的預約連結來源。
   ========================================================================== */

/* --------------------------------------------------------------------------
   會考倒數：所有 [data-countdown] 都會填入。
   日期依教育部 115/7/6 臺教授國部字第1155502031號函：116 年 5 月 15、16 日。
   考完自動消失；下一屆日期公布後，在 EXAMS 加一筆就會接著倒數。
   -------------------------------------------------------------------------- */
(function examCountdown() {
  var EXAMS = [
    { year: 116, first: "2027-05-15", last: "2027-05-16", text: "5 月 15 日（六）、16 日（日）考試" }
  ];
  var DAY = 86400000;

  function dayNumber(iso) { return Date.parse(iso + "T00:00:00Z") / DAY; }

  var today = Math.floor((Date.now() + 8 * 3600000) / DAY); // 一律用臺灣日期
  var exam = EXAMS.filter(function (e) { return dayNumber(e.last) >= today; })[0];
  var html = "";

  if (exam) {
    var days = dayNumber(exam.first) - today;
    if (days > 0) {
      html = '<p class="countdown-label">離 ' + exam.year + " 年會考還有</p>" +
        '<p class="countdown-days" role="text" aria-label="' + days + ' 天">' +
        String(days).split("").map(function (d) {
          return '<span class="countdown-digit" aria-hidden="true">' + d + "</span>";
        }).join("") + '<span class="countdown-unit" aria-hidden="true">天</span></p>' +
        '<p class="countdown-date">' + exam.text + "</p>";
    } else {
      html = '<p class="countdown-label">' + exam.year + " 年會考就是今天，加油！</p>";
    }
  }

  Array.prototype.forEach.call(document.querySelectorAll("[data-countdown]"), function (el) {
    el.innerHTML = html;
    if (!html) el.parentNode.removeChild(el);
  });
})();

(function quiz() {
  var QUIZ = window.QUIZ;
  if (!QUIZ) return;

  var QUESTIONS = QUIZ.questions;
  var TOTAL = QUESTIONS.length;
  var SOURCE_KEY = "entry.1670616827";

  function $(id) { return document.getElementById(id); }

  var selectedGrade = "";
  var currentIndex = 0;
  var userAnswers = [];
  var completeSent = false;

  var screenIntro = $("screen-intro");
  var screenQuiz = $("screen-quiz");
  var screenResult = $("screen-result");
  var gradeBtns = document.querySelectorAll(".grade-btn");
  var btnStart = $("btn-start");
  var btnNext = $("btn-next");
  var qPassage = $("q-passage");
  var optList = $("opt-list");
  var transBox = $("trans-box");
  var feedbackBox = $("feedback-box");
  var nextWrap = $("next-wrap");
  var ctaBook = $("cta-book");

  function track(name, params) {
    if (typeof window.gtag !== "function") return;
    params.quiz_subject = QUIZ.id;
    window.gtag("event", name, params);
  }

  function setText(el, text) {
    el.innerHTML = text || "";
    el.classList.toggle("is-hidden", !text);
  }

  function show(screen) {
    [screenIntro, screenQuiz, screenResult].forEach(function (s) {
      s.classList.toggle("is-hidden", s !== screen);
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function restart() {
    currentIndex = 0;
    userAnswers = [];
    $("review-details").removeAttribute("open");
    renderQuestion();
    show(screenQuiz);
  }

  Array.prototype.forEach.call(gradeBtns, function (btn) {
    btn.addEventListener("click", function () {
      selectedGrade = btn.getAttribute("data-grade");
      Array.prototype.forEach.call(gradeBtns, function (b) {
        b.setAttribute("aria-checked", b === btn ? "true" : "false");
      });
      btnStart.disabled = false;
    });
  });

  btnStart.addEventListener("click", function () {
    track("quiz_start", {});
    restart();
  });

  $("btn-retry").addEventListener("click", restart);

  btnNext.addEventListener("click", function () {
    if (currentIndex < TOTAL - 1) {
      currentIndex += 1;
      renderQuestion();
      show(screenQuiz);
    } else {
      renderResult();
      show(screenResult);
    }
  });

  function renderQuestion() {
    var q = QUESTIONS[currentIndex];
    $("q-step").textContent = "第 " + (currentIndex + 1) + " 題 / 共 " + TOTAL + " 題";
    $("q-tag").textContent = q.skill;
    $("q-progress").style.width = ((currentIndex + 1) / TOTAL * 100) + "%";
    $("q-ref").textContent = q.ref;
    setText(qPassage, (q.passageTitle ? '<div class="q-passage-title">' + q.passageTitle + "</div>" : "") + q.passage);
    $("q-stem").innerHTML = q.stem;

    transBox.classList.add("is-hidden");
    feedbackBox.classList.add("is-hidden");
    feedbackBox.classList.remove("is-correct", "is-wrong");
    nextWrap.classList.add("is-hidden");
    btnNext.textContent = currentIndex === TOTAL - 1 ? "看診斷結果" : "下一題";

    optList.innerHTML = "";
    q.options.forEach(function (opt) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "opt-btn";
      btn.setAttribute("data-key", opt.key);
      btn.innerHTML = '<span class="opt-key">' + opt.key + '</span><span class="opt-body">' + opt.text + "</span>";
      btn.addEventListener("click", function () { handleChoice(opt.key); });
      optList.appendChild(btn);
    });
  }

  function zhSpan(opt) {
    return opt.zh ? '<span class="opt-zh">（' + opt.zh + "）</span>" : "";
  }

  function handleChoice(chosenKey) {
    var q = QUESTIONS[currentIndex];
    var isCorrect = chosenKey === q.answer;
    userAnswers[currentIndex] = chosenKey;
    var chosenOpt;

    q.options.forEach(function (opt, i) {
      var btn = optList.children[i];
      btn.disabled = true;
      btn.querySelector(".opt-body").insertAdjacentHTML("beforeend", zhSpan(opt));
      if (opt.key === chosenKey) chosenOpt = opt;
      if (opt.key === q.answer) {
        btn.classList.add("is-correct");
        btn.insertAdjacentHTML("beforeend", '<span class="opt-mark">答案</span>');
      } else if (opt.key === chosenKey) {
        btn.classList.add("is-wrong");
        btn.insertAdjacentHTML("beforeend", '<span class="opt-mark">你選的</span>');
      }
    });

    if (q.zh) {
      $("trans-content").innerHTML = q.passageZh
        ? "<p>" + q.passageZh + '</p><p class="trans-stem">題目：' + q.zh + "</p>"
        : "<p>" + q.zh + "</p>";
      transBox.classList.remove("is-hidden");
    }

    feedbackBox.classList.remove("is-hidden");
    feedbackBox.classList.add(isCorrect ? "is-correct" : "is-wrong");
    $("feedback-head").textContent = isCorrect ? "答對了" : "答錯了，答案是 " + q.answer;
    setText($("feedback-reason"),
      (!isCorrect && chosenOpt.rate ? "全國有 " + chosenOpt.rate + "% 的考生也選 " + chosenKey + "。" : "") + chosenOpt.reason);
    setText($("feedback-note"), q.extraNote);
    setText($("feedback-tip"), isCorrect ? "" : "下次記得：" + q.tip);
    nextWrap.classList.remove("is-hidden");
  }

  function renderReview(q, chosen, ok) {
    var options = q.options.map(function (o) {
      var mark = o.key === q.answer ? '<em class="is-ok">答案</em>' : (o.key === chosen ? '<em class="is-weak">你選的</em>' : "");
      return "<li><strong>" + o.key + '</strong><span class="review-opt-text">' + o.text + zhSpan(o) + mark + "</span>" +
        '<span class="review-opt-why">' + (o.rate ? o.rate + "% 的考生選這個。" : "") + o.reason + "</span></li>";
    }).join("");

    var item = document.createElement("div");
    item.className = "review-item";
    item.innerHTML =
      '<div class="review-item-head">' +
        '<span class="review-item-title">第 ' + q.id + " 題｜" + q.skill + "</span>" +
        '<span class="review-badge ' + (ok ? "is-ok" : "is-weak") + '">' + (ok ? "答對" : "答錯") + "</span>" +
      "</div>" +
      '<p class="review-ans-line">' + (ok ? "你答對了，答案是 " + q.answer : "你選 " + chosen + "，答案是 " + q.answer) + "</p>" +
      (q.zh ? '<div class="review-zh">' + (q.passageZh ? "<p>中譯：" + q.passageZh + '</p><p class="review-zh-stem">題目：' + q.zh + "</p>" : "<p>中譯：" + q.zh + "</p>") + "</div>" : "") +
      '<ul class="review-opts">' + options + "</ul>" +
      (q.extraNote ? '<p class="review-extra">' + q.extraNote + "</p>" : "");
    return item;
  }

  function renderResult() {
    var weakSkills = [];
    var skillGrid = $("skill-grid");
    var reviewList = $("review-list");
    skillGrid.innerHTML = "";
    skillGrid.classList.toggle("is-six", TOTAL === 6);
    reviewList.innerHTML = "";

    QUESTIONS.forEach(function (q, i) {
      var ok = userAnswers[i] === q.answer;
      if (!ok) weakSkills.push(q.skill);
      skillGrid.insertAdjacentHTML("beforeend",
        '<div class="skill-pill ' + (ok ? "is-ok" : "is-weak") + '"><div class="skill-pill-name">' + q.skill +
        '</div><div class="skill-pill-state">' + (ok ? "答對" : "答錯") + "</div></div>");
      reviewList.appendChild(renderReview(q, userAnswers[i], ok));
    });

    var correct = TOTAL - weakSkills.length;

    // 同一次進站只記一次完成；「再測一次」不重複記，才能跟 quiz_start 對得起來
    if (!completeSent) {
      completeSent = true;
      track("quiz_complete", { score: correct });
    }

    $("result-score").textContent = "答對 " + correct + " / " + TOTAL + " 題";
    $("result-grade").textContent = selectedGrade;
    $("result-copy").textContent = weakSkills.length === 0 ? QUIZ.allCorrect
      : weakSkills.length === 1 ? QUIZ.singleWrong[weakSkills[0]]
      : "這次有 " + weakSkills.length + " 題答錯，下面標紅色的就是。不用一次全補，先挑一項開始。不知道該從哪裡開始，可以約一堂免費試教，老師陪你一起看。";

    setText($("result-grade-note"), QUIZ.gradeNote(selectedGrade, weakSkills) ||
      (selectedGrade === "國三" && weakSkills.length ? "先把錯的這幾項弄懂，再回頭刷整份考題。" : ""));

    var countdown = $("result-countdown");
    if (countdown) countdown.classList.toggle("is-hidden", selectedGrade !== "國三");

    // 只補上年級、科目、分數；「來源」保留連結上原本的值（IG、FB、社團進站時 main.js 已經改好）
    var url = new URL(ctaBook.href);
    if (!url.searchParams.get(SOURCE_KEY)) url.searchParams.set(SOURCE_KEY, "官方網站");
    url.searchParams.set("entry.2010676688", selectedGrade);
    url.searchParams.set("entry.498788554", QUIZ.name);
    url.searchParams.set("entry.1890431458", QUIZ.name + "能力測驗｜" + selectedGrade + "｜答對 " + correct + "/" + TOTAL +
      "｜弱點：" + (weakSkills.join("、") || "無"));
    ctaBook.href = url.toString();
  }
})();
