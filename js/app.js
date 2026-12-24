// Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
(function () {
  "use strict";
  var REGION = { name: "충주시", zone: "중부" }; // 지역 선택은 단계 3에서 붙인다
  var PREP_DAYS = 21; // 밭 준비: 심기 2~3주 전
  var DAY = 86400000;

  function day(y, md) { var p = md.split("-"); return new Date(y, p[0] - 1, +p[1]); }
  function label(d) { return (d.getMonth() + 1) + "월 " + d.getDate() + "일"; }

  // 오늘 날짜로 작물을 "지금 심어요 / 지금 밭을 준비해요 / 그 밖의 작물"로 나눈다
  function classify(crops, today) {
    var out = { plant: [], prep: [], other: [], next: null };
    crops.forEach(function (c) {
      var times = c.timing.filter(function (t) { return t.region === REGION.zone && t.task === "plant"; });
      var y = today.getFullYear();
      var now = times.filter(function (t) { return today >= day(y, t.start) && today <= day(y, t.end); });
      if (now.length) { out.plant.push({ crop: c, methods: now.map(function (t) { return t.method; }) }); return; }
      var starts = times.map(function (t) {
        var s = day(y, t.start);
        return s > today ? s : day(y + 1, t.start);
      }).sort(function (a, b) { return a - b; });
      if (!starts.length) { out.other.push({ crop: c }); return; }
      var prepFrom = new Date(starts[0].getFullYear(), starts[0].getMonth(), starts[0].getDate() - PREP_DAYS);
      if (today >= prepFrom) { out.prep.push({ crop: c }); return; }
      out.other.push({ crop: c });
      if (!out.next || prepFrom < out.next.date) out.next = { date: prepFrom, name: c.name };
    });
    return out;
  }

  var view, shown = null, readingAt = 0;

  function el(tag, text, cls) {
    var e = document.createElement(tag);
    if (text) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }

  function todayFromAddress() {
    var m = /[?&]date=(\d{4})-(\d{2})-(\d{2})/.exec(location.search);
    var n = m ? new Date(+m[1], m[2] - 1, +m[3]) : new Date();
    return { date: new Date(n.getFullYear(), n.getMonth(), n.getDate()), test: !!m };
  }

  var app, crops;

  // ── 심었어요: 작물마다 한 건을 이 기기에만 저장한다 ──
  var PLACES = ["밭", "화분", "비닐"];

  function iso(d) {
    function two(n) { return (n < 10 ? "0" : "") + n; }
    return d.getFullYear() + "-" + two(d.getMonth() + 1) + "-" + two(d.getDate());
  }

  function parseDay(s) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || "");
    var d = m ? new Date(+m[1], m[2] - 1, +m[3]) : null;
    return d && iso(d) === s ? d : null;
  }

  function loadPlant(id) {
    try {
      var p = JSON.parse(localStorage.getItem("ftt.plant." + id));
      return p && parseDay(p.date) ? p : null;
    } catch (e) { return null; }
  }

  function savePlant(id, p) {
    try {
      if (p) localStorage.setItem("ftt.plant." + id, JSON.stringify(p));
      else localStorage.removeItem("ftt.plant." + id);
      return true;
    } catch (e) { return false; }
  }

  // 심은 날이 1일째. 수확 안내는 확인한 수치가 있는 방법에만 낸다.
  function plantStatus(c, p, today) {
    var past = Math.round((today - parseDay(p.date)) / DAY);
    var h = (c.harvestDays || {})[p.method];
    var tip = "";
    if (h && past >= 0) {
      tip = past < h.from
        ? "수확은 심고 " + h.from + "~" + h.to + "일쯤부터 (" + label(new Date(parseDay(p.date).getTime() + h.from * DAY)) + "쯤)"
        : "겉잎부터 수확할 때가 되었습니다";
    }
    return { days: past < 0 ? "아직 심기 전 날짜입니다" : "심은 지 " + (past + 1) + "일째", tip: tip };
  }

  function plantBox(c, method) {
    var box = el("div", "", "plant");
    var asking = false, message = "";
    function store(p, done) {
      message = savePlant(c.id, p) ? done : "저장하지 못했습니다. 브라우저의 저장 공간 설정을 확인해 주세요.";
      asking = false;
      paint();
    }
    function paint() {
      box.textContent = "";
      var today = todayFromAddress().date;
      var p = loadPlant(c.id);
      if (!p) {
        box.appendChild(button("심었어요", function () {
          store({ v: 1, date: iso(today), method: method, place: "" }, "저장했습니다");
        }, "wide"));
      } else {
        var s = plantStatus(c, p, today);
        var card = el("div", "", "card");
        card.appendChild(el("h3", s.days));
        card.appendChild(el("p", "심은 날: " + parseDay(p.date).getFullYear() + "년 " + label(parseDay(p.date)) + " · " + (p.method === "씨" ? "씨앗" : p.method)));
        if (s.tip) card.appendChild(el("p", s.tip));
        var lab = el("label", "심은 날 고치기", "field");
        var input = el("input");
        input.type = "date"; input.value = p.date; input.max = iso(today);
        input.onchange = function () {
          var d = parseDay(input.value);
          if (d && d <= today) { p.date = input.value; store(p, "날짜를 고쳤습니다"); }
          else { message = "오늘이나 지난 날짜를 골라 주세요"; paint(); }
        };
        lab.appendChild(input); card.appendChild(lab);
        card.appendChild(el("p", "심은 곳 (고르지 않아도 됩니다)"));
        var row = el("div", "", "grid three");
        PLACES.forEach(function (name) {
          var on = p.place === name;
          var b = button((on ? "✓ " : "") + name, function () {
            p.place = on ? "" : name; store(p, "저장했습니다");
          }, on ? "on" : "");
          b.setAttribute("aria-pressed", String(on));
          row.appendChild(b);
        });
        card.appendChild(row);
        if (!asking) {
          card.appendChild(button("기록 지우기", function () { asking = true; message = ""; paint(); }, "wide gap"));
        } else {
          card.appendChild(el("p", "심은 기록을 지울까요?", "notice"));
          var two = el("div", "", "grid");
          two.appendChild(button("지웁니다", function () { store(null, "지웠습니다"); }));
          two.appendChild(button("그만두기", function () { asking = false; paint(); }));
          card.appendChild(two);
        }
        box.appendChild(card);
      }
      if (message) {
        var note = el("p", message, "notice");
        note.setAttribute("role", "status");
        box.appendChild(note);
      }
    }
    paint();
    return box;
  }

  function myCrops(today) {
    var mine = crops.map(function (c) { return { c: c, p: loadPlant(c.id) }; })
      .filter(function (x) { return x.p; });
    if (!mine.length) return;
    app.appendChild(el("h2", "내가 심은 작물"));
    mine.forEach(function (x) {
      var s = plantStatus(x.c, x.p, today);
      var b = button(x.c.name + " · " + s.days, function () { location.hash = x.c.id; }, "wide mine");
      if (s.tip) b.appendChild(el("small", s.tip));
      app.appendChild(b);
    });
  }

  // ── 내 기록: 글. 이 기기에만 저장하고, 저장한 원본 글은 고치지 않는다 ──
  var flash = "";

  function emptyNotes() { return { v: 1, seq: {}, list: [] }; }

  // 번호는 작물·날짜마다 01부터. 지운 번호는 다시 쓰지 않는다.
  function addNote(store, cropName, date, data) {
    var key = iso(date).replace(/-/g, "");
    var n = (store.seq[key] || 0) + 1;
    store.seq[key] = n;
    var note = {
      id: cropName + "_기록_" + key + "_" + (n < 10 ? "0" : "") + n,
      date: iso(date), made: Date.now(), step: data.step, care: data.care || [], text: data.text, differ: !!data.differ, plant: data.plant || null
    };
    store.list.push(note);
    return note;
  }

  // 읽지 못하면 null. 이때는 덮어쓰지 않는다.
  function loadNotes(id) {
    try {
      var raw = localStorage.getItem("ftt.notes." + id);
      if (!raw) return emptyNotes();
      var s = JSON.parse(raw);
      return s && s.seq && Array.isArray(s.list) ? s : null;
    } catch (e) { return null; }
  }

  function saveNotes(id, s) {
    try { localStorage.setItem("ftt.notes." + id, JSON.stringify(s)); return true; } catch (e) { return false; }
  }

  function draft(id, value) {
    try {
      var k = "ftt.draft." + id;
      if (value === undefined) return JSON.parse(localStorage.getItem(k));
      if (value === null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(value));
    } catch (e) {}
    return null;
  }

  function stepTitle(c, step) {
    var s = c.sections.filter(function (x) { return x.title.charAt(0) === step; })[0];
    return s ? s.title.split(":")[0] : "";
  }

  // 7단계 중 하나를 고르고 글을 쓴다. [설명과 달라요]로 들어오면 그 단계가 골라져 있다.
  function writeScreen(c, from) {
    var fromNotes = history.state && history.state.from === "notes";
    var differ = !!stepTitle(c, from);
    var key = differ ? c.id + ".differ." + from : c.id;
    view.appendChild(button(fromNotes ? "← 내 기록으로" : "← 작물로", function () { close(c.id); }));
    view.appendChild(el("h1", c.name + " 글 쓰기"));
    if (differ) view.appendChild(el("p", "설명과 다른 점을 적어 주세요.", "notice"));
    var saved = draft(key) || {};
    var step = stepTitle(c, saved.step) ? saved.step : (differ ? from : "");
    view.appendChild(el("h2", "1. 어느 단계입니까"));
    var row = el("div", "", "grid");
    var marks = [];
    var care = Array.isArray(saved.care) ? saved.care : [];
    var careBox = el("div");
    function keep() { draft(key, area.value || care.length ? { step: step, care: care, text: area.value } : null); }
    c.sections.forEach(function (sec) {
      var no = sec.title.charAt(0), name = stepTitle(c, no).replace(" (중부지방)", "");
      var b = button("", function () { step = no; markAll(); keep(); warn.hidden = true; });
      marks.push(function () {
        var on = step === no;
        b.textContent = (on ? "✓ " : "") + name;
        b.className = on ? "on" : "";
        b.setAttribute("aria-pressed", String(on));
      });
      row.appendChild(b);
    });
    function markAll() { marks.forEach(function (m) { m(); }); careBox.hidden = step !== "④"; labelText(); }
    var labelText = function () {};
    markAll();
    view.appendChild(row);
    // ④ 돌보기를 고르면 한 일을 고른다. 여러 개 고를 수 있고 글은 안 써도 된다.
    careBox.appendChild(el("h3", "무엇을 했습니까"));
    var how = el("div", "", "notice");
    var steps = el("ul");
    ["한 일을 누르면 ✓ 표시가 됩니다. 여러 개 골라도 됩니다.",
     "글은 안 써도 됩니다. 고른 뒤 [저장]만 눌러도 됩니다.",
     "병이나 벌레는 위에서 [⑥ 병해충]을 골라 주세요."].forEach(function (t) { steps.appendChild(el("li", t)); });
    how.appendChild(steps);
    careBox.appendChild(how);
    var careRow = el("div", "", "grid");
    (c.careItems || []).forEach(function (item) {
      var b = button("", function () {
        var i = care.indexOf(item);
        if (i < 0) care.push(item); else care.splice(i, 1);
        mark(); keep(); warn.hidden = true;
      });
      function mark() {
        var on = care.indexOf(item) >= 0;
        b.textContent = (on ? "✓ " : "") + item;
        b.className = on ? "on" : "";
        b.setAttribute("aria-pressed", String(on));
      }
      mark(); careRow.appendChild(b);
    });
    careBox.appendChild(careRow);
    view.appendChild(careBox);
    view.appendChild(el("h2", "2. 기록"));
    var lab = el("label", "", "field");
    var labText = el("span");
    lab.appendChild(labText);
    var area = el("textarea");
    area.rows = 6; area.value = saved.text || "";
    area.oninput = keep;
    lab.appendChild(area); view.appendChild(lab);
    labelText = function () {
      labText.textContent = step === "④" ? "글 (안 써도 됩니다)" : step ? "글 (꼭 적어 주세요)" : "글";
    };
    labelText();
    var warn = el("p", "", "notice");
    warn.hidden = true; warn.setAttribute("role", "alert");
    function tell(t) { warn.textContent = t; warn.hidden = false; }
    view.appendChild(button("저장", function () {
      var text = area.value.trim();
      if (!step) { tell("어느 단계인지 먼저 골라 주세요."); return; }
      var picked = step === "④" ? (c.careItems || []).filter(function (x) { return care.indexOf(x) >= 0; }) : [];
      if (step === "④" && !picked.length) { tell("무엇을 했는지 하나 이상 골라 주세요."); return; }
      if (step !== "④" && !text) { tell("글을 적어 주세요."); return; }
      var s = loadNotes(c.id);
      if (s) addNote(s, c.name, todayFromAddress().date, { step: step, care: picked, text: text, differ: differ, plant: loadPlant(c.id) });
      if (!s || !saveNotes(c.id, s)) { tell("저장하지 못했습니다. 쓴 글을 다른 곳에 옮겨 두세요."); return; }
      draft(key, null);
      flash = "저장했습니다";
      if (fromNotes) history.back();
      else { history.replaceState(history.state, "", "#" + c.id + "/notes"); render(); }
    }, "wide gap"));
    view.appendChild(warn);
  }

  var urls = []; // 목록에 띄운 사진 주소. 화면을 바꿀 때 돌려준다

  function dropUrls() { urls.forEach(function (u) { URL.revokeObjectURL(u); }); urls = []; }

  function notesScreen(c) {
    view.appendChild(button("← 작물로", function () { close(c.id); }));
    view.appendChild(el("h1", c.name + " 내 기록"));
    if (flash) {
      var good = el("p", flash, "notice"); good.setAttribute("role", "status");
      view.appendChild(good); flash = "";
    }
    var two = el("div", "", "grid");
    two.appendChild(button("글 쓰기", function () { go("#" + c.id + "/write"); }));
    two.appendChild(button("사진 넣기", function () { go("#" + c.id + "/photoadd"); }));
    view.appendChild(two);
    view.appendChild(el("p", "기록은 이 기기의 이 브라우저에만 저장됩니다.", "note"));
    var list = el("div");
    view.appendChild(list);
    var asking = "", photos = [], photoError = false;

    function removeBox(card, id, remove) {
      if (asking !== id) {
        card.appendChild(button("지우기", function () { asking = id; paint(); }, "wide gap"));
        return;
      }
      card.appendChild(el("p", "이 기록을 지울까요? 되돌릴 수 없습니다.", "notice"));
      var row = el("div", "", "grid");
      row.appendChild(button("지웁니다", function () { asking = ""; remove(); }));
      row.appendChild(button("그만두기", function () { asking = ""; paint(); }));
      card.appendChild(row);
    }

    function paint() {
      dropUrls();
      list.textContent = "";
      var s = loadNotes(c.id);
      if (!s) list.appendChild(el("p", "지난 글을 읽지 못했습니다.", "notice"));
      if (photoError) list.appendChild(el("p", "지난 사진을 읽지 못했습니다.", "notice"));
      var all = (s ? s.list : []).concat(photos).sort(function (a, b) {
        return a.date !== b.date ? (a.date < b.date ? 1 : -1) : (b.made || 0) - (a.made || 0);
      });
      list.appendChild(el("h2", "지난 기록 " + all.length + "건"));
      if (!all.length) list.appendChild(el("p", "아직 기록이 없습니다. [글 쓰기]나 [사진 넣기]를 눌러 첫 기록을 남겨 보세요."));
      all.forEach(function (n) {
        var d = parseDay(n.date);
        var card = el("div", "", "card");
        card.appendChild(el("h3", stepTitle(c, n.step)));
        card.appendChild(el("p", (d ? d.getFullYear() + "년 " + label(d) : n.date) + (n.differ ? " · 설명과 달라요" : "")));
        if (n.blob) {
          var url = URL.createObjectURL(n.blob);
          urls.push(url);
          var f = el("figure"), img = el("img");
          img.src = url; img.alt = n.text || stepTitle(c, n.step) + " 사진";
          f.appendChild(img); card.appendChild(f);
        }
        if (n.care && n.care.length) card.appendChild(el("p", (n.blob ? "사진: " : "한 일: ") + n.care.join(", ")));
        if (n.pest) card.appendChild(el("p", "병해충: " + n.pest));
        if (n.text) card.appendChild(el("p", n.text, "raw"));
        card.appendChild(el("p", n.id, "note id"));
        if (n.blob) {
          card.appendChild(button(okLabel(n.ok), function () {
            n.ok = !n.ok;
            photoDb("readwrite", function (st) { return st.put(n); }).then(paint, function () { n.ok = !n.ok; paint(); });
          }, n.ok ? "wide on" : "wide"));
          removeBox(card, n.id, function () {
            photoDb("readwrite", function (st) { return st.delete(n.id); }).then(refresh, refresh);
          });
        } else {
          removeBox(card, n.id, function () {
            s.list = s.list.filter(function (x) { return x.id !== n.id; });
            saveNotes(c.id, s); paint();
          });
        }
        list.appendChild(card);
      });
    }

    function refresh() {
      photoList(c.id).then(function (found) { photos = found; photoError = false; },
        function () { photoError = true; })
        .then(function () { if (list.parentNode === view) paint(); });
    }
    paint();
    refresh();
  }

  // ── 내 기록: 사진. 용량이 커서 IndexedDB 에 담는다 ──
  var PHOTO_MAX = 2048;

  // 긴 쪽을 2048픽셀로 줄인다. 새로 그리므로 위치 정보 같은 촬영 정보가 남지 않는다.
  function shrink(file) {
    return new Promise(function (done, fail) {
      var url = URL.createObjectURL(file), img = new Image();
      img.onload = function () {
        var k = Math.min(1, PHOTO_MAX / Math.max(img.naturalWidth, img.naturalHeight));
        var cv = el("canvas");
        cv.width = Math.round(img.naturalWidth * k); cv.height = Math.round(img.naturalHeight * k);
        var g = cv.getContext("2d");
        g.fillStyle = "#fff"; g.fillRect(0, 0, cv.width, cv.height);
        g.drawImage(img, 0, 0, cv.width, cv.height);
        URL.revokeObjectURL(url);
        cv.toBlob(function (b) { if (b) done({ blob: b, w: cv.width, h: cv.height }); else fail(); }, "image/jpeg", 0.85);
      };
      img.onerror = function () { URL.revokeObjectURL(url); fail(); };
      img.src = url;
    });
  }

  // 사진 저장소에 한 가지 일을 하고, 끝난 뒤의 결과를 돌려준다
  function photoDb(mode, work, name) {
    return new Promise(function (done, fail) {
      var open = indexedDB.open(name || "ftt", 1);
      open.onupgradeneeded = function () { open.result.createObjectStore("photos", { keyPath: "id" }); };
      open.onerror = function () { fail(open.error); };
      open.onsuccess = function () {
        var db = open.result, tx = db.transaction("photos", mode);
        var req = work(tx.objectStore("photos"));
        tx.oncomplete = function () { db.close(); done(req.result); };
        tx.onabort = tx.onerror = function () { db.close(); fail(tx.error); };
      };
    });
  }

  function photoList(cropId) {
    return photoDb("readonly", function (st) { return st.getAll(); }).then(function (all) {
      return all.filter(function (x) { return x.crop === cropId; });
    });
  }

  // 사진 번호도 작물·날짜마다 01부터, 지운 번호는 다시 쓰지 않는다
  function photoName(store, cropName, date) {
    var key = iso(date).replace(/-/g, "");
    if (!store.pseq) store.pseq = {};
    var n = (store.pseq[key] || 0) + 1;
    store.pseq[key] = n;
    return cropName + "_사진_" + key + "_" + (n < 10 ? "0" : "") + n + ".jpg";
  }

  // 여러 개 또는 하나를 고르는 단추 묶음
  function chips(names, picked, single, changed) {
    var row = el("div", "", "grid"), marks = [];
    names.forEach(function (name) {
      var b = button("", function () {
        var i = picked.indexOf(name);
        if (i >= 0) picked.splice(i, 1);
        else { if (single) picked.length = 0; picked.push(name); }
        marks.forEach(function (m) { m(); });
        if (changed) changed();
      });
      marks.push(function () {
        var on = picked.indexOf(name) >= 0;
        b.textContent = (on ? "✓ " : "") + name;
        b.className = on ? "on" : "";
        b.setAttribute("aria-pressed", String(on));
      });
      row.appendChild(b);
    });
    marks.forEach(function (m) { m(); });
    return row;
  }

  function okLabel(on) { return (on ? "✓ " : "") + "앱에 써도 됨: " + (on ? "됨" : "안 됨"); }

  function photoAddScreen(c) {
    view.appendChild(button("← 내 기록으로", function () { close(c.id); }));
    view.appendChild(el("h1", c.name + " 사진 넣기"));
    var step = "", care = [], pest = [], picture = null, ok = false, busy = false, preview = "";
    var warn = el("p", "", "notice");
    warn.hidden = true; warn.setAttribute("role", "alert");
    function tell(t) { warn.textContent = t; warn.hidden = !t; }

    view.appendChild(el("h2", "1. 어느 단계입니까"));
    var names = c.sections.map(function (x) { return stepTitle(c, x.title.charAt(0)).replace(" (중부지방)", ""); });
    var chosen = [];
    var extra = el("div");
    view.appendChild(chips(names, chosen, true, function () {
      step = chosen.length ? chosen[0].charAt(0) : "";
      care.length = 0; pest.length = 0; tell("");
      extra.textContent = "";
      if (step === "④") {
        extra.appendChild(el("h3", "무엇의 사진입니까 (안 골라도 됩니다)"));
        extra.appendChild(chips(c.careItems || [], care, false));
      } else if (step === "⑥") {
        extra.appendChild(el("h3", "어느 병해충입니까 (안 골라도 됩니다)"));
        extra.appendChild(chips(c.pests.map(function (p) { return p.name; }).concat("잘 모름"), pest, true));
      }
    }));
    view.appendChild(extra);

    view.appendChild(el("h2", "2. 사진"));
    var shown = el("div");
    function chooser(camera) {
      var input = el("input");
      input.type = "file"; input.accept = "image/*"; input.hidden = true;
      if (camera) input.setAttribute("capture", "environment");
      input.onchange = function () {
        var file = input.files[0];
        input.value = "";
        if (!file) return;
        busy = true; picture = null; shown.textContent = "";
        shown.appendChild(el("p", "사진을 준비하고 있습니다.", "note"));
        tell("");
        shrink(file).then(function (p) {
          picture = p; busy = false; shown.textContent = "";
          var f = el("figure"), img = el("img");
          if (preview) URL.revokeObjectURL(preview);
          preview = URL.createObjectURL(p.blob);
          img.src = preview; img.alt = "고른 사진";
          f.appendChild(img); f.appendChild(el("figcaption", "고른 사진"));
          shown.appendChild(f);
        }, function () {
          busy = false; shown.textContent = "";
          tell("이 사진은 열 수 없습니다. 다른 사진을 골라 주세요.");
        });
      };
      view.appendChild(input);
      return button(camera ? "사진 찍기" : "앨범에서 고르기", function () { input.click(); });
    }
    var row = el("div", "", "grid");
    row.appendChild(chooser(true)); row.appendChild(chooser(false));
    view.appendChild(row);
    view.appendChild(el("p", "여기서 찍은 사진은 [저장]을 누르면 앱에 저장됩니다. 폰 앨범에는 안 남을 수 있습니다.", "notice"));
    view.appendChild(shown);

    var lab = el("label", "한 줄 설명 (안 써도 됩니다)", "field");
    var text = el("input");
    text.type = "text"; text.maxLength = 100;
    lab.appendChild(text); view.appendChild(lab);

    view.appendChild(el("p", "사람 얼굴이나 집 주소가 보이면 [안 됨]으로 두세요.", "note"));
    var okButton = button(okLabel(false), function () {
      ok = !ok;
      okButton.textContent = okLabel(ok); okButton.className = ok ? "wide on" : "wide";
      okButton.setAttribute("aria-pressed", String(ok));
    }, "wide");
    okButton.setAttribute("aria-pressed", "false");
    view.appendChild(okButton);

    var save = button("저장", function () {
      if (!step) { tell("어느 단계인지 먼저 골라 주세요."); return; }
      if (busy) { tell("사진을 준비하고 있습니다. 잠시만 기다려 주세요."); return; }
      if (!picture) { tell("사진을 찍거나 골라 주세요."); return; }
      var store = loadNotes(c.id);
      if (!store) { tell("저장하지 못했습니다. 지난 기록을 읽지 못했습니다."); return; }
      var date = todayFromAddress().date;
      var item = {
        id: photoName(store, c.name, date), v: 1, crop: c.id, date: iso(date), made: Date.now(),
        step: step, care: care.slice(), pest: pest[0] || "", text: text.value.trim(), ok: ok,
        plant: loadPlant(c.id), blob: picture.blob, w: picture.w, h: picture.h
      };
      save.disabled = true;
      // 번호를 먼저 남겨야 같은 번호를 두 번 쓰지 않는다
      if (!saveNotes(c.id, store)) { save.disabled = false; tell("저장하지 못했습니다. 저장 공간을 확인해 주세요."); return; }
      photoDb("readwrite", function (st) { return st.add(item); }).then(function () {
        if (navigator.storage && navigator.storage.persist) navigator.storage.persist();
        if (preview) URL.revokeObjectURL(preview);
        flash = "저장했습니다";
        if (location.hash === "#" + c.id + "/photoadd") history.back();
      }, function () {
        save.disabled = false;
        tell("저장하지 못했습니다. 저장 공간이 부족할 수 있습니다.");
      });
    }, "wide gap");
    view.appendChild(save);
    view.appendChild(warn);
  }

  function cropButton(item) {
    var b = el("button", item.crop.name);
    b.type = "button";
    if (item.methods) b.appendChild(el("small", item.methods.map(function (m) { return "(" + m + ")"; }).join(" ")));
    b.onclick = function () { location.hash = item.crop.id; };
    return b;
  }

  function group(title, items) {
    if (!items.length) return;
    app.appendChild(el("h2", title));
    var g = el("div", "", "grid");
    items.forEach(function (i) { g.appendChild(cropButton(i)); });
    app.appendChild(g);
  }

  function home() {
    var t = todayFromAddress();
    var r = classify(crops, t.date);
    app.appendChild(el("h1", "텃밭에서 밥상까지"));
    app.appendChild(el("p", REGION.name + " 기준입니다", "region"));
    app.appendChild(el("p", (t.test ? "시험 날짜: " : "오늘: ") + t.date.getFullYear() + "년 " + label(t.date), "note"));
    if (!r.plant.length && !r.prep.length) {
      var box = el("div", "", "notice");
      box.appendChild(el("strong", "지금은 심는 철이 아닙니다"));
      if (r.next) box.appendChild(el("p", "다음 할 일: " + label(r.next.date) + "부터 " + r.next.name + " 밭 준비", "note"));
      app.appendChild(box);
    }
    myCrops(t.date);
    group("지금 심어요", r.plant);
    group("지금 밭을 준비해요", r.prep);
    group("그 밖의 작물", r.other);
  }

  function link(name, url) {
    var a = el("a", name);
    a.href = url; a.target = "_blank"; a.rel = "noopener";
    var p = el("p", "", "note"); p.appendChild(a);
    return p;
  }

  // 이름은 왼쪽, [펴기 ▼] / [접기 ▲] 는 같은 줄 맨 오른쪽
  function fold(title, fill) {
    var box = el("div", "", "fold");
    var head = el("div", "", "foldhead");
    var b = el("button", "펴기 ▼", "small");
    var body = el("div");
    b.type = "button"; body.hidden = true;
    b.setAttribute("aria-expanded", "false");
    b.onclick = function () {
      if (!body.firstChild) fill(body);
      body.hidden = !body.hidden;
      b.textContent = body.hidden ? "펴기 ▼" : "접기 ▲";
      b.setAttribute("aria-expanded", String(!body.hidden));
    };
    head.appendChild(el("strong", title)); head.appendChild(b);
    box.appendChild(head); box.appendChild(body);
    return box;
  }

  // 줄 전체가 단추: 요리 이름을 눌러도 펼쳐진다
  function recipeFold(c, r) {
    var box = el("div", "", "fold");
    var head = el("button", "", "row");
    var mark = el("span", "펴기 ▼", "mark");
    var body = el("div");
    head.type = "button"; body.hidden = true;
    head.setAttribute("aria-expanded", "false");
    head.appendChild(el("span", r.name)); head.appendChild(mark);
    head.onclick = function () {
      if (!body.firstChild) fillRecipe(body, c, r);
      body.hidden = !body.hidden;
      mark.textContent = body.hidden ? "펴기 ▼" : "접기 ▲";
      head.setAttribute("aria-expanded", String(!body.hidden));
    };
    box.appendChild(head); box.appendChild(body);
    return box;
  }

  function fillRecipe(body, c, r) {
    if (r.photo) {
      var f = figure({ src: r.photo, alt: r.name + " 요리 사진", caption: "사진: " + c.recipeSource });
      f.firstChild.onerror = function () {
        f.textContent = "";
        f.appendChild(el("p", "사진을 불러오지 못했습니다. 인터넷 연결을 확인해 주세요.", "note"));
      };
      body.appendChild(f);
    }
    body.appendChild(el("p", "재료\n" + r.parts, "raw"));
    r.steps.forEach(function (s) { body.appendChild(el("p", s, "raw")); });
    body.appendChild(el("p", "출처: " + c.recipeSource, "note"));
  }

  function figure(x) {
    var f = el("figure"), i = el("img");
    i.src = x.src; i.alt = x.alt;
    f.appendChild(i); f.appendChild(el("figcaption", x.caption));
    return f;
  }

  function drugList(box, c, pest) {
    box.appendChild(el("p", "판매점에서 확인한 뒤 라벨대로 사용하세요.", "notice"));
    if (!pest.drugs.length) { box.appendChild(el("p", "등록 약제 없음")); return; }
    box.appendChild(el("p", "가나다순이며 추천 순서가 아닙니다. 10a는 약 1,000㎡(300평)입니다.", "note"));
    var list = el("div");
    function add(d) {
      var card = el("div", "", "card");
      card.appendChild(el("strong", d.name));
      d.uses.forEach(function (u) {
        var v = u.values;
        var dl = el("p", "희석 배수·사용량: " + v[0] + "\n사용 시기: " + v[1] + "\n사용 횟수: " + v[2] + "\n사용 방법: " + v[3] +
          "\n등록 대상: " + u.targets.join(", "), "raw");
        card.appendChild(dl);
      });
      list.appendChild(card);
    }
    pest.drugs.slice(0, 5).forEach(add);
    box.appendChild(list);
    if (pest.drugs.length > 5) {
      var more = el("button", "모두 보기 (" + pest.drugs.length + "개)");
      more.type = "button";
      more.onclick = function () { pest.drugs.slice(5).forEach(add); more.remove(); };
      box.appendChild(more);
    }
    box.appendChild(el("p", "출처: " + c.drugSource.name + " (받은 날 " + c.drugSource.date + ")", "note"));
  }

  function block(parent, c, x, method) {
    if (x.only && x.only !== method) return;
    if (x.type === "p") parent.appendChild(el("p", x.text));
    else if (x.type === "list") {
      var ul = el("ul");
      x.items.forEach(function (t) { ul.appendChild(el("li", t)); });
      parent.appendChild(ul);
    } else if (x.type === "img") parent.appendChild(figure(x));
    else if (x.type === "links") x.links.forEach(function (l) { parent.appendChild(link(l[0], l[1])); });
    else if (x.type === "fold") parent.appendChild(fold(x.title, function (body) {
      x.blocks.forEach(function (y) { block(body, c, y, method); });
    }));
    else if (x.type === "table") {
      var t = el("table");
      if (x.caption) t.appendChild(el("caption", x.caption));
      [x.head].concat(x.rows).forEach(function (row, i) {
        var tr = el("tr");
        row.forEach(function (v) { tr.appendChild(el(i ? "td" : "th", v)); });
        t.appendChild(tr);
      });
      parent.appendChild(t);
    } else if (x.type === "pests") c.pests.forEach(function (pest) {
      var card = el("div", "", "card");
      card.appendChild(el("h3", pest.name));
      card.appendChild(el("p", "이렇게 보여요: " + pest.look));
      card.appendChild(el("p", "약 없이 먼저: " + pest.first));
      card.appendChild(fold("등록 약제", function (body) { drugList(body, c, pest); }));
      parent.appendChild(card);
    });
    else if (x.type === "recipes") {
      parent.appendChild(el("h3", "레시피 더 보기"));
      c.recipes.forEach(function (r) { parent.appendChild(recipeFold(c, r)); });
    }
  }

  function savedMethod(c) {
    var v = null;
    try { v = localStorage.getItem("ftt.method." + c.id); } catch (e) {}
    return c.methods.some(function (m) { return m.key === v; }) ? v : c.methods[0].key;
  }

  function backButton() {
    var back = el("button", "← 처음으로");
    back.type = "button";
    back.onclick = function () { location.hash = ""; };
    return back;
  }

  function cropScreen(c, method) {
    method = method || savedMethod(c);
    app.appendChild(backButton());
    app.appendChild(el("h1", c.name));
    var pick = el("div", "", "grid");
    c.methods.forEach(function (m) {
      var on = m.key === method;
      var b = el("button", (on ? "✓ " : "") + m.label, on ? "on" : "");
      b.type = "button"; b.setAttribute("aria-pressed", String(on));
      b.onclick = function () {
        try { localStorage.setItem("ftt.method." + c.id, m.key); } catch (e) {}
        var y = window.scrollY;
        app.textContent = ""; cropScreen(c, m.key); window.scrollTo(0, y);
      };
      pick.appendChild(b);
    });
    app.appendChild(pick);
    app.appendChild(plantBox(c, method));
    app.appendChild(figure(c.photo));
    var groups = photoGroups(c, method);
    if (groups.length) app.appendChild(button("사진 모아보기", function () { go("#" + c.id + "/photos"); }, "wide"));
    function notesButton() { return button("내 기록", function () { go("#" + c.id + "/notes"); }, "wide gap"); }
    app.appendChild(notesButton());
    c.sections.forEach(function (s) {
      var g = groups.filter(function (x) { return x.title === s.title; })[0];
      var head = el("div", "", "stephead");
      head.appendChild(el("h2", s.title));
      if (g) head.appendChild(button("사진 " + g.list.length + "장", function () {
        go("#" + c.id + "/photo/" + encodeURIComponent(g.step) + "/0");
      }, "small"));
      app.appendChild(head);
      s.blocks.forEach(function (x) { block(app, c, x, method); });
      app.appendChild(button("설명과 달라요", function () {
        go("#" + c.id + "/write/" + encodeURIComponent(s.title.charAt(0)));
      }, "small differ"));
    });
    app.appendChild(notesButton());
    app.appendChild(el("h2", "출처와 확인 날짜"));
    app.appendChild(el("p", "확인한 날: " + c.checked));
    c.sources.forEach(function (l) { app.appendChild(link(l[0], l[1])); });
    app.appendChild(backButton());
  }

  // 단계별 그림·사진 목록. 사진이 없는 단계는 담지 않는다.
  function photoGroups(c, method) {
    var groups = [];
    c.sections.forEach(function (s) {
      var list = [];
      (function walk(blocks) {
        blocks.forEach(function (b) {
          if (b.only && b.only !== method) return;
          if (b.type === "img") list.push(b);
          else if (b.type === "fold") walk(b.blocks);
        });
      })(s.blocks);
      if (list.length) groups.push({ title: s.title, step: s.title.charAt(0), list: list });
    });
    return groups;
  }

  // 화면을 옮긴다. 폰의 뒤로 가기로도 돌아올 수 있게 방문 기록을 남긴다.
  function go(hash) {
    if (location.hash.indexOf("/") < 0) readingAt = window.scrollY;
    history.pushState({ ftt: true, from: location.hash.split("/")[1] || "" }, "", hash);
    render();
  }

  function close(cropId) {
    if (history.state && history.state.ftt) history.back();
    else { history.replaceState(null, "", "#" + cropId); render(); }
  }

  function button(text, onclick, cls) {
    var b = el("button", text, cls);
    b.type = "button"; b.onclick = onclick;
    return b;
  }

  // 크게 보기: #작물/photo/단계번호/순번
  function photoScreen(c, method, step, n) {
    var g = photoGroups(c, method).filter(function (x) { return x.step === step; })[0];
    if (!g || !g.list[n]) return false;
    var x = g.list[n];
    function move(k) {
      history.replaceState(history.state, "", "#" + c.id + "/photo/" + encodeURIComponent(step) + "/" + k);
      render();
    }
    view.appendChild(button("닫기", function () { close(c.id); }));
    view.appendChild(el("h2", g.title.split(":")[0] + " · " + (n + 1) + "/" + g.list.length));
    var f = figure(x);
    f.insertBefore(el("p", x.alt), f.lastChild);
    view.appendChild(f);
    if (g.list.length > 1) {
      var row = el("div", "", "grid");
      var prev = button("이전", function () { move(n - 1); });
      var next = button("다음", function () { move(n + 1); });
      prev.disabled = n === 0; next.disabled = n === g.list.length - 1;
      row.appendChild(prev); row.appendChild(next);
      view.appendChild(row);
    }
    return true;
  }

  function galleryScreen(c, method) {
    view.appendChild(button("← 작물로", function () { close(c.id); }));
    view.appendChild(el("h1", c.name + " 사진 모아보기"));
    photoGroups(c, method).forEach(function (g) {
      view.appendChild(el("h2", g.title));
      g.list.forEach(function (x, n) {
        var f = figure(x);
        f.appendChild(button("크게 보기", function () {
          go("#" + c.id + "/photo/" + encodeURIComponent(g.step) + "/" + n);
        }));
        view.appendChild(f);
      });
    });
  }

  function render() {
    var part = location.hash.slice(1).split("/");
    var c = crops.filter(function (x) { return x.id === part[0]; })[0];
    var over = !!c && ["photos", "photo", "notes", "write", "photoadd"].indexOf(part[1]) >= 0;
    var key = c ? c.id : "";

    // 작물 화면은 한 번 만든 것을 그대로 두어, 펼친 칸과 읽던 자리가 남게 한다
    if (!c || shown !== key) {
      app.textContent = "";
      if (c) cropScreen(c); else home();
      shown = key; readingAt = 0;
      if (!over) window.scrollTo(0, 0);
    }
    dropUrls();
    view.textContent = "";
    app.hidden = over; view.hidden = !over;
    if (over) {
      var method = savedMethod(c);
      if (part[1] === "notes") notesScreen(c);
      else if (part[1] === "photoadd") photoAddScreen(c);
      else if (part[1] === "write") writeScreen(c, decodeURIComponent(part[2] || ""));
      else if (part[1] === "photo") {
        if (!photoScreen(c, method, decodeURIComponent(part[2] || ""), Number(part[3]) || 0)) galleryScreen(c, method);
      } else galleryScreen(c, method);
      window.scrollTo(0, 0);
    } else if (c) window.scrollTo(0, readingAt);
  }

  function json(path) {
    return fetch(path, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error(path);
      return r.json();
    });
  }

  function load(base) {
    return json(base + "data/crops.json").then(function (ids) {
      return Promise.all(ids.map(function (id) { return json(base + "data/" + id + ".json"); }));
    });
  }

  window.FTT = { classify: classify, load: load, photoGroups: photoGroups, plantStatus: plantStatus, addNote: addNote, emptyNotes: emptyNotes, photoName: photoName, shrink: shrink, photoDb: photoDb };
  app = document.getElementById("app");
  if (app) {
    view = el("main"); view.id = "view"; view.hidden = true;
    app.parentNode.insertBefore(view, app.nextSibling);
    history.scrollRestoration = "manual";
    load("").then(function (list) {
      crops = list;
      window.addEventListener("hashchange", render);
      render();
    }).catch(function () {
      app.textContent = "자료를 불러오지 못했습니다. 화면을 새로 고쳐 주세요.";
    });
  }
})();
