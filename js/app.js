// Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
(function () {
  "use strict";
  var HOME_REGION = { name: "충주시", sido: "충청북도", zone: "중부" };
  var TIMING_ZONE = "중부"; // 심는 때 자료는 중부 기준만 있다
  var REGION = savedRegion();
  // 고른 지역은 이 폰에만 저장한다. 고른 적이 없으면 충주시
  function savedRegion() {
    try {
      var r = JSON.parse(localStorage.getItem("ftt.region"));
      if (r && r.code && r.name) return r;
    } catch (e) {}
    return HOME_REGION;
  }
  function setRegion(r) {
    REGION = r.name === HOME_REGION.name ? HOME_REGION : { code: r.code, name: r.name, sido: r.sido, zone: r.zone };
    try {
      if (REGION === HOME_REGION) localStorage.removeItem("ftt.region");
      else localStorage.setItem("ftt.region", JSON.stringify(REGION));
    } catch (e) {}
  }
  var ZONE_NOTE = "심는 때 등 재배시기는 중부기준입니다. 영농에 참고하세요.";
  // 마지막 줄에 한두 글자만 남으면 글자 사이를 조금 좁혀 윗줄에 담는다
  function lines(e) {
    var range = document.createRange(), t = e.firstChild, rows = [];
    for (var i = 0; i < t.length; i++) {
      if (/\s/.test(t.data[i])) continue;
      range.setStart(t, i); range.setEnd(t, i + 1);
      var top = range.getBoundingClientRect().top, row = rows[rows.length - 1];
      if (!row || top - row.top > 5) rows.push(row = { top: top, text: "" });
      row.text += t.data[i];
    }
    return rows;
  }
  function squeeze(e) {
    e.style.letterSpacing = "";
    var rows = lines(e), count = rows.length;
    if (count < 2 || rows[count - 1].text.replace(/[.,!?]/g, "").length > 2) return;
    for (var px = 0.2; px <= 1.4; px += 0.2) {
      e.style.letterSpacing = "-" + px.toFixed(1) + "px";
      if (lines(e).length < count) return;
    }
    e.style.letterSpacing = "";
  }
  function tidy(e) { // 화면 폭이 바뀔 때마다 다시 맞춘다
    if (window.ResizeObserver) {
      var width = 0;
      new ResizeObserver(function () {
        if (e.clientWidth && e.clientWidth !== width) { width = e.clientWidth; squeeze(e); }
      }).observe(e);
    }
    return e;
  }
  var SIDO = { "서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구", "인천광역시": "인천", "대전광역시": "대전", "울산광역시": "울산", "세종특별자치시": "세종", "경기도": "경기", "강원특별자치도": "강원", "충청북도": "충북", "충청남도": "충남", "전북특별자치도": "전북", "전남광주통합특별시": "전남광주", "경상북도": "경북", "경상남도": "경남", "제주특별자치도": "제주" };
  function sidoName(s) { return SIDO[s] || s; }
  // 이름이 같은 곳(고성군)은 시·도를 붙인다
  function regionName(r) { return r.name === "고성군" ? sidoName(r.sido) + " " + r.name : r.name; }
  var PREP_DAYS = 21; // 밭 준비: 심기 2~3주 전
  var DAY = 86400000;

  function day(y, md) { var p = md.split("-"); return new Date(y, p[0] - 1, +p[1]); }
  function label(d) { return (d.getMonth() + 1) + "월 " + d.getDate() + "일"; }

  // 오늘 날짜로 작물을 "지금 심어요 / 지금 밭을 준비해요 / 그 밖의 작물"로 나눈다
  function classify(crops, today) {
    var out = { plant: [], prep: [], other: [], next: null };
    crops.forEach(function (c) {
      var times = c.timing.filter(function (t) { return t.region === TIMING_ZONE && t.task === "plant"; });
      var y = today.getFullYear();
      var now = times.filter(function (t) { return today >= day(y, t.start) && today <= day(y, t.end); });
      if (now.length) { out.plant.push({ crop: c, methods: now.map(function (t) { return t.method; }) }); return; }
      var starts = times.map(function (t) {
        var s = day(y, t.start);
        return s > today ? s : day(y + 1, t.start);
      }).sort(function (a, b) { return a - b; });
      if (!starts.length) { out.other.push({ crop: c }); return; }
      var prepFrom = new Date(starts[0].getFullYear(), starts[0].getMonth(), starts[0].getDate() - PREP_DAYS);
      if (today >= prepFrom) { out.prep.push({ crop: c, start: starts[0] }); return; }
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

  // ── 재배 회차: 한 작물을 한 번 기르는 묶음. 심은 정보도 회차에 담아 이 기기에만 저장한다 ──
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

  // 폰을 바꾸거나 저장을 지워도 번호가 겹치지 않게 뒤에 붙이는 4글자
  function mark4() {
    var abc = "abcdefghjkmnpqrstuvwxyz23456789", out = "";
    for (var i = 0; i < 4; i++) out += abc.charAt(Math.floor(Math.random() * abc.length));
    return out;
  }

  // 이름_종류_날짜_순번_4글자. 순번은 날짜마다 01부터이고 지운 번호는 다시 쓰지 않는다.
  function newId(seq, cropName, kind, date) {
    var key = iso(date).replace(/-/g, "");
    var n = (seq[key] || 0) + 1;
    seq[key] = n;
    return cropName + "_" + kind + "_" + key + "_" + (n < 10 ? "0" : "") + n + "_" + mark4();
  }

  function emptySeasons() { return { v: 1, seq: {}, current: "", list: [] }; }

  function startSeason(store, cropName, date) {
    var season = { id: newId(store.seq, cropName, "회차", date), started: iso(date), plant: null, variety: "", count: "", finished: "", updatedAt: Date.now() };
    store.list.push(season);
    store.current = season.id;
    store.ended = "";
    return season;
  }

  function currentSeason(store) {
    if (!store) return null;
    // 가져오기로 기르는 중인 회차가 둘이 되면, 지금 것을 마친 뒤 남은 것을 이어서 보여 준다
    var open = store.list.filter(function (x) { return !x.finished; });
    return open.filter(function (x) { return x.id === store.current; })[0] || open[open.length - 1] || null;
  }

  // 앱에 처음 저장한 날. 백업한 적이 없을 때 이날부터 날수를 센다
  var FIRST_KEY = "ftt.first.saved";
  function markFirst() {
    try { if (!localStorage.getItem(FIRST_KEY)) localStorage.setItem(FIRST_KEY, iso(todayFromAddress().date)); } catch (e) {}
  }

  function saveSeasons(id, store) {
    try { localStorage.setItem("ftt.seasons." + id, JSON.stringify(store)); markFirst(); return true; } catch (e) { return false; }
  }

  // 읽지 못하면 null. 이때는 덮어쓰지 않는다. 예전 방식의 "심었어요" 기록은 회차로 옮긴다.
  function loadSeasons(c) {
    try {
      var raw = localStorage.getItem("ftt.seasons." + c.id);
      if (raw) {
        var s = JSON.parse(raw);
        return s && s.seq && Array.isArray(s.list) ? s : null;
      }
      var store = emptySeasons(), old = null;
      try { old = JSON.parse(localStorage.getItem("ftt.plant." + c.id)); } catch (e) {}
      if (old && parseDay(old.date)) {
        startSeason(store, c.name, parseDay(old.date)).plant = old;
        if (saveSeasons(c.id, store)) localStorage.removeItem("ftt.plant." + c.id);
      }
      return store;
    } catch (e) { return null; }
  }

  function loadPlant(c) {
    var cur = currentSeason(loadSeasons(c));
    return cur && cur.plant && parseDay(cur.plant.date) ? cur.plant : null;
  }

  // 기록을 남기는데 재배 중인 회차가 없으면 그날로 시작한다. 저장하지 못하면 null.
  function ensureSeason(c, date) {
    var store = loadSeasons(c);
    if (!store) return null;
    var cur = currentSeason(store);
    if (cur) return cur;
    cur = startSeason(store, c.name, date);
    return saveSeasons(c.id, store) ? cur : null;
  }

  // 심은 날이 1일째. 수확 안내는 확인한 수치가 있는 방법에만 낸다.
  function plantStatus(c, p, today) {
    var past = Math.round((today - parseDay(p.date)) / DAY);
    var h = (c.harvestDays || {})[p.method];
    var tip = "";
    if (h && past >= 0) {
      tip = past < h.from
        ? "수확은 " + (c.harvestSince || "심고") + " " + h.from + "~" + h.to + "일쯤부터 (" + label(new Date(parseDay(p.date).getTime() + h.from * DAY)) + "쯤)"
        : c.harvestReady || "수확할 때가 되었습니다";
    } else if (past >= 0 && (c.harvestNote || {})[p.method]) {
      tip = "수확: " + c.harvestNote[p.method];
    }
    return { days: past < 0 ? "아직 심기 전 날짜입니다" : "심은 지 " + (past + 1) + "일째", tip: tip };
  }

  // "나의 영농 상황"의 네 단계
  var STAGES = [["prep", "경작 준비 시작"], ["planted", "심기 완료"], ["harvest", "수확 중"], ["done", "수확 마무리"]];

  // 지금 단계. 방금 마친 회차(store.ended)는 "done", 고른 것이 없으면 ""
  function stageOf(store) {
    var cur = currentSeason(store);
    if (cur) return cur.unset ? "" : cur.harvesting ? "harvest" : cur.plant && parseDay(cur.plant.date) ? "planted" : "prep";
    return endedSeason(store) ? "done" : "";
  }

  function endedSeason(store) {
    if (!store || !store.ended || currentSeason(store)) return null;
    return store.list.filter(function (x) { return x.id === store.ended && x.finished; })[0] || null;
  }

  // 단계를 바꾼다. info: { date: "YYYY-MM-DD" 또는 "", method, outcome, again: 마친 회차를 다시 연다 }
  // 글과 사진은 건드리지 않는다.
  function setStage(store, cropName, today, stage, info) {
    var season = currentSeason(store), ended = endedSeason(store);
    if (!season && ended && info.again) {
      season = ended; season.finished = ""; store.current = season.id; store.ended = "";
    }
    if (!season) {
      season = startSeason(store, cropName, today);
      if (stage === "done") season.byStage = "done";
      // 심은 날을 모른 채 생긴 회차는 만든 날이 시작한 날이 아니다
      if (stage === "done" || (stage !== "prep" && !info.date)) season.noStart = true;
    }
    season.updatedAt = Date.now();
    season.unset = false;
    if (stage === "done") {
      setOutcome(season, info.outcome || { result: "", next: "", harvest: "" });
      season.finished = iso(today);
      store.ended = season.id;
      store.current = "";
      return season;
    }
    season.harvesting = stage === "harvest";
    season.prepping = stage === "prep";   // 밭 준비를 골랐으면 첫 안내는 ②
    var old = season.plant || season.oldPlant;
    if (stage === "prep") season.noStart = false;
    if (stage !== "prep" && info.date) {
      if (season.noStart) { season.started = info.date; season.noStart = false; }
      season.plant = { v: 1, date: info.date, method: old ? old.method : info.method, place: old ? old.place : "" };
      if (info.date < season.started) season.started = info.date;
    } else {
      // 심은 날은 따로 두었다가 다시 고를 때 되살린다
      if (season.plant) season.oldPlant = season.plant;
      season.plant = null;
    }
    return season;
  }

  // [선택 취소]. 남긴 글·사진이 있으면 회차는 두고 선택만 없앤다.
  function clearStage(store, records) {
    var season = currentSeason(store), ended = endedSeason(store);
    var drop = function (x) { store.list = store.list.filter(function (y) { return y !== x; }); };
    if (season) {
      if (records(season.id)) {
        if (season.plant) season.oldPlant = season.plant;
        season.plant = null; season.harvesting = false; season.unset = true; season.updatedAt = Date.now();
      } else { drop(season); store.current = ""; }
    } else if (ended) {
      if (ended.byStage === "done" && !records(ended.id)) drop(ended);
      store.ended = "";
    }
  }

  // 첫 화면 영농 기록장에 보이는 한 줄
  function stageLine(c, season, today) {
    var p = season.plant && parseDay(season.plant.date) ? season.plant : null;
    if (season.harvesting) return { days: "수확 중" + (p ? " · " + plantStatus(c, p, today).days : ""), tip: "" };
    if (p) return plantStatus(c, p, today);
    return { days: season.unset ? "진행 상황 고르기 전" : "경작 준비 중", tip: "" };
  }

  function hasRecords(c, seasonId) {
    var notes = loadNotes(c.id);
    var mine = function (x) { return x.season === seasonId; };
    return !notes || notes.list.some(mine);
  }

  var RESULTS = ["잘됨", "보통", "아쉬움"];

  function pastSeasons(store) {
    return (store ? store.list : []).map(function (x, i) { return { x: x, i: i }; })
      .filter(function (a) { return a.x.finished; })
      .sort(function (a, b) { return a.x.finished !== b.x.finished ? (a.x.finished < b.x.finished ? 1 : -1) : b.i - a.i; })
      .map(function (a) { return a.x; });
  }

  // 마칠 때 남기는 것. 모두 안 적어도 된다.
  function setOutcome(season, o) {
    season.result = o.result; season.next = o.next; season.harvest = o.harvest;
    season.updatedAt = Date.now();
  }

  function outcomeForm(parent, season) {
    var picked = season.result ? [season.result] : [];
    parent.appendChild(el("p", "결과 (안 골라도 됩니다)"));
    var row = chips(RESULTS, picked, true);
    row.className = "grid three";
    parent.appendChild(row);
    function line(name, label, max) {
      var lab = el("label", label, "field");
      var input = el("input");
      input.type = "text"; input.maxLength = max; input.value = season[name] || "";
      lab.appendChild(input); parent.appendChild(lab);
      return input;
    }
    var next = line("next", "다음에는 (안 적어도 됩니다)", 100);
    var harvest = line("harvest", "얼마나 거뒀나 (안 적어도 됩니다)", 50);
    harvest.placeholder = "예: 두 바구니";
    return function () { return { result: picked[0] || "", next: next.value.trim(), harvest: harvest.value.trim() }; };
  }

  // 시작한 날을 모르는 회차. byStage는 이 표시가 생기기 전에 남긴 기록
  function startUnknown(season) { return !season.plant && !!(season.noStart || season.byStage === "done"); }

  function fullDay(s) { var d = parseDay(s); return d ? d.getFullYear() + "년 " + label(d) : s; }

  // 지난 재배 카드 제목의 기간: 12월 25일~27일. 해가 다르거나 올해가 아니면 연도를 붙인다
  function seasonSpan(from, to) {
    var a = parseDay(from), b = parseDay(to);
    if (!b) return "";
    var thisYear = todayFromAddress().date.getFullYear();
    var year = function (d) { return d.getFullYear() + "년 "; };
    if (!a) return (b.getFullYear() !== thisYear ? year(b) : "") + label(b) + " 마무리";
    var across = a.getFullYear() !== b.getFullYear();
    var head = (across || a.getFullYear() !== thisYear ? year(a) : "") + label(a);
    var tail = across ? year(b) + label(b) : a.getMonth() === b.getMonth() ? b.getDate() + "일" : label(b);
    return head + "~" + tail;
  }
  function plantBox(c, method) {
    var box = el("div", "", "plant");
    var asking = "", message = "", chosen = false, pending = null, photoCount = {}, myPhotos = [];
    var editing = "", pastOpen = false, olderOpen = false, dating = "";
    var changing = false, videoSaid = "", editRow = "";   // [바꾸기]를 펼쳤는지
    var typed = null;   // 날짜 칸에 넣은 값. [확인] 전에 단추를 다시 누르면 그대로 보여 준다
    function say(ok, done) {
      chosen = false; pending = null;
      message = ok ? done : "저장하지 못했습니다. 브라우저의 저장 공간 설정을 확인해 주세요.";
      asking = "";
      paint();
    }
    // 저장된 것을 읽어 고치고 다시 저장한다
    function update(change, done) {
      var store = loadSeasons(c);
      if (!store) { say(false); return; }
      change(store, currentSeason(store));
      var cur = currentSeason(store);
      if (cur) cur.updatedAt = Date.now();
      say(saveSeasons(c.id, store), done);
    }
    function confirmBox(parent, kind, question, yes, run) {
      if (asking !== kind) return false;
      parent.appendChild(el("p", question, "notice"));
      var two = el("div", "", "grid");
      two.appendChild(button(yes, run));
      two.appendChild(button("그만두기", function () { asking = ""; paint(); }));
      parent.appendChild(two);
      return true;
    }
    function toggle(text, open, flip) {
      var b = button(text + (open ? " 접기 ▲" : " 펴기 ▼"), function () { flip(); editing = ""; message = ""; paint(); }, "wide gap");
      b.setAttribute("aria-expanded", String(open));
      return b;
    }
    function records(id) { return hasRecords(c, id) || !!photoCount[id]; }
    // 고른 단계는 [확인]을 누를 때까지 저장하지 않는다. 다른 화면으로 나가면 고르기 전 그대로다
    function choose(stage, info) {
      pending = { stage: stage, info: info };
      typed = info.date === undefined ? null : { stage: stage, date: info.date };
      asking = ""; editing = ""; message = ""; chosen = false;
      paint();
    }
    function savePending() {
      var x = pending;
      typed = null;
      pastOpen = false; olderOpen = false;
      changing = false;   // 저장하면 접는다
      update(function (store) { setStage(store, c.name, todayFromAddress().date, x.stage, x.info); },
        x.stage === "done" ? "수확을 마무리했습니다. 영농기록에 남겼습니다." : "저장했습니다");
    }
    var ASK_TEXT = {
      prep: "[확인]을 누르면 경작 준비부터 기록할 수 있습니다.",
      planted: "[확인]을 누르면 저장됩니다.", harvest: "[확인]을 누르면 저장됩니다.",
      done: "[확인]을 누르면 수확을 마무리하고 영농기록에 남깁니다."
    };
    // 누른 단추 바로 아래에 묻는 칸을 연다
    function stageForm(parent, stage, store, again) {
      var today = todayFromAddress().date, season = currentSeason(store) || (again ? endedSeason(store) : null);
      var form = el("div", "", "card ask");
      var two = el("div", "", "grid");
      var stop = button("그만두기", function () { asking = ""; typed = null; paint(); });
      var info = { method: method, again: again };
      if (stage === "done") {
        form.appendChild(el("p", "수확을 마무리할까요? 아래는 안 적어도 됩니다."));
        var read = outcomeForm(form, season || {});
        two.appendChild(button("다음", function () { info.outcome = read(); choose("done", info); }, "ok"));
      } else {
        var old = season && (season.plant || season.oldPlant);
        var lab = el("label", stage === "planted" ? "언제 심었나요?" : "언제 심었나요? (모르면 비워 두세요)", "field");
        var input = el("input");
        input.type = "date"; input.max = iso(today);
        input.value = typed && typed.stage === stage ? typed.date : old ? old.date : stage === "planted" ? iso(today) : "";
        lab.appendChild(input); form.appendChild(lab);
        // 오늘 날짜를 미리 넣어 둔 때만 알린다. 다른 날로 바꾸면 사라진다
        if (stage === "planted" && !old) {
          var hint = el("p", "지금은 오늘 날짜입니다. 다른 날 심었으면 실제 심은 날짜로 바꿔 주세요.", "todayhint");
          var showHint = function () { hint.hidden = input.value !== iso(today); };
          showHint();
          input.addEventListener("input", showHint);
          input.addEventListener("change", showHint);
          form.appendChild(hint);
        }
        if (stage === "harvest") form.appendChild(button("심은 날을 몰라요", function () { input.value = ""; choose("harvest", info); }, "wide unknown"));
        var warn = el("p", "", "notice"); warn.hidden = true; form.appendChild(warn);
        two.appendChild(button("다음", function () {
          var d = input.value ? parseDay(input.value) : null;
          if ((input.value && !d) || (d && d > today) || (!d && stage === "planted")) {
            warn.textContent = "오늘이나 지난 날짜를 골라 주세요"; warn.hidden = false; return;
          }
          info.date = input.value;
          choose(stage, info);
        }, "ok"));
      }
      two.appendChild(stop);
      form.appendChild(two);
      parent.appendChild(form);
    }
    function stages(store, bare) {   // bare: 제목 없이 단추만
      // 날짜 같은 것을 묻는 동안에는 누른 단추에 ✓를 붙인다
      var open = /^(?:stage|again|new|ended):(.+)$/.exec(asking);
      var saved = stageOf(store), now = open ? open[1] : pending ? pending.stage : saved;
      if (!bare) box.appendChild(el("h3", "현재 진행 상황"));
      var growing = !!currentSeason(store);
      STAGES.forEach(function (x) {
        var stage = x[0], on = now === stage;
        if (stage === "done" && !growing) return;
        var b = button((on ? "✓ " : "") + x[1], function () {
          editing = ""; message = ""; chosen = false; pending = null;
          // 고른 단추를 다시 누르면 [확인]·[선택 취소] 칸이 다시 열린다
          if (stage === saved) { asking = ""; chosen = true; message = "지금 고른 진행 상황입니다."; }
          else if (saved === "done") asking = "ended:" + stage;
          // 밭 준비는 더 물을 것이 없다
          else if (stage === "prep") { choose("prep", { method: method }); return; }
          else asking = "stage:" + stage;
          paint();
        }, "wide gap" + (on ? " on" : ""));
        b.setAttribute("aria-pressed", String(on));
        // 단추마다 칸을 나누고, 누른 단추의 칸 안에서 입력과 [확인]이 열린다
        var cell = el("div", "", "stagebox");
        cell.setAttribute("data-stage", stage);
        box.appendChild(cell);
        cell.appendChild(b);
        if (asking === "stage:" + stage) stageForm(cell, stage, store, false);
        if (asking === "again:" + stage) stageForm(cell, stage, store, true);
        if (asking === "new:" + stage) stageForm(cell, stage, store, false);
        if (asking === "ended:" + stage) {
          var form = el("div", "", "card ask");
          form.appendChild(el("p", "마무리한 재배가 있습니다. 어느 쪽인가요?"));
          form.appendChild(button("잘못 마무리했어요 (그 재배를 이어서)", function () {
            if (stage === "prep") { choose("prep", { method: method, again: true }); return; }
            asking = "again:" + stage; paint();
          }, "wide gap"));
          form.appendChild(button("새로 기르기 시작", function () {
            if (stage === "prep") { choose("prep", { method: method }); return; }
            asking = "new:" + stage; paint();
          }, "wide gap"));
          form.appendChild(button("그만두기", function () { asking = ""; paint(); }, "wide gap"));
          cell.appendChild(form);
        }
      });
    }
    // 선택을 취소하면 적어 둔 것이 없어지는가 (글·사진이 있으면 회차가 남는다)
    function wouldLose(store) {
      var x = currentSeason(store) || endedSeason(store);
      if (!x || records(x.id)) return false;
      if (!currentSeason(store) && x.byStage !== "done") return false;
      return !!(x.variety || x.count || (x.plant && x.plant.place) || x.result || x.next || x.harvest);
    }
    function cancelStage() {
      chosen = false;
      update(function (store) { clearStage(store, records); }, "선택을 취소했습니다.\n다시 골라 주세요.");
    }
    // 고른 뒤에 보이는 칸: 안내 말, 오른쪽에 [확인] [선택 취소]
    function chosenBox(store, parent) {
      var note = el("div", "", "notice chosen");
      // 저장하기 전에 어떤 날짜인지 보여 준다
      if (pending && (pending.stage === "planted" || pending.stage === "harvest")) {
        var day = parseDay(pending.info.date);
        note.appendChild(el("p", "심은 날: " + (day ? day.getFullYear() + "년 " + label(day) : "모름"), "plantday"));
      }
      // 마치기 전에 적은 것만 보여 준다
      var o = pending && pending.stage === "done" && pending.info.outcome;
      if (o) [["결과", o.result], ["다음에는", o.next], ["거둔 양", o.harvest]].forEach(function (x) {
        if (x[1]) note.appendChild(el("p", x[0] + ": " + x[1], "plantday"));
      });
      var text = el("p", pending ? ASK_TEXT[pending.stage] : message);
      text.setAttribute("role", "status");
      note.appendChild(text);
      if (!confirmBox(note, "clear", "이 진행 상황에서 적은 내용도 함께 없어집니다. 취소할까요?", "취소합니다", cancelStage)) {
        var row = el("div", "", "answer");
        row.appendChild(button("확인", function () {
          if (pending) { savePending(); return; }
          chosen = false; message = ""; paint();
        }, "ok"));
        row.appendChild(button("선택 취소", function () {
          if (pending) { pending = null; typed = null; message = "선택을 취소했습니다.\n다시 골라 주세요."; paint(); return; }
          if (wouldLose(store)) { asking = "clear"; paint(); } else cancelStage();
        }));
        note.appendChild(row);
      }
      parent.appendChild(note);
    }
    // 수확 중인데 심은 날을 모른다고 저장한 뒤, 알게 되면 바로 넣는다
    function addDay(card, today) {
      if (asking !== "addday") {
        card.appendChild(button("심은 날 넣기", function () { asking = "addday"; message = ""; paint(); }, "wide gap"));
        return;
      }
      var lab = el("label", "언제 심었나요?", "field");
      var input = el("input");
      input.type = "date"; input.max = iso(today);
      lab.appendChild(input); card.appendChild(lab);
      var warn = el("p", "", "notice"); warn.hidden = true; card.appendChild(warn);
      var two = el("div", "", "grid");
      two.appendChild(button("저장", function () {
        var d = parseDay(input.value);
        if (!d || d > today) { warn.textContent = "오늘이나 지난 날짜를 골라 주세요"; warn.hidden = false; return; }
        asking = "";
        update(function (store, cur) {
          var old = cur.oldPlant;
          cur.plant = { v: 1, date: input.value, method: old ? old.method : method, place: old ? old.place : "" };
          if (cur.noStart || input.value < cur.started) cur.started = input.value;
          cur.noStart = false;
        }, "저장했습니다");
      }));
      two.appendChild(button("그만두기", function () { asking = ""; paint(); }));
      card.appendChild(two);
    }
    function say2(parent) {
      var note = el("p", message, "notice");
      note.setAttribute("role", "status");
      parent.appendChild(note);
    }
    function section(kind, title) {
      var part = el("section", "", "block " + kind);
      if (title) part.appendChild(el("h2", title));
      box.appendChild(part);
      return part;
    }
    // 단계 단추 네 개를 한 칸에 담고, 고른 단추 아래에 [확인] 칸을 연다
    function stageGroup(store, bare) {
      var before = box.childNodes.length;
      stages(store, bare);
      var group = el("div", "", bare ? "stagelist" : "group");
      while (box.childNodes.length > before) group.appendChild(box.childNodes[before]);
      return group;
    }
    function openChosen(store) {
      if (store && (pending || (chosen && stageOf(store)))) {
        chosenBox(store, box.querySelector('[data-stage="' + (pending ? pending.stage : stageOf(store)) + '"]') || box);
        return true;
      }
      return false;
    }
    // 진행 상황, 심는 방법, 심은 날, 심은 장소, 품종, 면적·수량. 한 번에 한 줄만 고친다
    function itemList(store, season, p, today) {
      var list = el("div", "", "items");
      function item(key, name, value, body) {
        var row = el("div", "", "item");
        var head = el("div", "", "itemhead");
        var text = el("div", "", "itemtext");
        text.appendChild(el("span", name, "iname"));
        text.appendChild(el("span", value, "ival"));
        head.appendChild(text);
        var open = editRow === key;
        if (body) {
          var b = button(open ? "고치기 ▲" : "고치기 ▼", function () { editRow = open ? "" : key;
            asking = ""; pending = null; chosen = false; typed = null; message = "";
            paint();
          }, "sub item-edit");
          b.setAttribute("aria-expanded", String(open));
          b.setAttribute("data-item", key);
          head.appendChild(b);
        }
        row.appendChild(head);
        if (body && open) body(row);
        list.appendChild(row);
      }
      // 적은 것은 칸을 벗어날 때 저장한다. 그때는 다시 그리지 않는다. 그리면 바로 누른 단추가 사라진다.
      function words(key, name, field, hint) {
        item(key, name, season[field] || "안 적음", function (row) {
          var input = el("input");
          input.type = "text"; input.value = season[field] || ""; input.maxLength = 30;
          input.setAttribute("aria-label", name);
          input.onchange = function () {
            var store = loadSeasons(c), cur = currentSeason(store);
            if (!cur) return false;
            cur[field] = input.value.trim(); cur.updatedAt = Date.now();
            if (!saveSeasons(c.id, store)) { say(false); return false; }
          };
          var wrap = el("div", "", "field");
          wrap.appendChild(input); row.appendChild(wrap);
          if (hint) row.appendChild(el("p", hint, "note example"));
          row.appendChild(button("저장", function () {
            if (input.onchange() === false) return;
            editRow = ""; say(true, "저장했습니다");
          }, "sub item-save"));
        });
      }
      var stage = stageOf(store), found = STAGES.filter(function (x) { return x[0] === stage; })[0];
      item("stage", "현재 진행 상황", found ? found[1] : "고르기 전", function (row) {
        row.appendChild(stageGroup(store, true));
      });
      var now = p && p.method ? p.method : method;
      var names = c.methods.map(function (m) { return [m.key, m.label.replace(/(으로|로) 시작$/, "")]; });
      var shown = names.filter(function (x) { return x[0] === now; })[0];
      item("method", "심는 방법", shown ? shown[1] : now, names.length < 2 ? null : function (row) {
        var pick = el("div", "", "grid");
        names.forEach(function (x) {
          var on = x[0] === now;
          var b = button((on ? "✓ " : "") + x[1], function () {
            // 심은 기록이 있으면 그 기록의 방법도 함께 고친다
            if (p) update(function (store, cur) { cur.plant.method = x[0]; }, "저장했습니다");
            box.setMethod(x[0]);
          }, on ? "on" : "");
          b.setAttribute("aria-pressed", String(on));
          pick.appendChild(b);
        });
        row.appendChild(pick);
      });
      if (p || season.harvesting) {
        var day = p ? parseDay(p.date) : null;
        item("day", "심은 날", day ? day.getFullYear() + "년 " + label(day) : "모름", function (row) {
          var input = el("input");
          input.type = "date"; input.value = p ? p.date : ""; input.max = iso(today);
          input.setAttribute("aria-label", "심은 날");
          input.onchange = function () {
            var d = parseDay(input.value);
            if (d && d <= today) {
              editRow = "";
              update(function (store, cur) {
                var old = cur.oldPlant;
                if (cur.plant) cur.plant.date = input.value;
                else cur.plant = { v: 1, date: input.value, method: old ? old.method : method, place: old ? old.place : "" };
                if (cur.noStart || input.value < cur.started) cur.started = input.value;
                cur.noStart = false;
              }, "날짜를 고쳤습니다");
            } else { message = "오늘이나 지난 날짜를 골라 주세요"; paint(); }
          };
          var wrap = el("div", "", "field");
          wrap.appendChild(input); row.appendChild(wrap);
        });
      }
      if (p) item("place", "심은 장소", p.place || "안 적음", function (row) {
        var pick = el("div", "", "grid three");
        PLACES.forEach(function (name) {
          var on = p.place === name;
          var b = button((on ? "✓ " : "") + name, function () {
            editRow = "";
            update(function (store, cur) { cur.plant.place = on ? "" : name; }, "저장했습니다");
          }, on ? "on" : "");
          b.setAttribute("aria-pressed", String(on));
          pick.appendChild(b);
        });
        row.appendChild(pick);
      });
      if (p || season.harvesting) {
        words("variety", "품종", "variety", "");
        words("count", "면적·수량", "count", "예: 3평, 12포기");
      }
      return list;
    }
    // [바꾸기] 맨 아래: 내 작물에서 빼기. 빼면 첫 화면의 "새로 키울 작물 고르기"에 다시 나온다.
    // 기록이 있으면 지우지 않고 마친 재배로 옮긴다
    function leavePart(parent, season) {
      var kept = records(season.id);
      var question = kept
        ? "지금 키우는 작물에서 뺄까요?\n기록은 지우지 않고\n[수확 마무리]로 남깁니다."
        : "지금 키우는 작물에서 뺄까요?\n적어 둔 내용은 사라집니다.";
      if (confirmBox(parent, "leave", question, "뺍니다", function () {
        changing = false; editRow = "";
        update(function (store) {
          if (kept) setStage(store, c.name, todayFromAddress().date, "done", {});
          else clearStage(store, records);
        }, kept ? "지금 키우는 작물에서 뺐습니다. 기록은 영농기록에 남겼습니다." : "지금 키우는 작물에서 뺐습니다.");
      })) return;
      parent.appendChild(button("지금 키우는 작물에서 빼기", function () {
        asking = "leave"; editRow = ""; pending = null; chosen = false; typed = null; message = "";
        paint();
      }, "sub leave"));
    }
    // ② 지금 상황 한 줄과 [바꾸기]
    function statusPart(store, season, today) {
      var p = season.plant && parseDay(season.plant.date) ? season.plant : null;
      var part = section("b-status");
      var started = parseDay(season.started);
      var head = el("div", "", "statusline");
      head.appendChild(el("strong", season.harvesting ? "수확 중" + (p ? " · " + plantStatus(c, p, today).days : "")
        : p ? plantStatus(c, p, today).days : season.unset ? "남겨 둔 재배 기록" : "경작 준비 중"));
      var change = button(changing ? "바꾸기 ▲" : "바꾸기 ▼", function () {
        changing = !changing; editRow = "";
        asking = ""; pending = null; chosen = false; typed = null; message = "";
        paint();
      }, "sub change");
      change.setAttribute("aria-expanded", String(changing));
      head.appendChild(change);
      part.appendChild(head);
      if (season.harvesting && !p) {
        part.appendChild(el("p", "심은 날: 모름"));
        if (!changing) addDay(part, today);
      } else if (!p) {
        part.appendChild(el("p", "시작한 날: " + (startUnknown(season) ? "모름" : started.getFullYear() + "년 " + label(started))));
      } else {
        // 펼친 동안에는 아래 "심은 정보"에 날짜가 있으므로 여기서는 뺀다
        if (!changing) part.appendChild(el("p", "심은 날: " + parseDay(p.date).getFullYear() + "년 " + label(parseDay(p.date)) + " · " + (p.method === "씨" ? "씨앗" : p.method)));
        var tip = season.harvesting ? "" : plantStatus(c, p, today).tip;
        if (tip) part.appendChild(el("p", tip));
      }
      [].forEach.call(part.children, function (n) { if (n.tagName === "P") n.classList.add("dot"); });
      if (message && !pending && !chosen) say2(part);
      if (!changing) return;
      part.appendChild(itemList(store, season, p, today));
      leavePart(part, season);
      openChosen(store);   // 고른 단추가 화면에 붙은 뒤에 그 아래에 [확인] 칸을 연다
    }
    // ③ 기록 추가하기. 단계는 자동으로 골라 두고, 글·음성·사진 화면에서 바꾼다
    function addPart(season, today) {
      var part = section("b-new", c.name + " 기록 추가하기");
      var notes = loadNotes(c.id);
      var step = guessStep(c, season, notes ? notes.list : [], today);
      var row = el("div", "", "grid three");
      [["✏ 글", "/write", "rec-text"], ["🎤 음성", "/voiceadd", "rec-voice"], ["📷 사진", "/photoadd", "rec-photo"]].forEach(function (x) {
        row.appendChild(button(x[0], function () { pre = { crop: c.id, step: step }; go("#" + c.id + x[1]); }, x[2]));
      });
      part.appendChild(row);
      part.appendChild(el("h3", "이런 장면을 남겨 보세요"));
      var list = el("ul", "", "shots");
      list.appendChild(el("li", "사진: " + GUIDE[step][0]));
      list.appendChild(el("li", "10초 영상: " + GUIDE[step][1]));
      part.appendChild(list);
      var marked = !!(stepMarks(notes, myPhotos, season.id)[step] || {}).video;
      var video = button(marked ? "✓ 영상 찍음" : "영상 찍었어요", function () {
        var store = loadNotes(c.id);
        if (store) addNote(store, c.name, today, { season: season.id, step: step, text: "", video: true, plant: season.plant });
        videoSaid = store && saveNotes(c.id, store) ? "표시했습니다. 지우려면 아래 최근 기록에서 지웁니다." : "저장하지 못했습니다.";
        paint();
      }, "sub gap video");
      video.disabled = marked;
      part.appendChild(video);
      part.appendChild(el("p", "영상은 앱에 담기지 않습니다.", "note"));
      if (videoSaid) { var said = el("p", videoSaid, "notice"); said.setAttribute("role", "status"); part.appendChild(said); }
    }
    // ④ 이번 재배의 최근 기록 3건. [지난 기록]과 같은 한 줄 목록이고, 펼친 줄은 화면마다 따로 둔다
    var recent = { record: "", season: "", asking: "", editing: "", saved: "" }, edited = "";
    var recentAct = {
      state: recent,
      redraw: function () { paint(); },
      remove: function (n) {
        var failed = function () { var bad = el("p", "지우지 못했습니다.", "notice"); box.insertBefore(bad, box.firstChild); };
        var store = loadNotes(c.id);
        if (store && store.list.some(function (x) { return x.id === n.id; })) {
          store.list = store.list.filter(function (x) { return x.id !== n.id; });
          if (saveNotes(c.id, store)) box.refresh(); else failed();
          return;
        }
        photoDb("readwrite", function (st) { return st.delete(n.id); }).then(function () {
          myPhotos = myPhotos.filter(function (x) { return x.id !== n.id; }); box.refresh();
        }, failed);
      }
    };
    function recentPart(season) {
      var part = section("b-recent card rows", "최근 기록");
      var notes = loadNotes(c.id);
      if (edited) {
        var good = el("p", "✓ " + edited, "notice ok"); good.setAttribute("role", "status");
        part.appendChild(good);
      }
      if (!notes) part.appendChild(el("p", "지난 글을 읽지 못했습니다.", "notice"));
      var mine = (notes ? notes.list : []).concat(myPhotos)
        .filter(function (x) { return x.season === season.id; }).sort(newestFirst).slice(0, 3);
      mine.forEach(function (n) { part.appendChild(recordRow(c, n, recentAct)); });
      if (!mine.length && notes) part.appendChild(el("p", "아직 이번 재배 기록이 없습니다."));
      // 지난 회차까지 여는 단추라 최근 기록 덩어리 밖에 따로 둔다
      section("b-mine").appendChild(button("📒 영농기록 모두 보기", function () { go("#" + c.id + "/notes"); }, "wide gap"));
    }
    function paint() {
      box.textContent = "";
      var today = todayFromAddress().date;
      var store = loadSeasons(c), season = currentSeason(store), before = pastSeasons(store);
      if (season) {
        statusPart(store, season, today);
        addPart(season, today);
        recentPart(season);
      } else {
        changing = false; videoSaid = "";
        if (store) box.appendChild(stageGroup(store));
        if (!openChosen(store) && message) say2(box);
      }
      if (box.onpaint) box.onpaint();
    }
    // 기록 화면에서 돌아오면 그사이 생긴 회차와 기록을 다시 읽는다
    box.refresh = function () {
      asking = ""; editing = ""; message = ""; chosen = false; pending = null; typed = null;
      changing = false; videoSaid = "";
      recent.asking = ""; edited = flash; flash = ""; // 펼친 줄에서 고치고 돌아온 알림
      paint();
      photoList(c.id).then(function (found) {
        photoCount = {}; myPhotos = found;
        found.forEach(function (x) { if (x.season) photoCount[x.season] = 1; });
        paint();
      }, function () {});
    };
    // 심는 방법을 바꿔 다시 그린 뒤에도 [바꾸기]는 펼쳐 둔다
    box.changing = function () { return changing; };
    box.openChange = function () { changing = true; paint(); };
    box.refresh();
    return box;
  }

  // 첫 화면의 내 작물. 누르면 작물 화면으로 간다. 보여 준 작물 이름(id)을 돌려준다
  function myCrops(today, box) {
    var mine = crops.map(function (c) { return { c: c, season: currentSeason(loadSeasons(c)) }; })
      .filter(function (x) { return x.season; });
    box.appendChild(el("h2", "지금 키우는 작물"));
    if (!mine.length) box.appendChild(el("p", "아직 키우는 작물이 없습니다. 아래에서 작물을 눌러 지금 상황을 고르면 여기에 나타납니다."));
    mine.forEach(function (x) {
      var s = stageLine(x.c, x.season, today);
      var b = button(x.c.name + " · " + s.days, function () { location.hash = x.c.id; }, "wide mine");
      if (s.tip) b.appendChild(el("small", s.tip));
      box.appendChild(b);
    });
    return mine.map(function (x) { return x.c.id; });
  }

  // ── 내 기록: 글. 이 기기에만 저장하고, 저장한 원본 글은 고치지 않는다 ──
  var flash = "";

  function emptyNotes() { return { v: 1, seq: {}, list: [] }; }

  function addNote(store, cropName, date, data) {
    var now = Date.now();
    var note = {
      id: newId(store.seq, cropName, "기록", date),
      season: data.season || "", date: iso(date), made: now, updatedAt: now,
      step: data.step, care: data.care || [], text: data.text, differ: !!data.differ, plant: data.plant || null
    };
    if (data.answers && Object.keys(data.answers).length) note.answers = data.answers;
    if (data.tip) note.tip = data.tip;
    if (data.video) note.video = true;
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
    try { localStorage.setItem("ftt.notes." + id, JSON.stringify(s)); markFirst(); return true; } catch (e) { return false; }
  }

  function draft(id, value) {
    try {
      var k = "ftt.draft." + id;
      if (value === undefined) return JSON.parse(localStorage.getItem(k));
      if (value === null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(value));
    } catch (e) {}
    return null;
  }

  // 단계별 짧은 질문. [저장 이름, 묻는 말, 보기 글 또는 고를 것]. 모두 안 적어도 된다.
  var QUESTIONS = {
    "①": [["넓이", "넓이는 얼마쯤인가요?", "예: 3평"], ["햇빛", "햇빛은 얼마나 드나요?", ["하루 종일", "반나절", "조금"]], ["심는 까닭", "왜 심나요?", "예: 쌈을 좋아해서"]],
    "②": [["넣은 것", "무엇을 얼마나 넣었나요?", "예: 퇴비 한 포대"], ["두둑", "두둑(흙을 돋운 자리)은 얼마나 넓게 만들었나요?", "예: 한 걸음 너비"]],
    "③": [["고른 방법", "모종이나 씨는 어떻게 골랐나요?", "예: 잎이 싱싱한 것"], ["간격", "얼마나 띄어 심었나요?", "예: 한 뼘"]],
    "④": [["얼마나", "얼마나 했나요?", "예: 한 바가지"], ["한 까닭", "왜 했나요?", "예: 흙이 말라서"]],
    "⑤": [["거둔 양", "얼마나 땄나요?", "예: 한 바구니"], ["딴 방법", "어떻게 땄나요?", ["겉잎부터", "통째로"]], ["맛", "맛은 어땠나요?", "예: 연하고 달다"]],
    "⑥": [["모양", "어디가 어떤 모양인가요?", "예: 아랫잎에 구멍"], ["한 일", "어떻게 했나요?", "예: 그 잎을 땄다"], ["그 뒤", "그 뒤 어떻게 됐나요?", ["나아짐", "그대로", "더 심해짐"]]],
    "⑦": [["만든 것", "무엇을 만들었나요?", "예: 쌈, 무침"], ["맛", "맛은 어땠나요?", "예: 연하고 달다"], ["함께 먹은 사람", "누구와 먹었나요?", "예: 가족"]]
  };
  var TIP = "어땠나요?";

  // 단계별로 남기면 좋은 사진과 10초 영상
  var GUIDE = {
    "①": ["시작하기 전 자리", "자리를 천천히 둘러보기"],
    "②": ["넣기 전, 넣은 것, 일하는 손, 다 한 뒤", "흙 뒤집는 모습"],
    "③": ["모종 가까이, 심는 손, 다 심은 밭", "한 포기 심는 모습"],
    "④": ["지난번과 같은 자리, 작물 가까이", "물 주는 모습"],
    "⑤": ["따기 전, 따는 손, 담은 바구니", "잎 따는 손"],
    "⑥": ["손대기 전 가까이, 전체, 며칠 뒤", "잎 앞뒤 보여 주기"],
    "⑦": ["다 만든 요리, 차린 상", "만드는 모습"]
  };

  var pre = null; // "오늘 남길 것"에서 기록하러 갈 때 골라 둘 단계

  function hasWords(n) {
    return !!(n.text || n.tip || (n.care && n.care.length) || (n.answers && Object.keys(n.answers).length));
  }

  // 한 회차에 단계마다 글·사진·영상이 있는지
  function stepMarks(notes, photos, seasonId) {
    var out = {};
    function at(step) { return out[step] || (out[step] = { text: false, photo: false, video: false }); }
    (notes ? notes.list : []).forEach(function (n) {
      if (n.season !== seasonId) return;
      var m = at(n.step);
      if (hasWords(n)) m.text = true;
      if (n.video) m.video = true;
    });
    photos.forEach(function (x) { if (x.season === seasonId) at(x.step)[x.kind === "audio" ? "voice" : "photo"] = true; });
    return out;
  }

  // 오늘 남길 단계를 짐작한다
  function guessStep(c, season, list, today) {
    var mine = list.filter(function (x) { return x.season === season.id; });
    var late = mine.filter(function (x) { return x.date === iso(today) && "⑤⑥⑦".indexOf(x.step) >= 0; });
    if (late.length) return late[late.length - 1].step;
    if (season.harvesting) return "⑤";
    var p = season.plant && parseDay(season.plant.date) ? season.plant : null;
    if (!p) return season.prepping || mine.length ? "②" : "①";
    var past = Math.round((today - parseDay(p.date)) / DAY);
    if (past <= 1) return "③";
    var h = (c.harvestDays || {})[p.method];
    return h && past >= h.from ? "⑤" : "④";
  }

  function shortStep(c, step) { return stepTitle(c, step).replace(" (중부지방)", ""); }

  // 그 단계를 처음 남길 때, 지금 아니면 못 찍는 사진을 알려 준다
  function firstHint(c, note) {
    var step = "", photos = null;
    function show() {
      var season = currentSeason(loadSeasons(c)), m = null;
      if (season && photos) m = stepMarks(loadNotes(c.id), photos, season.id)[step];
      note.hidden = !(step && photos) || !!(m && (m.photo || m.text || m.voice));
      note.textContent = note.hidden ? "" : "지금이 지나면 못 찍어요: " + GUIDE[step][0];
    }
    note.hidden = true;
    photoList(c.id).then(function (found) { photos = found; show(); }, function () {});
    return function (next) { step = next; show(); };
  }

  function recordKind(n) {
    if (n.kind === "audio") return "음성" + (n.sec ? " " + clock(n.sec) : "");
    if (n.blob) return "사진";
    if (n.video && !n.text) return "영상 표시";
    return n.differ ? "다른 점" : "글";
  }
  // [지난 기록]의 한 줄 목록. 한 건이 한 줄이고 줄을 누르면 그 자리에서 열린다(▼▲).
  // 기록도 지난 재배도 한 번에 하나만 열린다. 다른 화면에 다녀와도 그대로 둔다
  var openRow = {};
  function rowState(c) { return openRow[c.id] || (openRow[c.id] = { record: "", season: "", asking: "", editing: "", saved: "" }); }
  var editNow = ""; // 목록의 [고치기]로 들어온 기록. 상세 화면이 바로 고치는 칸으로 열린다
  function shortDay(s, year) {
    var d = parseDay(s);
    if (!d) return s || "";
    var other = year || d.getFullYear() !== todayFromAddress().date.getFullYear();
    return (other ? String(d.getFullYear()).slice(2) + "." : "") + (d.getMonth() + 1) + "/" + d.getDate();
  }
  function seasonLine(season) {
    var from = startUnknown(season) ? season.startAbout : season.started, to = season.finished;
    var a = parseDay(from), b = parseDay(to);
    var across = !!(a && b && a.getFullYear() !== b.getFullYear());
    var span = a ? shortDay(from, across) + "~" + shortDay(to, across) : shortDay(to) + " 마무리";
    return "회차(" + span + ")";
  }
  function foldLine(key, text, open, flip) {
    var row = el("div", "", "row" + (open ? " open" : ""));
    var line = button("", function () {
      // 위에 열려 있던 줄이 접혀도 누른 줄은 제자리에 있게 한다
      var top = line.getBoundingClientRect().top;
      flip();
      var now = view.querySelector('[data-row="' + key + '"] > .line');
      if (now) window.scrollBy(0, now.getBoundingClientRect().top - top);
    }, "line");
    var mark = el("span", open ? "▲" : "▼", "mark");
    mark.setAttribute("aria-hidden", "true");
    line.appendChild(el("span", text, "what"));
    line.appendChild(mark);
    line.setAttribute("aria-expanded", String(open));
    row.setAttribute("data-row", key);
    row.appendChild(line);
    return row;
  }
  // 지난 회차 한 줄: 기간과 결과, 오른쪽에 [펼치기]·[접기]
  function seasonHead(key, season, open, flip) {
    var row = el("div", "", "row season" + (open ? " open" : ""));
    var line = el("div", "", "line"), what = el("span", "", "what");
    var text = seasonLine(season) + (season.result ? " · " + season.result : "");
    what.appendChild(el("span", seasonLine(season)));
    if (season.result) what.appendChild(el("small", season.result));
    var b = button(open ? "접기" : "펼치기", function () {
      var top = line.getBoundingClientRect().top;
      flip();
      var now = view.querySelector('[data-row="' + key + '"] > .line');
      if (now) window.scrollBy(0, now.getBoundingClientRect().top - top);
    }, "fold");
    b.setAttribute("aria-expanded", String(open));
    b.setAttribute("aria-label", text + (open ? " 접기" : " 펼치기"));
    line.appendChild(what);
    line.appendChild(b);
    row.setAttribute("data-row", key);
    row.appendChild(line);
    return row;
  }
  // act.redraw: 다시 그리기, act.remove(n): 그 기록 지우기
  function recordRow(c, n, act) {
    var state = act.state || rowState(c), open = state.record === n.id;
    var title = stepTitle(c, n.step).split(" (")[0];
    var kind = n.kind === "audio" ? "음성" : recordKind(n).replace("영상 표시", "영상");
    var row = foldLine("r-" + n.id, shortDay(n.date) + " " + (title ? title + " · " : "") + kind, open, function () {
      state.record = open ? "" : n.id; state.asking = ""; state.editing = ""; state.saved = "";
      if (state.season !== n.season) state.season = ""; // 다른 덩어리에 열어 둔 지난 회차는 접는다
      act.redraw();
    });
    if (!open) return row;
    var body = el("div", "", "rowbody");
    recordBody(body, n, stepTitle(c, n.step));
    // 단추는 하나. 누르면 고치는 화면으로 가고, 지우기는 그 안에 있다
    body.appendChild(button("고치기", function () { editNow = n.id; go("#" + c.id + "/note/" + encodeURIComponent(n.id)); }, "sub"));
    row.appendChild(body);
    return row;
  }
  // 지난 회차 고치기: 결과·다음에는·거둔 양. 시작한 날을 모르는 회차는 어림 날짜도 넣는다
  function seasonForm(body, c, season, done) {
    var read = outcomeForm(body, season), input = null;
    var warn = el("p", "", "notice"); warn.hidden = true; warn.setAttribute("role", "alert");
    if (startUnknown(season)) {
      var lab = el("label", "재배시작일 (어림이어도 됩니다)", "field");
      input = el("input");
      input.type = "date"; input.max = season.finished; input.value = season.startAbout || "";
      lab.appendChild(input); body.appendChild(lab);
    }
    body.appendChild(warn);
    var two = el("div", "", "grid");
    two.appendChild(button("저장", function () {
      var date = input ? input.value : "";
      if (date && (!parseDay(date) || date > season.finished)) { warn.textContent = "마무리한 날이나 그 전 날짜를 골라 주세요"; warn.hidden = false; return; }
      var o = read(), store = loadSeasons(c);
      var target = store && store.list.filter(function (x) { return x.id === season.id; })[0];
      if (target) {
        setOutcome(target, o);
        if (date) target.startAbout = date;
      }
      if (!target || !saveSeasons(c.id, store)) { warn.textContent = "저장하지 못했습니다. 브라우저의 저장 공간 설정을 확인해 주세요."; warn.hidden = false; return; }
      done(true);
    }));
    two.appendChild(button("그만두기", function () { done(false); }));
    body.appendChild(two);
  }
  // 기록 하나의 내용: 목록에서 펼친 칸과 상세 화면이 같이 쓴다. edit 이면 고칠 수 있는 글은 빼고 보여 준다
  function recordBody(card, n, title, edit) {
    if (n.blob && n.kind === "audio") {
      var sound = URL.createObjectURL(n.blob);
      urls.push(sound);
      card.appendChild(player(sound));
    } else if (n.blob) {
      var url = URL.createObjectURL(n.blob);
      urls.push(url);
      var f = el("figure"), img = el("img");
      img.src = url; img.alt = n.text || title + " 사진";
      f.appendChild(img); card.appendChild(f);
    }
    if (n.care && n.care.length) card.appendChild(el("p", (n.blob && n.kind !== "audio" ? "사진: " : "한 일: ") + n.care.join(", ")));
    if (n.pest) card.appendChild(el("p", "병해충: " + n.pest));
    if (edit) return;
    Object.keys(n.answers || {}).forEach(function (k) { card.appendChild(el("p", k + ": " + n.answers[k])); });
    if (n.text) card.appendChild(el("p", n.text, "raw"));
    if (n.tip) card.appendChild(el("p", "해 보니: " + n.tip));
    if (n.video) card.appendChild(el("p", "🎬 10초 영상을 찍었습니다. 영상은 폰 앨범에 있습니다."));
  }
  function newestFirst(a, b) {
    return a.date !== b.date ? (a.date < b.date ? 1 : -1) : (b.made || 0) - (a.made || 0);
  }

  function stepTitle(c, step) {
    var s = c.sections.filter(function (x) { return x.title.charAt(0) === step; })[0];
    return s ? s.title.split(":")[0] : "";
  }

  // 7단계 중 하나를 고르고 글을 쓴다. [✏ 다른 점 적기]로 들어오면 그 단계가 골라져 있다.
  // 글·사진 화면의 돌아가기 단추 이름: 들어온 곳에 맞춘다
  function backLabel() {
    var h = history.state || {};
    return h.from === "notes" ? "← 내 기록으로" : h.from === "info" ? "← 재배 정보로" : h.home ? "← 처음으로" : "← 작물로";
  }

  // 단계 고르는 단추의 짧은 이름 (두 줄로 넘어가지 않게)
  function pickName(c, step) {
    return step === "①" ? "① 시기" : stepTitle(c, step).replace(/\s*\(.*\)/, "");
  }

  // 이미 골라진 채 들어오면 "② 밭 준비 [바꾸기]" 한 줄만 보인다. row 를 화면에 붙인 뒤에 부른다.
  function foldPicker(row, name, later) {
    // later: 아직 안 골랐어도 나중에 고르면 접는다
    if (!later && !name()) return function () {};
    var line = el("div", "", "foldhead picked"), text = el("strong");
    line.appendChild(text);
    line.appendChild(button("바꾸기", function () { line.hidden = true; row.hidden = false; }, "small"));
    row.parentNode.insertBefore(line, row);
    function close() {
      var now = name();
      text.textContent = now ? "✓ " + now : "";
      line.hidden = !now; row.hidden = !!now;
    }
    close();
    return close;
  }

  function writeScreen(c, from) {
    var fromNotes = history.state && history.state.from === "notes";
    var differ = !!stepTitle(c, from);
    var key = differ ? c.id + ".differ." + from : c.id;
    var title = el("h1", "", "rec-title");
    title.appendChild(el("span", c.name, "crop-box"));
    title.appendChild(document.createTextNode(" "));
    title.appendChild(el("span", differ ? "다른 점 적기" : "글 쓰기", "rec-word"));
    view.appendChild(title);
    var differBox = el("div"), shownFor = "";
    if (differ) view.appendChild(differBox);
    var saved = draft(key) || {};
    var step = stepTitle(c, saved.step) ? saved.step : (differ ? from : pre && pre.crop === c.id ? pre.step : "");
    var ans = saved.ans || {}, tip = saved.tip || "";
    view.appendChild(el("h2", "현재 경작 단계"));
    var row = el("div", "", "grid");
    var marks = [];
    var care = Array.isArray(saved.care) ? saved.care : [];
    var openKey = "";   // 문답에서 펼친 줄. 한 번에 한 줄만 연다
    function keep() {
      var some = area.value || care.length || tip || Object.keys(ans).some(function (k) { return Object.keys(ans[k]).length; });
      draft(key, some ? { step: step, care: care, text: area.value, ans: ans, tip: tip } : null);
    }
    c.sections.forEach(function (sec) {
      var no = sec.title.charAt(0), name = pickName(c, no);
      var b = button("", function () { step = no; openKey = ""; markAll(); keep(); warn.hidden = true; refold(); });
      marks.push(function () {
        var on = step === no;
        b.textContent = (on ? "✓ " : "") + name;
        b.className = on ? "on" : "";
        b.setAttribute("aria-pressed", String(on));
      });
      row.appendChild(b);
    });
    function markAll() { marks.forEach(function (m) { m(); }); ask(); about(); gate(); }
    // [✏ 다른 점 적기]로 들어왔을 때: 지금 고른 단계의 이름을 넣고, 그 단계의 안내를 여기서 다시 볼 수 있게 한다
    function about() {
      if (!differ || shownFor === step) return;
      shownFor = step;
      var sec = c.sections.filter(function (x) { return x.title.charAt(0) === step; })[0];
      var name = stepTitle(c, step).replace(" (중부지방)", "");
      differBox.textContent = "";
      differBox.appendChild(el("p", "안내와 내 밭이 어떻게 달랐는지 적어 주세요.", "notice"));
      differBox.appendChild(el("p", "이 글은 이 폰에만 저장됩니다.", "note"));
      differBox.appendChild(fold(name + " 안내 보기", function (body) {
        var method = savedMethod(c);
        sec.blocks.forEach(function (x) { block(body, c, x, method); });
      }));
    }
    var ask = function () {}, gate = function () {};
    markAll();
    view.appendChild(row);
    var refold = foldPicker(row, function () { return step ? pickName(c, step) : ""; }, true);
    // 단계를 고르기 전에는 문답과 [저장]을 두지 않는다
    var need = el("p", "단계를 고르면 적는 칸이 나옵니다.", "note");
    view.appendChild(need);
    var qa = el("div", "", "qa");
    qa.appendChild(el("h2", "영농 상태 문답"));
    var list = el("div", "", "items");
    qa.appendChild(list);
    view.appendChild(qa);
    var area = el("textarea");
    area.rows = 4; area.value = saved.text || "";
    area.setAttribute("aria-label", "더 적고 싶은 말");
    area.placeholder = "예: 잎이 손바닥만 해졌다";
    area.oninput = function () { keep(); warn.hidden = true; };
    // 질문 한 줄: 이름과 적은 값, 오른쪽에 [적기]. 적은 것이 있으면 [고치기]
    function item(key, name, value, body) {
      var row = el("div", "", "item");
      var head = el("div", "", "itemhead"), words = el("div", "", "itemtext"), val = el("span", "", "ival");
      var open = openKey === key;
      words.appendChild(el("span", name, "iname")); words.appendChild(val);
      var b = button("", function () { openKey = open ? "" : key; ask(); }, "sub item-edit");
      b.setAttribute("aria-expanded", String(open)); b.setAttribute("data-item", key);
      function show() {
        var v = value();
        val.textContent = v || "안 적음";
        b.textContent = (v ? "고치기 " : "적기 ") + (open ? "▲" : "▼");
      }
      show();
      head.appendChild(words); head.appendChild(b); row.appendChild(head);
      if (open) body(row, show);
      list.appendChild(row);
    }
    ask = function () {
      list.textContent = "";
      if (!step) return;
      var mine = ans[step] || (ans[step] = {});
      // ④ 돌보기를 고르면 한 일을 먼저 고른다. 여러 개 고를 수 있다
      if (step === "④") item("care", "무엇을 했나요?", function () {
        return (c.careItems || []).filter(function (x) { return care.indexOf(x) >= 0; }).join(", ");
      }, function (row, show) {
        var pick = chips(c.careItems || [], care, false, function () { show(); keep(); warn.hidden = true; });
        row.appendChild(pick);
      });
      QUESTIONS[step].concat([["", TIP, "예: 아침에 주니 좋았다"]]).forEach(function (q) {
        var isTip = !q[0];
        var get = function () { return isTip ? tip : mine[q[0]] || ""; };
        var put = function (v) { if (isTip) tip = v; else if (v) mine[q[0]] = v; else delete mine[q[0]]; };
        item(isTip ? "tip" : q[0], q[1], get, function (row, show) {
          if (Array.isArray(q[2])) {
            var picked = get() ? [get()] : [];
            var choices = chips(q[2], picked, true, function () { put(picked[0] || ""); show(); keep(); warn.hidden = true; });
            choices.className = q[2].length === 3 ? "grid three" : "grid";
            row.appendChild(choices);
          } else {
            var wrap = el("div", "", "field"), input = el("input");
            input.type = "text"; input.maxLength = 100; input.value = get(); input.placeholder = q[2] || "";
            input.setAttribute("aria-label", q[1]);
            input.oninput = function () { put(input.value); show(); keep(); warn.hidden = true; };
            wrap.appendChild(input); row.appendChild(wrap);
          }
        });
      });
      // 더 적고 싶은 말은 처음부터 열어 둔다
      var free = el("div", "", "item"), box = el("div", "", "field");
      free.appendChild(el("span", "더 적고 싶은 말", "iname"));
      box.appendChild(area); free.appendChild(box); list.appendChild(free);
    };
    ask();
    var warn = el("p", "", "notice");
    warn.hidden = true; warn.setAttribute("role", "alert");
    function tell(t) { warn.textContent = t; warn.hidden = false; }
    var save = button("저장", function () {
      var text = area.value.trim();
      if (!step) { tell("어느 단계인지 먼저 골라 주세요."); return; }
      var picked = step === "④" ? (c.careItems || []).filter(function (x) { return care.indexOf(x) >= 0; }) : [];
      if (step === "④" && !picked.length) { openKey = "care"; ask(); tell("무엇을 했는지 하나 이상 골라 주세요."); return; }
      var answers = {};
      QUESTIONS[step].forEach(function (q) {
        var v = ((ans[step] || {})[q[0]] || "").trim();
        if (v) answers[q[0]] = v;
      });
      var said = tip.trim();
      if (step !== "④" && !text && !said && !Object.keys(answers).length) { tell("글을 적거나 질문 하나에 답해 주세요."); return; }
      var s = loadNotes(c.id);
      var date = todayFromAddress().date, season = s && ensureSeason(c, date);
      if (season) addNote(s, c.name, date, { season: season.id, step: step, care: picked, text: text, differ: differ, plant: season.plant, answers: answers, tip: said });
      if (!season || !saveNotes(c.id, s)) { tell("저장하지 못했습니다. 쓴 글을 다른 곳에 옮겨 두세요."); return; }
      draft(key, null);
      flash = "저장했습니다";
      if (fromNotes) history.back();
      else { history.replaceState(history.state, "", "#" + c.id + "/notes"); render(); }
    }, "wide gap");
    view.appendChild(save);
    view.appendChild(warn);
    bottomBar(view, function () { close(c.id); });
    gate = function () { need.hidden = !!step; qa.hidden = save.hidden = !step; };
    gate();
  }

  var urls = []; // 목록에 띄운 사진 주소. 화면을 바꿀 때 돌려준다

  function dropUrls() { urls.forEach(function (u) { URL.revokeObjectURL(u); }); urls = []; }

  function dayName(n) {
    var d = parseDay(n.date);
    return d ? d.getFullYear() + "년 " + label(d) + "(" + "일월화수목금토".charAt(d.getDay()) + ")" : n.date;
  }

  // 받침이 있으면 "을", 없으면 "를"
  function objectMark(word) {
    var k = word.charCodeAt(word.length - 1) - 0xAC00;
    return k >= 0 && k % 28 ? "을" : "를";
  }

  // 목록: 날짜 단추만 보여 주고, 누르면 상세로 간다
  function notesScreen(c) {
    var title = el("h1", "", "rec-title");
    title.appendChild(el("span", c.name, "crop-box"));
    title.appendChild(document.createTextNode(" "));
    title.appendChild(el("span", "영농기록", "rec-word"));
    view.appendChild(title);
    if (flash) {
      var good = el("p", "✓ " + flash, "notice ok"); good.setAttribute("role", "status");
      view.appendChild(good); flash = "";
    }
    var season = currentSeason(loadSeasons(c));
    var list = el("div");
    view.appendChild(list);
    var photos = [], photoError = false, loaded = false;

    function paint() {
      list.textContent = "";
      var s = loadNotes(c.id);
      if (!s) list.appendChild(el("p", "지난 글을 읽지 못했습니다.", "notice"));
      if (photoError) list.appendChild(el("p", "지난 사진을 읽지 못했습니다.", "notice"));
      var all = (s ? s.list : []).concat(photos).sort(newestFirst);
      // 이번 회차 기록만 위에 둔다. 지난 회차 것은 그 회차 줄을 열면 나온다
      var past = pastSeasons(loadSeasons(c)), state = rowState(c);
      var mine = season ? all.filter(function (x) { return x.season === season.id; }) : [];
      // 어느 회차에도 속하지 않는 기록만 따로 모은다
      var known = (season ? [season.id] : []).concat(past.map(function (x) { return x.id; }));
      var others = all.filter(function (x) { return known.indexOf(x.season) < 0; });
      function box(name) {
        var card = el("div", "", "card rows");
        card.appendChild(el("h2", name));
        list.appendChild(card);
        return card;
      }
      function rows(card, items) { items.forEach(function (n) { card.appendChild(recordRow(c, n, act)); }); }
      var none = s && loaded && !photoError;
      if (season) {
        // 지금 상태는 이번 회차의 것이므로 이 덩어리 맨 위에 둔다
        var now = box("이번 회차 재배 기록");
        now.appendChild(el("p", "지금: " + stageLine(c, season, todayFromAddress().date).days, "now"));
        rows(now, mine);
        if (!mine.length && none) now.appendChild(el("p", "남긴 글·사진·음성이 없습니다."));
      } else if (none && !all.length && !past.length) {
        list.appendChild(el("p", "남긴 글·사진·음성이 없습니다."));
      }
      if (past.length) {
        var group = box("지난 회차 재배 기록");
        past.forEach(function (x) {
          var open = state.season === x.id;
          var row = seasonHead("s-" + x.id, x, open, function () {
            state.season = open ? "" : x.id; state.record = ""; state.asking = ""; state.editing = ""; state.saved = ""; paint();
          });
          if (open) {
            // 안쪽은 이번 회차와 같은 한 줄 목록. 첫 줄이 마무리 정리, 그 아래가 날짜별 기록
            var body = el("div", "", "inner"), sumKey = "sum-" + x.id, on = state.record === sumKey;
            var sumRow = foldLine(sumKey, "마무리 정리", on, function () {
              state.record = on ? "" : sumKey; state.asking = ""; state.editing = ""; state.saved = ""; paint();
            });
            if (on) {
              var more = el("div", "", "rowbody");
              if (state.editing === x.id) {
                seasonForm(more, c, x, function (ok) { state.editing = ""; state.saved = ok ? x.id : ""; paint(); });
              } else {
                var way = x.plant ? (x.plant.method === "씨" ? "씨앗" : x.plant.method) : "";
                if (state.saved === x.id) more.appendChild(el("p", "고쳤습니다", "notice ok"));
                [[x.variety, x.count, way].filter(Boolean).join(" · "),
                  x.harvest ? "거둔 양: " + x.harvest : "", x.next ? "다음에는: " + x.next : ""]
                  .forEach(function (t) { if (t) more.appendChild(el("p", t, "sum")); });
                more.appendChild(button("정리 고치기", function () { state.editing = x.id; state.saved = ""; paint(); }, "sub"));
              }
              sumRow.appendChild(more);
            }
            body.appendChild(sumRow);
            rows(body, all.filter(function (n) { return n.season === x.id; }));
            row.appendChild(body);
          }
          group.appendChild(row);
        });
      }
      if (others.length) rows(box(known.length ? "그 밖의 기록" : "남긴 기록"), others);
      if (s) {
        list.appendChild(el("h2", c.name + " 기록 추가하기"));
        // 남기는 방법 세 단추는 한 줄에, 방법마다 다른 색 (작물 화면의 같은 단추와 같은 색)
        var two = el("div", "", "grid three gap");
        two.appendChild(button("글 쓰기", function () { go("#" + c.id + "/write"); }, "rec-text"));
        two.appendChild(button("사진 넣기", function () { go("#" + c.id + "/photoadd"); }, "rec-photo"));
        two.appendChild(button("음성 녹음", function () { go("#" + c.id + "/voiceadd"); }, "rec-voice"));
        list.appendChild(two);
        list.appendChild(el("p", "기록은 이 기기의 이 브라우저에만 저장됩니다.", "note"));
      }
      list.appendChild(el("hr", "", "divide")); // 다른 화면으로 가는 단추는 기록 추가와 떼어 놓는다
      list.appendChild(button(c.name + " 재배 정보 참고하기", function () { go("#" + c.id + "/info"); }, "wide gap"));
    }

    var act = {
      redraw: paint,
      remove: function (n) {
        var store = loadNotes(c.id);
        var failed = function () { list.insertBefore(el("p", "지우지 못했습니다.", "notice"), list.firstChild); };
        if (store && store.list.some(function (x) { return x.id === n.id; })) {
          store.list = store.list.filter(function (x) { return x.id !== n.id; });
          if (saveNotes(c.id, store)) paint(); else failed();
          return;
        }
        photoDb("readwrite", function (st) { return st.delete(n.id); }).then(function () {
          photos = photos.filter(function (x) { return x.id !== n.id; }); paint();
        }, failed);
      }
    };
    paint();
    photoList(c.id).then(function (found) { photos = found; }, function () { photoError = true; })
      .then(function () { loaded = true; if (list.parentNode === view) paint(); });
    bottomBar(view, function () { close(c.id); });
  }

  // 상세: 기록 하나. 지우면 목록으로 돌아간다
  function noteScreen(c, id) {
    var back = function () { close(c.id + "/notes"); };
    var h1 = el("h1", "", "rec-title"), word = el("span", "기록", "rec-word");
    h1.appendChild(el("span", c.name, "crop-box"));
    h1.appendChild(document.createTextNode(" "));
    h1.appendChild(word);
    view.appendChild(h1);
    var box = el("div");
    view.appendChild(box);
    var warn = el("p", "", "notice");
    warn.hidden = true; warn.setAttribute("role", "alert");
    function tell(t) { warn.textContent = t; warn.hidden = !t; }
    var asking = false, editing = null, said = "", now = null, keepIt = null, removeIt = null;
    var fromList = editNow === id;
    editNow = "";
    if (fromList) editing = true;
    var saveButton = button("저장", function () {
      var v = editing.read(), only = dateOnly(now);
      if (!v.date || v.date > iso(todayFromAddress().date)) { tell("날짜를 오늘까지로 골라 주세요."); return; }
      var isText = !now.blob && !only;
      if (isText && !v.text && !v.tip && !Object.keys(v.answers).length && !(now.care || []).length) { tell("글을 적거나 질문 하나에 답해 주세요."); return; }
      var next = {};
      Object.keys(now).forEach(function (k) { next[k] = now[k]; });
      next.date = v.date; next.updatedAt = Date.now();
      if (!only) {
        next.text = v.text;
        if (Object.keys(v.answers).length) next.answers = v.answers; else delete next.answers;
        if (v.tip) next.tip = v.tip; else delete next.tip;
      }
      saveButton.disabled = true;
      keepIt(next).then(function () {
        now = next; editing = null; said = "고쳤습니다"; saveButton.disabled = false; tell("");
        if (fromList) { flash = "고쳤습니다"; back(); } else show();
      }, function () { saveButton.disabled = false; tell("저장하지 못했습니다. 쓴 글을 다른 곳에 옮겨 두세요."); });
    }, "wide gap");

    function kindWord(n) { return n.kind === "audio" ? "음성 기록" : n.blob ? "사진 기록" : n.video && !n.text ? "영상 기록" : "글 기록"; }

    // 음성과 영상 표시는 고칠 글이 없어 날짜만 고친다
    function dateOnly(n) { return n.kind === "audio" || !!(!n.blob && n.video && !n.text); }

    // 고치는 칸: 날짜, 그리고 사진은 한 줄 설명, 글 기록은 적어 둔 답과 글
    function editPart(card, n) {
      var wrap = el("div", "", "qa edit"), inputs = [], photo = !!n.blob;
      function field(label, value, tag, options) {
        var f = el("div", "", "field");
        f.appendChild(el("span", label, "iname"));
        var get;
        if (options) {
          var picked = value ? [value] : [];
          f.appendChild(chips(options, picked, true, function () { tell(""); }));
          get = function () { return picked[0] || ""; };
        } else {
          var i = el(tag);
          if (tag === "input") { i.type = "text"; i.maxLength = 100; } else i.rows = 4;
          i.value = value; i.setAttribute("aria-label", label);
          i.oninput = function () { tell(""); };
          f.appendChild(i);
          get = function () { return i.value.trim(); };
        }
        wrap.appendChild(f);
        return get;
      }
      var day = el("div", "", "field"), dayBox = el("input"), only = dateOnly(n);
      day.appendChild(el("span", "날짜", "iname"));
      dayBox.type = "date"; dayBox.max = iso(todayFromAddress().date); dayBox.value = n.date;
      dayBox.setAttribute("aria-label", "날짜");
      dayBox.oninput = dayBox.onchange = function () { tell(""); };
      day.appendChild(dayBox); wrap.appendChild(day);
      var answers = only ? {} : n.answers || {}, known = QUESTIONS[n.step] || [];
      Object.keys(answers).forEach(function (k) {
        var q = known.filter(function (x) { return x[0] === k; })[0];
        inputs.push([k, field(q ? q[1] : k, answers[k], "input", q && Array.isArray(q[2]) ? q[2] : null)]);
      });
      var tip = !only && n.tip ? field(TIP, n.tip, "input") : null;
      var text = only ? null : field(photo ? "한 줄 설명" : "적은 글", n.text || "", photo ? "input" : "textarea");
      card.appendChild(wrap);
      editing = {
        read: function () {
          var a = {};
          inputs.forEach(function (x) { var v = x[1](); if (v) a[x[0]] = v; });
          return { date: dayBox.value, answers: a, tip: tip ? tip() : "", text: text ? text() : "" };
        }
      };
      editing.first = JSON.stringify(editing.read());
      card.appendChild(warn);
      card.appendChild(saveButton);
      card.appendChild(button("그만두기", function () { editing = null; tell(""); if (fromList) back(); else show(); }, "sub gap"));
      if (!fromList) return;
      if (!asking) {
        card.appendChild(button("지우기", function () { asking = true; show(); }, "sub gap"));
        return;
      }
      card.appendChild(el("p", "이 기록을 지울까요? 되돌릴 수 없습니다.", "notice"));
      var row = el("div", "", "grid");
      row.appendChild(button("지웁니다", function () { editing = null; removeIt(); }));
      row.appendChild(button("그만두기", function () { asking = false; show(); }));
      card.appendChild(row);
    }

    function show() {
      var n = now;
      box.textContent = "";
      word.textContent = kindWord(n);
      if (said) { var ok = el("p", said, "notice"); ok.setAttribute("role", "status"); box.appendChild(ok); }
      var card = el("div", "", "card");
      var title = stepTitle(c, n.step);
      if (title) card.appendChild(el("h3", title));
      card.appendChild(el("p", dayName(n) + (n.differ ? " · 다른 점" : "")));
      recordBody(card, n, title, !!editing && !dateOnly(n));
      if (editing) { box.appendChild(card); editPart(card, n); return; }
      if (!asking) {
        var acts = el("div", "", "grid acts");
        acts.appendChild(button(dateOnly(n) ? "날짜 고치기" : n.blob ? "설명 고치기" : "고치기", function () { editing = true; said = ""; show(); }, "sub"));
        acts.appendChild(button("지우기", function () { asking = true; said = ""; show(); }, "sub"));
        card.appendChild(acts);
      } else {
        card.appendChild(el("p", "이 기록을 지울까요? 되돌릴 수 없습니다.", "notice"));
        var row = el("div", "", "grid");
        row.appendChild(button("지웁니다", removeIt));
        row.appendChild(button("그만두기", function () { asking = false; show(); }));
        card.appendChild(row);
      }
      box.appendChild(card);
    }

    guardedBar(c, "고친 내용을 저장하지 않았습니다.", function () {
      return !!editing && !!editing.read && JSON.stringify(editing.read()) !== editing.first;
    }, saveButton, warn, c.id + "/notes");
    var failed = function (text) { box.appendChild(el("p", text, "notice")); };

    var s = loadNotes(c.id);
    var n = s && s.list.filter(function (x) { return x.id === id; })[0];
    if (n) {
      now = n;
      keepIt = function (next) {
        var store = loadNotes(c.id);
        if (!store) return Promise.reject();
        store.list = store.list.map(function (x) { return x.id === id ? next : x; });
        return saveNotes(c.id, store) ? Promise.resolve() : Promise.reject();
      };
      removeIt = function () {
        var store = loadNotes(c.id);
        if (store) store.list = store.list.filter(function (x) { return x.id !== id; });
        if (store && saveNotes(c.id, store)) back();
        else failed("지우지 못했습니다.");
      };
      show();
      return;
    }
    var gone = function () {
      if (box.parentNode === view) failed("이 기록을 찾지 못했습니다.");
    };
    photoList(c.id).then(function (found) {
      var p = found.filter(function (x) { return x.id === id; })[0];
      if (!p || box.parentNode !== view) return gone();
      now = p;
      keepIt = function (next) { return photoDb("readwrite", function (st) { return st.put(next); }); };
      removeIt = function () {
        photoDb("readwrite", function (st) { return st.delete(p.id); }).then(back, function () { failed("지우지 못했습니다."); });
      };
      show();
    }, gone);
  }

  // ── 내 기록: 음성. 사진과 같은 저장소에 kind: "audio" 로 담는다 ──
  var VOICE_MAX = 60; // 초
  var stopVoice = null; // 녹음 중에 화면을 벗어나면 마이크를 끈다

  function clock(sec) { return Math.floor(sec / 60) + ":" + (sec % 60 < 10 ? "0" : "") + (sec % 60); }

  function player(src) {
    var a = el("audio", "", "voice");
    a.controls = true; a.src = src;
    return a;
  }

  function voiceAddScreen(c) {
    var fromNotes = history.state && history.state.from === "notes";
    var title = el("h1", "", "rec-title");
    title.appendChild(el("span", c.name, "crop-box"));
    title.appendChild(document.createTextNode(" "));
    title.appendChild(el("span", "음성 녹음", "rec-word"));
    view.appendChild(title);
    var names = c.sections.map(function (x) { return pickName(c, x.title.charAt(0)); });
    var chosen = pre && pre.crop === c.id ? [pickName(c, pre.step)] : [];
    var warn = el("p", "", "notice");
    warn.hidden = true; warn.setAttribute("role", "alert");
    function tell(t) { warn.textContent = t; warn.hidden = !t; }
    view.appendChild(el("h2", "현재 경작 단계"));
    var steps = chips(names, chosen, true, function () { tell(""); refold(); });
    view.appendChild(steps);
    var refold = foldPicker(steps, function () { return chosen[0] || ""; });

    var say = el("p", "[녹음하기]를 누르고 말씀하세요. 1분까지 담깁니다.", "saywide");
    say.setAttribute("role", "status");
    var voice = null, sec = 0, rec = null, stream = null, timer = 0, asking = false, preview = "", shown = el("div");
    // 녹음해 둔 것이 있으면 버리기 전에 한 번 묻는다
    var start = button("● 녹음하기", function () {
      if (!voice) { begin(); return; }
      start.hidden = true; again.hidden = false; save.hidden = say.hidden = true;
    }, "wide gap record-start");
    var again = el("div", "", "card ask");
    again.hidden = true;
    again.appendChild(el("p", "지금 녹음을 어떻게 할까요?"));
    var two = el("div", "", "grid");
    two.appendChild(button("다시 녹음", function () { again.hidden = true; start.hidden = false; save.hidden = say.hidden = false; begin(); }));
    two.appendChild(button("저장하기", function () { save.click(); }));
    again.appendChild(two);
    var stop = button("■ 녹음 마치기", function () { finish(); }, "wide gap on");
    stop.hidden = true;
    // 마이크가 막혔을 때만 보이는 켜는 방법
    var help = el("div"), how = el("div", "", "card");
    var howButton = button("마이크 켜는 방법 보기", function () { showHow(how.hidden); }, "wide");
    function showHow(open) { how.hidden = !open; howButton.textContent = open ? "방법 닫기" : "마이크 켜는 방법 보기"; }
    [["h3", "휴대폰 (크롬 기준)"],
     ["p", "① 폰 설정 → 애플리케이션 → Chrome → 권한 → 마이크 → [앱 사용 중에만 허용]"],
     ["p", "② 크롬 앱 → 오른쪽 위 ⋮ → 설정 → 사이트 설정 → 마이크 → 차단됨에 이 앱 주소가 있으면 [허용]"],
     ["p", "③ 이 앱을 완전히 닫고 다시 열어 [녹음하기]를 누릅니다."],
     ["h3", "컴퓨터 (크롬)"],
     ["p", "주소창 왼쪽 표시 → 마이크 [허용] → 새로 고침"]].forEach(function (x) { how.appendChild(el(x[0], x[1])); });
    how.hidden = true; help.hidden = true;
    help.appendChild(howButton); help.appendChild(how);
    view.appendChild(say); view.appendChild(help); view.appendChild(shown); view.appendChild(start); view.appendChild(again); view.appendChild(stop);

    function off() {
      clearInterval(timer);
      if (stream) stream.getTracks().forEach(function (t) { t.stop(); });
      stream = null;
    }
    function finish() {
      clearInterval(timer);
      if (rec && rec.state !== "inactive") rec.stop();
    }
    function begin() {
      if (asking) return;
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || !window.MediaRecorder) {
        say.textContent = "이 브라우저에서는 녹음할 수 없습니다. [글 쓰기]로 남겨 주세요."; return;
      }
      tell(""); asking = true;
      // 안내는 누른 단추 바로 위에 낸다. 화면 맨 아래에 내면 보이지 않는다
      help.hidden = true; showHow(false);
      say.textContent = "마이크를 켜는 중입니다. 허락을 묻는 창이 뜨면 [허용]을 누르세요.";
      navigator.mediaDevices.getUserMedia({ audio: true }).then(function (got) {
        asking = false;
        // 허락을 묻는 사이에 화면을 벗어났으면 바로 끈다
        if (say.parentNode !== view) { got.getTracks().forEach(function (t) { t.stop(); }); return; }
        stream = got;
        var parts = [], began = Date.now();
        rec = new MediaRecorder(stream);
        rec.ondataavailable = function (e) { if (e.data && e.data.size) parts.push(e.data); };
        rec.onstop = function () {
          off();
          sec = Math.min(VOICE_MAX, Math.max(1, Math.round((Date.now() - began) / 1000)));
          voice = new Blob(parts, { type: (rec.mimeType || "audio/webm").split(";")[0] });
          stop.hidden = true; start.hidden = false; start.textContent = "● 다시 녹음";
          save.hidden = false;
          say.textContent = "녹음했습니다 (" + clock(sec) + "). 들어 보고 [저장]을 누르세요.";
          if (preview) URL.revokeObjectURL(preview);
          preview = URL.createObjectURL(voice); urls.push(preview);
          shown.textContent = ""; shown.appendChild(player(preview));
        };
        rec.start();
        voice = null; shown.textContent = "";
        start.hidden = true; stop.hidden = false;
        save.hidden = true; // 녹음 중에는 마치기 단추만 남긴다
        say.textContent = "녹음하고 있습니다 · 0:00 / 1:00";
        timer = setInterval(function () {
          var t = Math.floor((Date.now() - began) / 1000);
          say.textContent = "녹음하고 있습니다 · " + clock(Math.min(t, VOICE_MAX)) + " / 1:00";
          if (t >= VOICE_MAX) finish();
        }, 250);
        stopVoice = function () { if (rec) rec.onstop = null; finish(); off(); };
      }, function (e) {
        asking = false;
        say.textContent = e && e.name === "NotFoundError"
          ? "마이크를 찾지 못했습니다. 마이크가 연결되어 있는지 확인해 주세요."
          : "마이크를 쓸 수 없습니다. 마이크 사용을 [허용]한 뒤 다시 눌러 주세요.";
        help.hidden = !!(e && e.name === "NotFoundError");
      });
    }

    var save = button("저장", function () {
      var step = chosen.length ? chosen[0].charAt(0) : "";
      if (!step) { tell("어느 단계인지 먼저 골라 주세요."); return; }
      if (rec && rec.state === "recording") { tell("[녹음 마치기]를 누른 뒤 저장해 주세요."); return; }
      if (!voice) { tell("먼저 녹음해 주세요."); return; }
      var store = loadNotes(c.id);
      if (!store) { tell("저장하지 못했습니다. 지난 기록을 읽지 못했습니다."); return; }
      var date = todayFromAddress().date, season = ensureSeason(c, date);
      if (!season) { tell("저장하지 못했습니다. 저장 공간을 확인해 주세요."); return; }
      if (!store.pseq) store.pseq = {};
      var item = {
        id: newId(store.pseq, c.name, "음성", date) + (/mp4/.test(voice.type) ? ".m4a" : ".webm"),
        v: 1, kind: "audio", crop: c.id, date: iso(date), made: Date.now(), updatedAt: Date.now(),
        step: step, care: [], pest: "", text: "", season: season.id, plant: season.plant, blob: voice, sec: sec
      };
      save.disabled = true;
      if (!saveNotes(c.id, store)) { save.disabled = false; tell("저장하지 못했습니다. 저장 공간을 확인해 주세요."); return; }
      photoDb("readwrite", function (st) { return st.add(item); }).then(function () {
        if (navigator.storage && navigator.storage.persist) navigator.storage.persist();
        flash = "저장했습니다";
        if (location.hash !== "#" + c.id + "/voiceadd") return;
        if (fromNotes) history.back();
        else { history.replaceState(history.state, "", "#" + c.id + "/notes"); render(); }
      }, function () {
        save.disabled = false;
        tell("저장하지 못했습니다. 저장 공간을 확인해 주세요.");
      });
    }, "wide gap");
    save.hidden = true; // 녹음을 마친 뒤에만 보인다
    view.appendChild(save);
    view.appendChild(warn);

    guardedBar(c, "저장하지 않은 녹음이 있습니다.", function () {
      if (!stop.hidden) { finish(); return true; } // 녹음 중
      return !!voice;
    }, save, warn);
  }

  // 아래 [이전으로][처음으로]. 저장하지 않은 것이 있으면 나가기 전에 묻는다
  function guardedBar(c, question, unsaved, save, warn, to) {
    function leave(go) {
      var bar = view.querySelector(".bottombar");
      if (bar.querySelector(".leaveask")) return;
      if (!unsaved()) { go(); return; }
      var box = el("div", "", "leaveask");
      function back() { bar.removeChild(box); bar.classList.remove("asking"); }
      box.appendChild(el("p", question));
      var pair = el("div", "", "grid");
      pair.appendChild(button("저장하기", function () { back(); save.click(); if (!warn.hidden) warn.scrollIntoView({ block: "center" }); }));
      pair.appendChild(button("버리고 나가기", go));
      box.appendChild(pair);
      box.appendChild(button("계속 있기", back, "wide"));
      bar.classList.add("asking"); bar.appendChild(box);
    }
    bottomBar(view, function () { leave(function () { close(to || c.id); }); });
    var home = view.querySelector(".bottombar").lastChild;
    var goHome = home.onclick;
    home.onclick = function () { leave(goHome); };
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

  // ── 대표 사진: 작물마다 한 장, 내 폰에만. 영농 기록과 따로 저장한다 ──
  function coverName(dbName) { return (dbName || "ftt") + "-cover"; }
  function coverList(dbName) {
    return photoDb("readonly", function (st) { return st.getAll(); }, coverName(dbName));
  }

  function coverBox(c) {
    var box = el("div", "", "cover"), shown = el("div"), tools = el("div"), say = el("p", "", "notice");
    say.hidden = true; say.setAttribute("role", "status");
    var mine = null, url = "", open = false, busy = false, asking = false;
    function tell(t) { say.textContent = t; say.hidden = !t; }
    function chooser(camera) {
      var input = el("input");
      input.type = "file"; input.accept = "image/*"; input.hidden = true;
      if (camera) input.setAttribute("capture", "environment");
      input.onchange = function () {
        var file = input.files[0];
        input.value = "";
        if (!file || busy) return;
        busy = true; tell("사진을 준비하고 있습니다.");
        shrink(file).then(function (p) {
          var item = { id: c.id, crop: c.id, blob: p.blob, w: p.w, h: p.h, updatedAt: Date.now() };
          return photoDb("readwrite", function (st) { return st.put(item); }, coverName()).then(function () {
            if (navigator.storage && navigator.storage.persist) navigator.storage.persist();
            busy = false; open = false; mine = item; tell("대표 사진을 저장했습니다."); paint();
          }, function () { busy = false; tell("저장하지 못했습니다. 저장 공간이 부족할 수 있습니다."); });
        }, function () { busy = false; tell("이 사진은 열 수 없습니다. 다른 사진을 골라 주세요."); });
      };
      tools.appendChild(input);
      return button(camera ? "사진 찍기" : "앨범 사진", function () { input.click(); });
    }
    function paint() {
      shown.textContent = ""; tools.textContent = "";
      if (url) { URL.revokeObjectURL(url); url = ""; }
      if (mine) { url = URL.createObjectURL(mine.blob); shown.appendChild(figure({ src: url, alt: c.name + " 내 대표 사진", caption: "내 대표 사진" })); }
      else if (c.photo) shown.appendChild(figure(c.photo));
      else shown.appendChild(el("p", "대표 사진이 아직 없습니다.", "note"));
      var main = button(open ? "닫기" : mine || c.photo ? "대표 사진 바꾸기" : "대표 사진 넣기",
        function () { open = !open; asking = false; tell(""); paint(); }, "sub");
      main.setAttribute("aria-expanded", String(open));
      tools.appendChild(main);
      if (!open) return;
      var row = el("div", "", "grid shoot");
      row.appendChild(chooser(true)); row.appendChild(chooser(false));
      tools.appendChild(row);
      tools.appendChild(el("p", "고른 사진은 이 폰에만 저장됩니다.", "note"));
      if (!mine) return;
      if (!asking) { tools.appendChild(button("내 사진 지우기", function () { asking = true; paint(); }, "sub gap")); return; }
      tools.appendChild(el("p", "내 대표 사진을 지울까요?", "notice"));
      var two = el("div", "", "grid");
      two.appendChild(button("지우기", function () {
        photoDb("readwrite", function (st) { return st.delete(c.id); }, coverName()).then(function () {
          mine = null; open = false; asking = false; tell("내 대표 사진을 지웠습니다."); paint();
        }, function () { tell("지우지 못했습니다."); });
      }));
      two.appendChild(button("그만두기", function () { asking = false; paint(); }));
      tools.appendChild(two);
    }
    box.appendChild(shown); box.appendChild(say); box.appendChild(tools);
    paint();
    photoDb("readonly", function (st) { return st.get(c.id); }, coverName()).then(function (x) {
      if (x) { mine = x; paint(); }
    }, function () {});
    return box;
  }

  // 사진 번호도 작물·날짜마다 01부터, 지운 번호는 다시 쓰지 않는다
  function photoName(store, cropName, date) {
    if (!store.pseq) store.pseq = {};
    return newId(store.pseq, cropName, "사진", date) + ".jpg";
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

  function photoAddScreen(c) {
    var fromNotes = history.state && history.state.from === "notes";
    var title = el("h1", "", "rec-title");
    title.appendChild(el("span", c.name, "crop-box"));
    title.appendChild(document.createTextNode(" "));
    title.appendChild(el("span", "사진 넣기", "rec-word"));
    view.appendChild(title);
    var step = "", picture = null, busy = false, preview = "";
    var warn = el("p", "", "notice");
    warn.hidden = true; warn.setAttribute("role", "alert");
    function tell(t) { warn.textContent = t; warn.hidden = !t; }

    view.appendChild(el("h2", "현재 경작 단계"));
    var names = c.sections.map(function (x) { return pickName(c, x.title.charAt(0)); });
    var first = el("p", "", "notice first");
    var hint = firstHint(c, first);
    var chosen = pre && pre.crop === c.id ? [pickName(c, pre.step)] : [];
    var after = el("div"); // 사진을 고른 뒤에만 보인다
    after.hidden = true;
    // 앨범 사진은 다른 날 찍었을 수 있어 찍은 날을 묻는다
    var today = iso(todayFromAddress().date);
    var dayLab = el("label", "찍은 날", "field"), dayBox = el("input");
    dayBox.type = "date"; dayBox.max = today;
    dayLab.appendChild(dayBox); dayLab.hidden = true;
    function picked() {
      step = chosen.length ? chosen[0].charAt(0) : "";
      tell("");
      hint(step);
    }
    var stepRow = chips(names, chosen, true, function () { picked(); refold(); });
    view.appendChild(stepRow);
    var refold = foldPicker(stepRow, function () { return chosen[0] || ""; });
    view.appendChild(first);
    picked();

    var shown = el("div");
    function chooser(camera) {
      var input = el("input");
      input.type = "file"; input.accept = "image/*"; input.hidden = true;
      if (camera) input.setAttribute("capture", "environment");
      input.onchange = function () {
        var file = input.files[0];
        input.value = "";
        if (!file) return;
        busy = true; picture = null; after.hidden = true;
        dayLab.hidden = camera; dayBox.value = today; shown.textContent = "";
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
          after.hidden = false;
        }, function () {
          busy = false; shown.textContent = "";
          tell("이 사진은 열 수 없습니다. 다른 사진을 골라 주세요.");
        });
      };
      view.appendChild(input);
      return button(camera ? "사진 찍기" : "앨범 사진", function () { input.click(); });
    }
    var row = el("div", "", "grid");
    row.appendChild(chooser(true)); row.appendChild(chooser(false));
    row.classList.add("shoot");
    view.appendChild(row);
    view.appendChild(shown);
    after.appendChild(dayLab);

    var lab = el("label", "한 줄 설명 (안 써도 됩니다)", "field");
    var text = el("input");
    text.type = "text"; text.maxLength = 100; text.placeholder = "예: 벌레 먹은 잎"; text.className = "faint";
    lab.appendChild(text); after.appendChild(lab);

    var save = button("저장", function () {
      if (!step) { tell("어느 단계인지 먼저 골라 주세요."); return; }
      if (busy) { tell("사진을 준비하고 있습니다. 잠시만 기다려 주세요."); return; }
      if (!picture) { tell("사진을 찍거나 골라 주세요."); return; }
      var store = loadNotes(c.id);
      if (!store) { tell("저장하지 못했습니다. 지난 기록을 읽지 못했습니다."); return; }
      var now = todayFromAddress().date, date = now;
      if (!dayLab.hidden && dayBox.value) {
        if (dayBox.value > today) { tell("찍은 날이 오늘보다 뒤입니다. 날짜를 확인해 주세요."); return; }
        date = parseDay(dayBox.value) || now;
      }
      var season = ensureSeason(c, now);
      if (!season) { tell("저장하지 못했습니다. 저장 공간을 확인해 주세요."); return; }
      var item = {
        id: photoName(store, c.name, date), v: 1, crop: c.id, date: iso(date), made: Date.now(),
        step: step, care: [], pest: "", text: text.value.trim(),
        season: season.id, updatedAt: Date.now(), plant: season.plant, blob: picture.blob, w: picture.w, h: picture.h
      };
      save.disabled = true;
      // 번호를 먼저 남겨야 같은 번호를 두 번 쓰지 않는다
      if (!saveNotes(c.id, store)) { save.disabled = false; tell("저장하지 못했습니다. 저장 공간을 확인해 주세요."); return; }
      photoDb("readwrite", function (st) { return st.add(item); }).then(function () {
        if (navigator.storage && navigator.storage.persist) navigator.storage.persist();
        if (preview) URL.revokeObjectURL(preview);
        flash = "저장했습니다";
        if (location.hash !== "#" + c.id + "/photoadd") return;
        if (fromNotes) history.back();
        else { history.replaceState(history.state, "", "#" + c.id + "/notes"); render(); }
      }, function () {
        save.disabled = false;
        tell("저장하지 못했습니다. 저장 공간이 부족할 수 있습니다.");
      });
    }, "wide gap");
    after.appendChild(save);
    after.appendChild(el("p", "[저장]을 눌러야 남습니다. 폰 앨범에는 안 남을 수 있습니다.", "note"));
    view.appendChild(after);
    view.appendChild(warn);
    guardedBar(c, "저장하지 않은 사진이 있습니다.", function () { return busy || !!picture; }, save, warn);
  }

  // ── 전체 백업: 모든 회차·기록·사진을 zip 파일 하나로 (기록_백업_규격_v2) ──
  var BACKUP_KEY = "ftt.backup.last", BACKUP_DAYS = 30;

  // 한국 시간 표기 "2027-06-20T18:00:00+09:00"
  function stamp(ms) {
    return ms ? new Date(ms + 9 * 3600000).toISOString().slice(0, 19) + "+09:00" : "";
  }

  // 사진 한 장은 사진 하나를 가진 기록 한 건으로 담는다. 적은 글은 그대로 옮긴다.
  function backupRecord(c, x, season, photo) {
    var planted = season && season.plant ? parseDay(season.plant.date) : null;
    var date = parseDay(x.date);
    var day = planted && date && date >= planted ? Math.round((date - planted) / DAY) + 1 : null;
    var r = {
      id: x.id, updatedAt: stamp(x.updatedAt || x.made), made: stamp(x.made), date: x.date, day: day,
      step: x.step ? shortStep(c, x.step).replace(/^[①-⑦]\s*/, "") : "", stepNo: x.step || "", care: x.care || [], answers: x.answers || {},
      tip: x.tip || "", pest: x.pest || "", text: photo ? "" : (x.text || ""), differ: !!x.differ,
      video: !!x.video, weather: null, photos: []
    };
    if (photo && x.kind === "audio") r.audio = { id: x.id, file: "음성/" + x.id, type: x.blob && x.blob.type || "", sec: x.sec || 0, text: x.text || "" };
    else if (photo) r.photos.push({ id: x.id, file: "사진/" + x.id, w: x.w, h: x.h, text: x.text || "" });
    return r;
  }

  // data: [{crop, seasons, notes, photos}] → 텃밭.json 내용과 zip에 넣을 사진
  function backupData(data, region, now) {
    var out = { format: "ftt-backup", v: 1, exportedAt: stamp(now), region: region, seasons: [], others: [] };
    var files = [], count = 0;
    data.forEach(function (d) {
      var c = d.crop, byId = {};
      d.seasons.list.forEach(function (season) {
        var p = season.plant, item = {
          id: season.id, crop: { id: c.id, name: c.name, variety: season.variety || "" },
          started: season.started || "", updatedAt: stamp(season.updatedAt),
          planted: p ? { date: p.date, method: p.method || "", place: p.place || "", count: season.count || "" } : null,
          finished: season.finished ? { date: season.finished, result: season.result || "", next: season.next || "", harvest: season.harvest || "" } : null,
          records: []
        };
        // 네 단계 선택에서 생긴 값. 없으면 담지 않는다(예전 백업과 같은 모양)
        if (season.harvesting) item.harvesting = true;
        if (season.unset) item.unset = true;
        if (startUnknown(season)) item.noStart = true;
        if (season.startAbout) item.startAbout = season.startAbout;
        if (d.seasons.ended === season.id) item.ended = true;
        if (!p && season.count) item.count = season.count;
        byId[season.id] = { item: item, season: season };
        out.seasons.push(item);
      });
      function add(x, photo) {
        var at = byId[x.season];
        var r = backupRecord(c, x, at && at.season, photo);
        if (at) at.item.records.push(r);
        else { r.crop = { id: c.id, name: c.name }; out.others.push(r); }
        count++;
      }
      d.notes.list.forEach(function (n) { add(n, false); });
      d.photos.forEach(function (x) {
        add(x, true);
        files.push({ name: (x.kind === "audio" ? "음성/" : "사진/") + x.id, blob: x.blob });
      });
      // 대표 사진은 기록이 아니므로 따로 담는다. 없으면 담지 않는다(예전 백업과 같은 모양)
      if (d.cover) {
        var file = "대표사진/" + c.id + ".jpg";
        if (!out.covers) out.covers = [];
        out.covers.push({ crop: { id: c.id, name: c.name }, file: file, w: d.cover.w, h: d.cover.h, updatedAt: stamp(d.cover.updatedAt) });
        files.push({ name: file, blob: d.cover.blob });
      }
    });
    return { json: out, photos: files, records: count, seasons: out.seasons.length };
  }

  // 글작성 프로그램용 차례표 journal.json (일지 공통 규격 v1). 텃밭.json 내용을 옮긴다
  function journalData(json) {
    var out = { format: "journal-exchange", v: 1, source: { app: "farm-to-table", appVersion: "" },
      exportedAt: json.exportedAt, part: { index: 1, of: 1 }, journals: [], entries: [], attachments: [] };
    function journal(id, crop, records, info) {
      var p = info.planted || {}, f = info.finished || {};
      var first = records.map(function (r) { return r.date; }).sort()[0];
      out.journals.push({
        id: id, type: "garden", title: crop.name + (crop.variety ? " (" + crop.variety + ")" : "") + (info.other ? " 그 밖의 기록" : " 재배"),
        start: info.started || p.date || first || null, end: f.date || null,
        place: { name: p.place || "", region: json.region || "", address: "", lat: null, lon: null, private: false },
        details: { crop: crop.name, variety: crop.variety || "", method: p.method || "", plantedOn: p.date || null,
          count: p.count || info.count || "", result: f.result || "", harvest: f.harvest || "", next: f.next || "" },
        review: { rating: null, summary: "", tips: "", sponsored: false }
      });
      records.forEach(function (r) { entry(id, r); });
    }
    function entry(journalId, r) {
      var answers = Object.keys(r.answers || {}).map(function (k) { return { q: k, a: String(r.answers[k]) }; });
      if (r.tip) answers.push({ q: "해 보니", a: r.tip });
      if (r.pest) answers.push({ q: "병해충", a: r.pest });
      var tags = (r.care || []).slice();
      if (r.differ) tags.push("안내와 다른 점");
      if (r.video) tags.push("영상 찍음");
      function media(m, type, more) {
        var x = { id: "ftt:media:" + m.id, type: type, file: m.file, caption: m.text || "", tag: "", takenOn: null,
          width: null, height: null, seconds: null, transcript: "", private: false };
        Object.keys(more).forEach(function (k) { x[k] = more[k]; });
        return x;
      }
      var list = (r.photos || []).map(function (m) { return media(m, "photo", { width: m.w || null, height: m.h || null }); });
      if (r.audio) list.push(media(r.audio, "audio", { seconds: r.audio.sec || null }));
      out.entries.push({ id: "ftt:" + r.id, journalId: journalId, date: r.date, time: null, createdAt: r.made, updatedAt: r.updatedAt,
        day: r.day, stage: r.step || "", tags: tags, text: r.text || "", answers: answers,
        location: null, weather: null, private: false, media: list });
    }
    json.seasons.forEach(function (s) { journal("ftt:" + s.id, s.crop, s.records, s); });
    var crops = [];
    json.others.forEach(function (r) { if (crops.indexOf(r.crop.id) < 0) crops.push(r.crop.id); });
    crops.forEach(function (id) {
      var mine = json.others.filter(function (r) { return r.crop.id === id; });
      journal("ftt:other:" + id, mine[0].crop, mine, { other: true });
    });
    return out;
  }

  var CRC = (function () {
    var t = [];
    for (var n = 0; n < 256; n++) {
      var v = n;
      for (var k = 0; k < 8; k++) v = v & 1 ? 0xedb88320 ^ (v >>> 1) : v >>> 1;
      t[n] = v >>> 0;
    }
    return t;
  })();

  function crc32(bytes) {
    var v = 0xffffffff;
    for (var i = 0; i < bytes.length; i++) v = CRC[(v ^ bytes[i]) & 255] ^ (v >>> 8);
    return (v ^ 0xffffffff) >>> 0;
  }

  function bytesOf(blob) {
    return new Promise(function (done, fail) {
      var reader = new FileReader();
      reader.onload = function () { done(new Uint8Array(reader.result)); };
      reader.onerror = function () { fail(reader.error); };
      reader.readAsArrayBuffer(blob);
    });
  }

  // 압축하지 않는 zip. 사진은 이미 JPEG이라 압축해도 거의 줄지 않는다.
  function zip(files, when) {
    var enc = new TextEncoder(), parts = [], index = [], offset = 0, size = 0;
    var time = (when.getHours() << 11) | (when.getMinutes() << 5) | (when.getSeconds() >> 1);
    var date = ((when.getFullYear() - 1980) << 9) | ((when.getMonth() + 1) << 5) | when.getDate();
    function head(length, values) {
      var b = new Uint8Array(length), view = new DataView(b.buffer), at = 0;
      values.forEach(function (v) {
        if (v[0] === 2) view.setUint16(at, v[1], true); else view.setUint32(at, v[1], true);
        at += v[0];
      });
      return b;
    }
    return files.reduce(function (before, f) {
      return before.then(function () { return bytesOf(f.blob); }).then(function (data) {
        var name = enc.encode(f.name), crc = crc32(data);
        // 0x0800: 파일 이름이 UTF-8 (한글 이름)
        var common = [[2, 20], [2, 0x0800], [2, 0], [2, time], [2, date], [4, crc], [4, data.length], [4, data.length], [2, name.length], [2, 0]];
        parts.push(head(30, [[4, 0x04034b50]].concat(common)), name, f.blob);
        var entry = head(46, [[4, 0x02014b50], [2, 20]].concat(common, [[2, 0], [2, 0], [2, 0], [4, 0], [4, offset]]));
        index.push(entry, name);
        offset += 30 + name.length + data.length;
        size += 46 + name.length;
      });
    }, Promise.resolve()).then(function () {
      var end = head(22, [[4, 0x06054b50], [2, 0], [2, 0], [2, files.length], [2, files.length], [4, size], [4, offset], [2, 0]]);
      return new Blob(parts.concat(index, end), { type: "application/zip" });
    });
  }

  // 저장된 것을 모두 읽는다. 하나라도 읽지 못하면 반쪽 백업을 만들지 않는다.
  function gather(dbName) {
    return Promise.all([photoDb("readonly", function (st) { return st.getAll(); }, dbName), coverList(dbName)]).then(function (all) {
      var photos = all[0], covers = all[1];
      return crops.map(function (c) {
        var seasons = loadSeasons(c), notes = loadNotes(c.id);
        if (!seasons || !notes) throw new Error("read");
        return { crop: c, seasons: seasons, notes: notes, photos: photos.filter(function (x) { return x.crop === c.id; }),
          cover: covers.filter(function (x) { return x.crop === c.id; })[0] || null };
      });
    });
  }

  // 백업 zip에 함께 넣는 읽기용 일지. 압축을 풀고 열면 앱 없이도 볼 수 있다
  function diaryHtml(json, sounds) {
    function esc(v) { return String(v == null ? "" : v).replace(/[&<>"]/g, function (m) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[m]; }); }
    function line(name, value) { return value ? "<p>" + (name ? "<b>" + name + ":</b> " : "") + esc(value).replace(/\n/g, "<br>") + "</p>" : ""; }
    function byDate(a, b) { return a.date === b.date ? (a.made < b.made ? -1 : 1) : (a.date < b.date ? -1 : 1); }
    function entry(r) {
      var out = "<article><h3>" + esc(r.date) + (r.day ? " · " + r.day + "일째" : "") + (r.step ? " · " + esc(r.step) : "") + "</h3>";
      out += line("한 일", (r.care || []).join(", ")) + line("병해충", r.pest);
      Object.keys(r.answers || {}).forEach(function (k) { out += line(esc(k), r.answers[k]); });
      out += line("해 보니", r.tip) + line("", r.text);
      (r.photos || []).forEach(function (p) { out += '<img src="' + esc(p.file) + '" alt="사진">' + line("", p.text); });
      if (r.audio) out += '<audio controls src="' + esc(sounds[r.audio.file] || r.audio.file) + '"></audio>' + line("", r.audio.text);
      return out + "</article>";
    }
    var body = json.seasons.map(function (s) {
      var p = s.planted, f = s.finished;
      return "<section><h2>" + esc(s.crop.name) + (s.crop.variety ? " (" + esc(s.crop.variety) + ")" : "") + "</h2>" +
        line("심은 날", p && p.date) + line("심은 방법", p && p.method) + line("심은 곳", p && p.place) + line("심은 수", p && p.count) +
        line("마친 날", f && f.date) + line("결과", f && f.result) + line("거둔 양", f && f.harvest) + line("다음에는", f && f.next) +
        s.records.slice().sort(byDate).map(entry).join("") + "</section>";
    }).join("");
    if (json.others.length) body += "<section><h2>그 밖의 기록</h2>" + json.others.slice().sort(byDate).map(function (r) {
      return entry(r).replace("<h3>", "<h3>" + esc(r.crop.name) + " · ");
    }).join("") + "</section>";
    return '<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>텃밭 기록장</title>' +
      "<style>body{font-family:sans-serif;font-size:19px;line-height:1.6;max-width:640px;margin:0 auto;padding:14px;background:#fbf8f0;color:#1f2a1a}" +
      "h2{color:#1f4a1f;border-left:8px solid #2f6b2f;padding-left:10px}article{background:#fff;border:1px solid #c6d3b4;border-radius:12px;padding:4px 14px;margin:12px 0}" +
      "h3{font-size:19px}img,audio{width:100%;margin:6px 0;border-radius:8px}</style></head><body><h1>텃밭 기록장</h1>" +
      line("만든 날", json.exportedAt.slice(0, 10)) + line("지역", json.region) + body + "</body></html>";
  }

  // 폰 브라우저는 옆 폴더의 녹음을 읽지 못해, 녹음은 기록장.html 안에 담는다
  function soundUrls(files) {
    var out = {};
    return Promise.all(files.filter(function (f) { return f.name.indexOf("음성/") === 0; }).map(function (f) {
      return new Promise(function (done, fail) {
        var reader = new FileReader(), type = /\.m4a$/.test(f.name) ? "audio/mp4" : "audio/webm";
        reader.onload = function () { out[f.name] = reader.result; done(); };
        reader.onerror = function () { fail(reader.error); };
        reader.readAsDataURL(new Blob([f.blob], { type: type }));
      });
    })).then(function () { return out; });
  }

  function makeBackup(data, region, now) {
    var b = backupData(data, region, now.getTime());
    var text = new Blob([JSON.stringify(b.json, null, 1)], { type: "application/json" });
    var journal = new Blob([JSON.stringify(journalData(b.json), null, 1)], { type: "application/json" });
    return soundUrls(b.photos).then(function (sounds) {
      var diary = new Blob([diaryHtml(b.json, sounds)], { type: "text/html" });
      return zip([{ name: "journal.json", blob: journal }, { name: "텃밭.json", blob: text }, { name: "기록장.html", blob: diary }].concat(b.photos), now).then(function (file) {
        return { blob: file, name: "텃밭백업_" + iso(now).replace(/-/g, "") + ".zip", records: b.records, seasons: b.seasons, photos: b.photos.filter(function (f) { return f.name.indexOf("사진/") === 0; }).length,
          voices: b.photos.filter(function (f) { return f.name.indexOf("음성/") === 0; }).length,
          covers: (b.json.covers || []).length };
      });
    });
  }

  function download(blob, name) {
    var url = URL.createObjectURL(blob), a = el("a");
    a.href = url; a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
  }

  function lastBackup() {
    try { return parseDay(localStorage.getItem(BACKUP_KEY)); } catch (e) { return null; }
  }

  // 백업한 지 30일이 지났거나, 한 번도 안 했는데 처음 저장한 지 30일이 지났을 때
  function backupDue(last, first, today) {
    var from = last || first;
    return !!from && Math.round((today - from) / DAY) >= BACKUP_DAYS;
  }

  // 저장한 기록이 없으면 null. 이 표시가 없던 때의 기록은 처음 본 날부터 센다
  function firstDay() {
    var any = crops.some(function (c) { var s = loadSeasons(c); return !!s && s.list.length > 0; });
    if (!any) return null;
    markFirst();
    try { return parseDay(localStorage.getItem(FIRST_KEY)); } catch (e) { return null; }
  }

  function backupCard(today) {
    var box = el("div", "", "backup");
    var save = el("section", "", "block b-status"), load = el("section", "", "block b-new");
    var due = el("p", "", "notice");
    var state = el("p", "", "note"), say = el("p", "", "notice");
    say.hidden = true; say.setAttribute("role", "status");
    function show() {
      var last = lastBackup();
      due.hidden = !backupDue(last, firstDay(), today);
      due.textContent = (last ? "마지막 백업 후 " + Math.round((today - last) / DAY) + "일이 지났습니다." : "아직 백업한 적이 없습니다.") +
        " 기록을 잃지 않게 정기적으로 백업해 주세요.";
      state.hidden = !last && !due.hidden;
      state.textContent = last ? "마지막 백업: " + last.getFullYear() + "년 " + label(last) : "아직 백업한 적이 없습니다";
    }
    var b = button("전체 백업하기", function () {
      b.disabled = true; say.hidden = false; say.textContent = "백업 파일을 만들고 있습니다. 잠시만 기다려 주세요.";
      gather().then(function (data) { return makeBackup(data, REGION.name, new Date()); }).then(function (f) {
        if (!f.seasons && !f.records && !f.covers) { say.textContent = "아직 백업할 기록이 없습니다."; b.disabled = false; return; }
        download(f.blob, f.name);
        try { localStorage.setItem(BACKUP_KEY, iso(today)); } catch (e) {}
        say.textContent = "백업 파일을 내려받았습니다: " + f.name + " (재배 " + f.seasons + "건, 기록 " + f.records + "건, 사진 " + f.photos + "장" + (f.voices ? ", 음성 " + f.voices + "개" : "") + (f.covers ? ", 대표 사진 " + f.covers + "장" : "") + "). 내려받기(다운로드) 폴더를 확인해 주세요.";
        b.disabled = false; show();
      }).catch(function () {
        say.textContent = "백업하지 못했습니다. 저장한 기록은 그대로 있습니다. 화면을 새로 고친 뒤 다시 눌러 주세요.";
        b.disabled = false;
      });
    });
    save.appendChild(el("h2", "백업하기"));
    save.appendChild(due);
    save.appendChild(el("p", "기록을 파일 하나로 내려받습니다."));
    save.appendChild(b); save.appendChild(state); save.appendChild(say);
    save.appendChild(el("p", "사진까지 함께 보려면 PC에서 압축을 풀고 '기록장.html'을 여세요.", "note"));
    load.appendChild(el("h2", "되살리기"));
    load.appendChild(el("p", "백업 파일의 기록을 이 폰에 다시 넣습니다."));
    load.appendChild(restoreBox());
    box.appendChild(save); box.appendChild(load);
    show();
    return box;
  }

  // ── 가져오기: 백업 파일을 되살린다. 이 폰의 기록은 지우지 않는다 ──
  var restored = "";

  // 백업 zip에서 파일 이름 → Blob. 다른 프로그램이 다시 압축한 zip도 읽는다.
  function unzip(file) {
    return bytesOf(file).then(function (b) {
      var v = new DataView(b.buffer), end = -1, out = {}, jobs = [];
      for (var i = b.length - 22; i >= 0 && i >= b.length - 65557; i--) {
        if (v.getUint32(i, true) === 0x06054b50) { end = i; break; }
      }
      if (end < 0) throw new Error("zip");
      var count = v.getUint16(end + 10, true), at = v.getUint32(end + 16, true), dec = new TextDecoder();
      for (var n = 0; n < count; n++) {
        if (v.getUint32(at, true) !== 0x02014b50) throw new Error("zip");
        var method = v.getUint16(at + 10, true), size = v.getUint32(at + 20, true);
        var nameLen = v.getUint16(at + 28, true), head = v.getUint32(at + 42, true);
        var name = dec.decode(b.subarray(at + 46, at + 46 + nameLen));
        var from = head + 30 + v.getUint16(head + 26, true) + v.getUint16(head + 28, true);
        jobs.push(unpack(name, method, b.subarray(from, from + size)));
        at += 46 + nameLen + v.getUint16(at + 30, true) + v.getUint16(at + 32, true);
      }
      function unpack(name, method, data) {
        if (method === 0) { out[name] = new Blob([data]); return Promise.resolve(); }
        if (method !== 8 || !window.DecompressionStream) return Promise.reject(new Error("zip"));
        var stream = new Blob([data]).stream().pipeThrough(new DecompressionStream("deflate-raw"));
        return new Response(stream).blob().then(function (x) { out[name] = x; });
      }
      return Promise.all(jobs).then(function () { return out; });
    });
  }

  function readBackup(file) {
    return unzip(file).then(function (files) {
      if (!files["텃밭.json"]) throw new Error("format");
      return bytesOf(files["텃밭.json"]).then(function (bytes) {
        var json = JSON.parse(new TextDecoder().decode(bytes));
        if (!json || json.format !== "ftt-backup" || !Array.isArray(json.seasons)) throw new Error("format");
        return { json: json, files: files };
      });
    });
  }

  // 지운 번호는 다시 쓰지 않으므로, 가져온 번호까지 순번에 반영한다
  function keepSeq(seq, id) {
    var m = /_(\d{8})_(\d+)_[a-z0-9]{4}(\.jpg|\.webm|\.m4a)?$/.exec(id);
    if (m) seq[m[1]] = Math.max(seq[m[1]] || 0, +m[2]);
  }

  // 백업의 시각이 더 늦을 때만 바꾼다. 백업은 초 단위까지만 적혀 있다.
  function newer(fileTime, mine) {
    return (Date.parse(fileTime) || 0) > Math.floor((mine || 0) / 1000) * 1000;
  }

  // data: gather() 결과(지금 폰). 바꿀 내용을 계산만 하고 저장은 하지 않는다.
  function mergeBackup(data, backup) {
    var json = backup.json, plan = { crops: [], photos: [], covers: [], seasonsAdded: 0, seasonsChanged: 0, added: 0, changed: 0, same: 0, missing: 0, unknown: 0 };
    var by = {};
    data.forEach(function (d) {
      by[d.crop.id] = {
        crop: d.crop, seasons: JSON.parse(JSON.stringify(d.seasons)), notes: JSON.parse(JSON.stringify(d.notes)),
        photos: d.photos.slice(), cover: d.cover || null, touched: false
      };
    });
    function find(list, id) { return list.filter(function (x) { return x.id === id; })[0]; }

    function record(d, r, season) {
      if (!r || typeof r.id !== "string" || !parseDay(r.date)) return;
      var a = r.audio, p = a || r.photos && r.photos[0];
      var list = p ? d.photos : d.notes.list;
      var old = find(list, r.id);
      if (old && !newer(r.updatedAt, old.updatedAt || old.made)) { plan.same++; return; }
      var blob = p ? backup.files[p.file] : null;
      if (p && !blob && !(old && old.blob)) { plan.missing++; return; }
      var x = {
        id: r.id, season: season ? season.id : "", date: r.date,
        made: Date.parse(r.made || r.updatedAt) || Date.now(), updatedAt: Date.parse(r.updatedAt) || Date.now(),
        step: r.stepNo || "", care: r.care || [], plant: season ? season.plant : null,
        text: p ? p.text || "" : r.text || ""
      };
      if (r.answers && Object.keys(r.answers).length) x.answers = r.answers;
      if (r.tip) x.tip = r.tip;
      if (r.video) x.video = true;
      if (p) {
        x.v = 1; x.crop = d.crop.id; x.pest = r.pest || "";
        x.blob = blob ? new Blob([blob], { type: a ? a.type || "audio/webm" : "image/jpeg" }) : old.blob;
        if (a) { x.kind = "audio"; x.sec = a.sec || 0; } else { x.w = p.w; x.h = p.h; }
        if (!d.notes.pseq) d.notes.pseq = {};
        keepSeq(d.notes.pseq, x.id);
        plan.photos.push(x);
      } else {
        x.differ = !!r.differ;
        if (r.pest) x.pest = r.pest;
        keepSeq(d.notes.seq, x.id);
      }
      if (old) { list[list.indexOf(old)] = x; plan.changed++; } else { list.push(x); plan.added++; }
      d.touched = true;
    }

    json.seasons.forEach(function (item) {
      var d = item && item.crop && by[item.crop.id];
      if (!d || typeof item.id !== "string") { plan.unknown++; return; }
      var old = find(d.seasons.list, item.id), season = old;
      if (!old || newer(item.updatedAt, old.updatedAt)) {
        var p = item.planted, f = item.finished;
        season = {
          id: item.id, started: item.started || "",
          plant: p ? { v: 1, date: p.date, method: p.method || "", place: p.place || "" } : null,
          variety: item.crop.variety || "", count: p && p.count || item.count || "", finished: f ? f.date : "",
          updatedAt: Date.parse(item.updatedAt) || Date.now()
        };
        if (f) { season.result = f.result || ""; season.next = f.next || ""; season.harvest = f.harvest || ""; }
        if (item.harvesting) season.harvesting = true;
        if (item.unset) season.unset = true;
        if (item.noStart) season.noStart = true;
        if (item.startAbout) season.startAbout = item.startAbout;
        if (item.ended && f) d.seasons.ended = season.id;
        if (old) { d.seasons.list[d.seasons.list.indexOf(old)] = season; plan.seasonsChanged++; }
        else { d.seasons.list.push(season); plan.seasonsAdded++; }
        keepSeq(d.seasons.seq, season.id);
        d.touched = true;
      }
      (item.records || []).forEach(function (r) { record(d, r, season); });
    });
    (json.others || []).forEach(function (r) {
      var d = r && r.crop && by[r.crop.id];
      if (d) record(d, r, null); else plan.unknown++;
    });

    (json.covers || []).forEach(function (r) {
      var d = r && r.crop && by[r.crop.id];
      if (!d) { plan.unknown++; return; }
      if (d.cover && !newer(r.updatedAt, d.cover.updatedAt)) { plan.same++; return; }
      var blob = backup.files[r.file];
      if (!blob) { plan.missing++; return; }
      plan.covers.push({ id: d.crop.id, crop: d.crop.id, blob: new Blob([blob], { type: "image/jpeg" }), w: r.w, h: r.h, updatedAt: Date.parse(r.updatedAt) || Date.now() });
    });

    Object.keys(by).forEach(function (k) {
      var d = by[k];
      if (!d.touched) return;
      var cur = currentSeason(d.seasons);
      if (cur) d.seasons.current = cur.id;
      plan.crops.push(d);
    });
    return plan;
  }

  // 사진을 먼저 저장한다. 중간에 실패해도 다시 가져오면 이어서 채워진다.
  function applyMerge(plan, dbName) {
    var saved = !plan.photos.length ? Promise.resolve() : photoDb("readwrite", function (st) {
      var last;
      plan.photos.forEach(function (x) { last = st.put(x); });
      return last;
    }, dbName);
    var covered = !plan.covers.length ? saved : saved.then(function () {
      return photoDb("readwrite", function (st) {
        var last;
        plan.covers.forEach(function (x) { last = st.put(x); });
        return last;
      }, coverName(dbName));
    });
    return covered.then(function () {
      plan.crops.forEach(function (d) {
        if (!saveNotes(d.crop.id, d.notes) || !saveSeasons(d.crop.id, d.seasons)) throw new Error("save");
      });
      if (plan.photos.length && navigator.storage && navigator.storage.persist) navigator.storage.persist();
    });
  }

  // 파일 고르기 → 무엇이 달라지는지 보여 주기 → [되살리기]
  function restoreBox() {
    var box = el("div"), input = el("input"), say = el("div");
    input.type = "file"; input.accept = ".zip,application/zip"; input.hidden = true;
    var pick = button("백업 가져오기", function () { input.click(); }, "wide gap");
    function tell(text) {
      say.textContent = "";
      var p = el("p", text, "notice"); p.setAttribute("role", "status");
      say.appendChild(p);
    }
    input.onchange = function () {
      var file = input.files[0];
      input.value = "";
      if (!file) return;
      tell("백업 파일을 읽고 있습니다. 잠시만 기다려 주세요.");
      readBackup(file).then(function (backup) {
        return gather().then(function (data) { return mergeBackup(data, backup); }).then(function (plan) {
          var when = String(backup.json.exportedAt || "").slice(0, 10);
          var made = parseDay(when) ? fullDay(when) + "에 만든 백업입니다. " : "";
          if (!plan.crops.length && !plan.covers.length) {
            tell(made + "이 폰에 새로 더할 것이 없습니다.");
            return;
          }
          tell(made + "새로 더할 것: 재배 " + plan.seasonsAdded + "건, 기록 " + plan.added + "건.\n더 새것으로 바꿀 것: 재배 " + plan.seasonsChanged + "건, 기록 " + plan.changed + "건." + (plan.covers.length ? "\n대표 사진: " + plan.covers.length + "장." : "") + "\n 이 폰의 다른 기록은 그대로 둡니다. 전에 지운 기록이 백업에 있으면 다시 생깁니다.");
          var two = el("div", "", "grid");
          var yes = button("되살리기", function () {
            yes.disabled = true;
            applyMerge(plan).then(function () {
              restored = "되살렸습니다. 새 재배 " + plan.seasonsAdded + "건, 새 기록 " + plan.added + "건, 바꾼 재배 " + plan.seasonsChanged + "건, 바꾼 기록 " + plan.changed + "건" + (plan.covers.length ? ", 대표 사진 " + plan.covers.length + "장" : "") +
                (plan.missing ? ", 사진 파일이 없어 넘어간 기록 " + plan.missing + "건" : "") + "입니다.";
              var y = window.scrollY;
              shown = null; render(); window.scrollTo(0, y);
            }).catch(function () {
              tell("다 되살리지 못했습니다. 저장 공간을 확인한 뒤 [백업 가져오기]를 다시 눌러 주세요.");
            });
          });
          two.appendChild(yes);
          two.appendChild(button("그만두기", function () { say.textContent = ""; }));
          say.appendChild(two);
        });
      }).catch(function () {
        tell("이 파일은 읽지 못했습니다. [전체 백업하기]로 받은 텃밭백업 zip 파일을 골라 주세요.");
      });
    };
    box.appendChild(pick); box.appendChild(input); box.appendChild(say);
    if (restored) { tell(restored); restored = ""; }
    return box;
  }

  // ── 카카오톡 안에서 열면 폰의 인터넷 앱으로 넘긴다. 카톡 안에서는 백업이 안 되고 기록도 따로 저장된다 ──
  function isKakao(ua) { return /KAKAOTALK/i.test(ua); }
  function externalUrl(href) { return "kakaotalk://web/openExternal?url=" + encodeURIComponent(href); }

  function kakaoGate() {
    app.textContent = "";
    app.appendChild(el("h1", "텃밭에서 밥상까지"));
    app.appendChild(el("p", "카카오톡 안에서는 기록을 백업할 수 없습니다. 폰의 인터넷 앱으로 열어 주세요.", "notice"));
    app.appendChild(button("인터넷 앱으로 열기", function () { location.href = externalUrl(location.href); }, "wide"));
    app.appendChild(el("p", "단추를 눌러도 열리지 않으면, 카카오톡 화면 모서리의 메뉴(⋮)에서 [다른 브라우저로 열기]를 누르세요."));
  }

  // ── 바탕화면에 설치 ──
  var installPrompt = null; // 브라우저가 설치 창을 띄워 줄 수 있을 때만 있다
  function installGuide(ua) {
    if (/iPhone|iPad|iPod/.test(ua)) return "아이폰: 사파리에서 [공유] 단추를 누르고 [홈 화면에 추가]를 누릅니다.";
    if (/SamsungBrowser/.test(ua)) return "삼성 인터넷: 메뉴(☰)를 누르고 [현재 페이지 추가], [홈 화면]을 차례로 누릅니다.";
    if (/Android/.test(ua)) return "갤럭시 크롬: 오른쪽 위 ⋮ 를 누르고 [홈 화면에 추가] 또는 [앱 설치]를 누릅니다.";
    return "컴퓨터: 주소창 오른쪽의 설치 그림을 누릅니다.";
  }
  function installed() {
    return navigator.standalone === true || !!(window.matchMedia && window.matchMedia("(display-mode: standalone)").matches);
  }
  function installCard() {
    var box = el("div", "", "install"), say = el("div", "", "notice");
    say.hidden = true; say.setAttribute("role", "status");
    if (installed()) return box;
    box.appendChild(button("바탕화면에 앱 설치하기", function () {
      if (installPrompt) {
        var p = installPrompt; installPrompt = null; // 한 번만 쓸 수 있다
        p.prompt();
        return;
      }
      say.textContent = "";
      say.appendChild(el("p", installGuide(navigator.userAgent)));
      say.appendChild(el("p", "이미 설치했다면 앱 목록에서 [텃밭에서 밥상] 아이콘을 찾으세요."));
      say.hidden = false;
    }, "wide gap"));
    box.appendChild(say);
    return box;
  }

  // ── 앱 소개: 처음 한 번만 보이고, 첫 화면 아래 [앱 소개 다시 보기]로 다시 본다 ──
  // 설치한 앱은 인터넷 앱과 따로 한 번 보여 준다
  var introDone = false; // 저장이 안 되는 폰에서도 [앱 시작하기] 뒤에는 넘어가도록
  function introKey(standalone) { return standalone ? "ftt.intro.app" : "ftt.intro"; }
  function introSeen() {
    if (introDone) return true;
    try { return !!localStorage.getItem(introKey(installed())); } catch (e) { return false; }
  }
  function endIntro() {
    introDone = true;
    try { localStorage.setItem(introKey(installed()), "1"); } catch (e) {}
    if (location.hash) location.hash = ""; else { shown = null; render(); }
  }
  function introCard(count, onStart, again) {
    var box = el("div", "", "intro");
    var logo = el("img"); logo.src = "assets/icons/icon-192.png"; logo.alt = "새싹 그림";
    box.appendChild(logo);
    box.appendChild(el("h1", "텃밭에서 밥상까지"));
    box.appendChild(el("p", "작물 심기부터 거두어 먹기까지 알려 드리고, 내 텃밭 일을 기록하는 앱입니다."));
    var ul = el("ul");
    [["지금 심을 작물과 할 일"],
     ["작물별 재배 방법", "(작물 수는 계속 늘려 갈 예정입니다)"],
     ["사진·글·음성으로 남기는 내 기록"],
     ["텃밭 지역 날씨와 농사 주의사항", "(첫 화면에서 내 지역을 고를 수 있습니다)"]
    ].forEach(function (x) {
      var li = el("li", x[0]);
      if (x[1]) li.appendChild(el("small", x[1]));
      ul.appendChild(li);
    });
    box.appendChild(ul);
    box.appendChild(el("p", "무료이며 로그인이 없습니다. 기록은 내 폰에만 저장됩니다."));
    box.appendChild(el("p", "작물과 벌레 사진은 공공누리 제1유형 자료입니다.", "note"));
    box.appendChild(button(again ? "처음으로" : "앱 시작하기", onStart, "wide on"));
    return box;
  }

  // 작물 화면 위쪽: 이 작물만의 오늘 할 일
  function todayBox(c, today) {
    var r = classify([c], today), box = el("div", "", "notice today");
    box.appendChild(el("h2", "지금 해야 할 농사 준비"));
    function say(head, more) {
      var ul = el("ul");
      ul.appendChild(el("li", head));
      if (more) ul.appendChild(el("li", more));
      box.appendChild(ul);
    }
    var now = "오늘(" + label(today) + ")은 ";
    if (r.plant.length) say(now + "심는 때임", "심는 방법은 " + r.plant[0].methods.join(", "));
    else if (r.prep.length) say(now + "밭 준비할 때임", "오는 " + label(r.prep[0].start) + "부터 심기 시작");
    else if (r.next) say(now + "심는 철이 아님", "오는 " + label(r.next.date) + "부터 밭 준비 시작");
    else say("심는 때는 확인 중임");
    if (REGION.zone !== TIMING_ZONE) box.appendChild(tidy(el("p", ZONE_NOTE, "note zone-note")));
    return box;
  }

  function cropButton(item) {
    var b = el("button", item.crop.name);
    b.type = "button";
    if (item.mark) b.appendChild(el("small", item.mark));
    if (item.methods) b.appendChild(el("small", item.methods.map(function (m) { return "(" + m + ")"; }).join(" ")));
    b.onclick = function () { location.hash = item.crop.id; };
    return b;
  }

  // 가나다순으로 한 줄에 3개씩 모두 보인다
  function cropList(items) {
    var box = el("div"), g = el("div", "", "grid three crops");
    items.slice().sort(function (x, y) { return x.crop.name.localeCompare(y.crop.name, "ko"); })
      .forEach(function (i) { g.appendChild(cropButton(i)); });
    box.appendChild(g);
    return box;
  }

  function group(title, items, tag) {
    if (!items.length) return;
    app.appendChild(el(tag || "h2", title));
    var g = el("div", "", "grid");
    items.forEach(function (i) { g.appendChild(cropButton(i)); });
    app.appendChild(g);
  }

  function home() {
    pre = null;
    var t = todayFromAddress();
    var r = classify(crops, t.date);
    var top = el("div", "", "home-head"), logo = el("img", "", "logo");
    logo.src = "assets/icons/icon-192.png"; logo.alt = "새싹 그림";
    top.appendChild(logo);
    top.appendChild(el("h1", "텃밭에서 밥상까지"));
    var where = el("div", "", "where");
    where.appendChild(el("p", regionName(REGION) + " 기준입니다", "region"));
    where.appendChild(button("지역 바꾸기", function () { location.hash = "region"; }, "small"));
    top.appendChild(where);
    if (REGION.zone !== TIMING_ZONE)
      top.appendChild(tidy(el("p", ZONE_NOTE, "notice zone-note")));
    top.appendChild(el("p", (t.test ? "시험 날짜: " : "오늘: ") + t.date.getFullYear() + "년 " + label(t.date), "note"));
    app.appendChild(top);
    // 덩어리마다 연한 바탕색으로 구분한다
    function zone(name) { var z = el("section", "", "block " + name); app.appendChild(z); return z; }
    if (window.FTTWeather) {
      var sky = zone("weather");
      sky.appendChild(el("h2", regionName(REGION) + " 날씨"));
      sky.appendChild(window.FTTWeather.home(REGION.code));
    }
    // 백업 알림은 때가 됐을 때만 보인다
    if (backupDue(lastBackup(), firstDay(), t.date))
      app.appendChild(button("💾 백업할 때가 됐습니다", function () { location.hash = "backup"; }, "wide gap due"));
    var growing = zone("growing");
    var mine = myCrops(t.date, growing);
    // 내 작물은 위에 있으므로 전체 작물에서는 뺀다
    var marks = {};
    r.plant.forEach(function (i) { marks[i.crop.id] = "(지금 심어요)"; });
    r.prep.forEach(function (i) { marks[i.crop.id] = "(밭 준비)"; });
    var choose = zone("choose");
    choose.appendChild(el("h2", "새로 키울 작물 고르기"));
    choose.appendChild(cropList(crops.filter(function (c) { return mine.indexOf(c.id) < 0; })
      .map(function (c) { return { crop: c, mark: marks[c.id] }; })));
    choose.appendChild(el("p", "작물 종류는 점차 늘려 갑니다.", "note"));
    app.appendChild(installCard());
    var tools = zone("tools");
    tools.appendChild(button("기록 백업·가져오기", function () { location.hash = "backup"; }, "wide gap"));
    tools.appendChild(button("앱 소개 다시 보기", function () { location.hash = "intro"; }, "quiet"));
    var about = zone("about");
    about.appendChild(el("p", "Copyright (c) 2026 aerojg. All rights reserved.", "note"));
  }

  // 지역 고르기: 시·도 다음에 시·군. 시·군이 하나뿐인 곳은 바로 정해진다
  function regionScreen(sido) {
    var box = el("div"), title = el("h1", "지역 고르기");
    app.appendChild(title);
    app.appendChild(box);
    bottomBar(app, sido ? function () { location.hash = "region"; } : null);
    function choose(r) { setRegion(r); location.hash = ""; }
    function pickButton(text, on, onclick) {
      var b = button((on ? "✓ " : "") + text, onclick, on ? "on" : "");
      b.setAttribute("aria-pressed", String(on));
      return b;
    }
    json("tools/regions.json").then(function (data) {
      var list = data.regions, inSido = list.filter(function (r) { return r.sido === sido; });
      var g = el("div", "", "grid three crops");
      var byName = function (a, b) { return a.text.localeCompare(b.text, "ko"); };
      var items;
      if (!inSido.length) {
        box.appendChild(el("p", "시·도를 고르세요.", "askq"));
        var count = {};
        list.forEach(function (r) { (count[r.sido] = count[r.sido] || []).push(r); });
        items = Object.keys(count).map(function (s) {
          return { text: sidoName(s), on: s === REGION.sido, go: function () {
            if (count[s].length === 1) choose(count[s][0]);
            else location.hash = "region/" + encodeURIComponent(s);
          } };
        });
      } else {
        box.appendChild(el("p", sidoName(sido) + "의 시·군을 고르세요.", "askq"));
        items = inSido.map(function (r) {
          return { text: r.name, on: r.sido === REGION.sido && r.name === REGION.name, go: function () { choose(r); } };
        });
      }
      items.sort(byName).forEach(function (i) { g.appendChild(pickButton(i.text, i.on, i.go)); });
      box.appendChild(g);
    }).catch(function () {
      box.appendChild(el("p", "지역 목록을 불러오지 못했습니다. 인터넷을 확인한 뒤 다시 눌러 주세요.", "notice"));
    });
  }

  // M 기록 백업. 아래 [처음으로]는 스크롤해도 보인다
  function backupScreen() {
    app.appendChild(el("h1", "기록 백업·가져오기"));
    app.appendChild(backupCard(todayFromAddress().date));
    var bar = el("nav", "", "bottombar");
    bar.appendChild(button("처음으로", function () { location.hash = ""; }));
    app.appendChild(bar);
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

  // 재배 정보 안의 접는 칸: 단계 줄과 같은 한 줄(▼▲). 줄 전체가 단추다
  function lineFold(title, fill) {
    var row = el("div", "", "row item"), line = el("div", "", "line"), body = el("div", "", "itembody");
    var mark = el("span", "▼", "mark");
    mark.setAttribute("aria-hidden", "true");
    var b = button("", function () {
      if (!body.firstChild) fill(body);
      body.hidden = !body.hidden;
      row.classList.toggle("open", !body.hidden);
      mark.textContent = body.hidden ? "▼" : "▲";
      b.setAttribute("aria-expanded", String(!body.hidden));
    }, "line");
    b.setAttribute("aria-expanded", "false");
    body.hidden = true;
    b.appendChild(el("span", title, "what")); b.appendChild(mark);
    line.appendChild(b); row.appendChild(line); row.appendChild(body);
    return row;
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

  // rows: 재배 정보 화면에서는 접는 칸을 한 줄로 그린다(글 쓰기의 [안내 보기]는 예전 모양)
  function block(parent, c, x, method, rows) {
    if (x.only && x.only !== method) return;
    if (x.type === "p") parent.appendChild(el("p", x.text));
    else if (x.type === "list") {
      var ul = el("ul");
      x.items.forEach(function (t) { ul.appendChild(el("li", t)); });
      parent.appendChild(ul);
    } else if (x.type === "img") parent.appendChild(figure(x));
    else if (x.type === "links") x.links.forEach(function (l) { parent.appendChild(link(l[0], l[1])); });
    else if (x.type === "fold") parent.appendChild((rows ? lineFold : fold)(x.title, function (body) {
      x.blocks.forEach(function (y) { block(body, c, y, method, rows); });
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
      card.appendChild((rows ? lineFold : fold)("등록 약제", function (body) { drugList(body, c, pest); }));
      parent.appendChild(card);
    });
    else if (x.type === "recipes") {
      parent.appendChild(el("h3", "레시피 더 보기"));
      c.recipes.forEach(function (r) {
        parent.appendChild(rows ? lineFold(r.name, function (body) { fillRecipe(body, c, r); }) : recipeFold(c, r));
      });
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

  // 펼쳐 둔 단계는 모종·씨앗을 바꿔도 그대로 둔다
  var openSteps = {};
  function stepFold(key, title, fill) {
    var row = el("div", "", "row step"), line = el("div", "", "line"), body = el("div", "", "stepbody");
    var b = button("", function () { openSteps[key] = !openSteps[key]; draw(); }, "line");
    var mark = el("span", "", "mark");
    b.appendChild(el("span", title, "what")); b.appendChild(mark);
    function draw() {
      var open = !!openSteps[key];
      if (open && !body.firstChild) fill(body);
      body.hidden = !open;
      row.classList.toggle("open", open);
      mark.textContent = open ? "▲" : "▼";
      b.setAttribute("aria-expanded", String(open));
    }
    line.appendChild(b); row.appendChild(line); row.appendChild(body); draw();
    return row;
  }

  // 화면 아래에 고정한 이동 단추. 스크롤해도 보인다
  function bottomBar(parent, back) {
    var bar = el("nav", "", "bottombar");
    if (back) bar.appendChild(button("이전으로", back));
    bar.appendChild(button("처음으로", function () { location.hash = ""; }));
    parent.appendChild(bar);
  }

  // 모종·씨앗 고르기
  function methodGroup(c, method, redraw) {
    var how = el("div", "", "group");
    how.appendChild(el("h3", "심는 방법"));
    var pick = el("div", "", "grid");
    c.methods.forEach(function (m) {
      var on = m.key === method;
      var b = el("button", (on ? "✓ " : "") + m.label.replace(/(으로|로) 시작$/, ""), on ? "on" : "");
      b.type = "button"; b.setAttribute("aria-pressed", String(on));
      b.onclick = function () {
        try { localStorage.setItem("ftt.method." + c.id, m.key); } catch (e) {}
        redraw(m.key);
      };
      pick.appendChild(b);
    });
    how.appendChild(pick);
    return how;
  }

  // B 작물 화면. 키우기 전에는 [기록 시작하기]를 눌러야 상황을 고르는 칸이 열린다
  function cropScreen(c, method, keepOpen, keepChange) {
    method = method || savedMethod(c);
    function panel(kind, node) {
      var box = el("section", "", "block " + kind);
      if (node) box.appendChild(node);
      app.appendChild(box);
      return box;
    }
    var head = el("div", "", "home-head crop-head");
    head.appendChild(el("h1", c.name));
    panel("b-name", head);
    panel("b-photo", coverBox(c));
    var soon = todayBox(c, todayFromAddress().date);
    app.appendChild(soon);

    var open = !!keepOpen;
    var startBtn = button("", function () { open = !open; show(); }, "wide gap on start");
    var mine = el("section", "", "zone farm");
    function redraw(key) {
      var y = window.scrollY, was = planted.changing();
      app.textContent = ""; cropScreen(c, key, open, was); window.scrollTo(0, y);
    }
    var how = methodGroup(c, method, redraw);
    var planted = plantBox(c, method);
    planted.setMethod = function (key) {
      try { localStorage.setItem("ftt.method." + c.id, key); } catch (e) {}
      redraw(key);
    };
    mine.appendChild(planted);
    var mineBtn = button("", function () { go("#" + c.id + "/notes"); }, "wide gap my-records");
    var started = false;
    var infoBtn = button("📖 재배 정보 참고하기", function () { infoAt = 0; go("#" + c.id + "/info"); }, "info-sub");
    var mineSec = null, startSec = null, infoSec = null;
    function showMine(on) { mineBtn.hidden = !on; if (mineSec) mineSec.hidden = !on; }
    function show() {
      startBtn.hidden = started;
      startBtn.textContent = open ? "기록 시작하기 접기 ▲" : "기록 시작하기 ▼";
      startBtn.setAttribute("aria-expanded", String(open));
      mine.hidden = !started && !open;
      // 시작 전: 오늘 안내 아래에 심는 방법과 단계. 기록 중: 안내를 빼고 재배 정보를 맨 아래에
      if (!started && how.parentNode !== mine) mine.insertBefore(how, planted);
      if (started && how.parentNode === mine) mine.removeChild(how);
      soon.hidden = started;
      if (startSec) startSec.classList.toggle("plain", started);
      if (infoSec) {
        infoSec.hidden = !started;
        (started ? infoSec : soon).appendChild(infoBtn);
      }
    }
    planted.onpaint = function () {
      var store = loadSeasons(c), notes = loadNotes(c.id);
      started = !store || !!currentSeason(store);
      if (started) open = true; // 방금 마치거나 취소해도 안내 말이 보이게 열어 둔다
      show();
      mineBtn.textContent = "📒 영농기록 모두 보기";
      var has = started || !notes || notes.list.length > 0 || pastSeasons(store).length > 0;
      showMine(has && !started);   // 기록 중에는 ④ 아래의 [영농기록 모두 보기]를 쓴다
      if (!has && !started) photoList(c.id).then(function (found) { if (found.length && !started) showMine(true); },
        function () { if (!started) showMine(true); });
    };
    startSec = panel("b-start", startBtn);
    startSec.appendChild(mine);
    mineSec = panel("b-mine", mineBtn);
    infoSec = panel("b-info");
    bottomBar(app);
    planted.onpaint();
    if (keepChange) planted.openChange();
  }

  // R 재배 정보. 모양은 R 차례에 다듬는다
  var infoAt = 0;
  function infoScreen(c, method) {
    var title = el("h1", "", "rec-title");
    title.appendChild(el("span", c.name, "crop-box"));
    title.appendChild(document.createTextNode(" "));
    title.appendChild(el("span", "재배 정보", "rec-word"));
    view.appendChild(title);
    if (c.methods.length > 1) view.appendChild(methodGroup(c, method, function () {
      infoAt = window.scrollY; shown = null; render();
    }));
    var groups = photoGroups(c, method);
    var steps = el("div", "", "card rows");
    steps.appendChild(el("h3", "경작 시기 및 단계"));
    view.appendChild(steps);
    c.sections.forEach(function (s) {
      steps.appendChild(stepFold(c.id + s.title.charAt(0), s.title, function (body) {
        s.blocks.forEach(function (x) { block(body, c, x, method, true); });
      }));
    });
    // 그림·사진 단추와 안내 글은 한 덩어리. '기록 추가하기'는 재배 중에만 있으므로 그때만 알려 준다
    var extra = el("div", "", "card rows");
    if (groups.length) extra.appendChild(button("단계별 그림·사진 모아 보기", function () { go("#" + c.id + "/photos"); }, "wide gap"));
    if (currentSeason(loadSeasons(c))) extra.appendChild(el("p", "안내와 내 밭이 다르면\n'기록 추가하기'에 적어 두세요.", "note differq"));
    if (extra.firstChild) view.appendChild(extra);
    var from = el("div", "", "card rows");
    from.appendChild(stepFold(c.id + ":src", "출처와 확인 날짜", function (body) {
      body.appendChild(el("p", "확인한 날: " + c.checked));
      c.sources.forEach(function (l) { body.appendChild(link(l[0], l[1])); });
    }));
    view.appendChild(from);
    bottomBar(view, function () { close(c.id); });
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
    else if (location.hash.split("/")[1] === "info") infoAt = window.scrollY;
    history.pushState({ ftt: true, from: location.hash.split("/")[1] || "", home: !location.hash.slice(1) }, "", hash);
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

  // 단계별 그림·사진. 앞 단계에 나온 것은 다시 싣지 않는다
  function galleryScreen(c, method) {
    var title = el("h1", "", "rec-title");
    title.appendChild(el("span", c.name, "crop-box"));
    title.appendChild(document.createTextNode(" "));
    title.appendChild(el("span", "그림·사진", "rec-word"));
    view.appendChild(title);
    var seen = {};
    photoGroups(c, method).forEach(function (g) {
      var list = g.list.filter(function (x) { var fresh = !seen[x.src]; seen[x.src] = true; return fresh; });
      if (!list.length) return;
      var card = el("div", "", "card rows gallery");
      card.appendChild(el("h3", g.title));
      list.forEach(function (x) { card.appendChild(figure(x)); });
      view.appendChild(card);
    });
    bottomBar(view, function () { close(c.id); });
  }

  function render() {
    var part = location.hash.slice(1).split("/");
    var c = crops.filter(function (x) { return x.id === part[0]; })[0];
    var over = !!c && ["info", "photos", "photo", "notes", "note", "write", "photoadd", "voiceadd"].indexOf(part[1]) >= 0;
    var backup = !c && part[0] === "backup";
    var intro = part[0] === "intro" || (!part[0] && !introSeen());
    var region = !c && part[0] === "region";
    var key = c ? c.id : backup ? "backup" : region ? "region" : intro ? "intro" : "";

    if (stopVoice) { stopVoice(); stopVoice = null; }
    dropUrls();
    // 작물 화면은 한 번 만든 것을 그대로 두어, 펼친 칸과 읽던 자리가 남게 한다
    if (!c || shown !== key) {
      app.textContent = "";
      if (c) cropScreen(c); else if (backup) backupScreen();
      else if (region) regionScreen(decodeURIComponent(part[1] || ""));
      else if (intro) app.appendChild(introCard(crops.length, endIntro, introSeen()));
      else home();
      shown = key; readingAt = 0;
      if (!over) window.scrollTo(0, 0);
    } else if (c && !over && !view.hidden) {
      var planted = app.querySelector(".plant");
      if (planted) planted.refresh();
    }
    view.textContent = "";
    app.hidden = over; view.hidden = !over;
    if (over) {
      var method = savedMethod(c);
      if (part[1] === "info") infoScreen(c, method);
      else if (part[1] === "notes") notesScreen(c);
      else if (part[1] === "note") noteScreen(c, decodeURIComponent(part[2] || ""));
      else if (part[1] === "photoadd") photoAddScreen(c);
      else if (part[1] === "voiceadd") voiceAddScreen(c);
      else if (part[1] === "write") writeScreen(c, decodeURIComponent(part[2] || ""));
      else galleryScreen(c, method);
      window.scrollTo(0, part[1] === "info" ? infoAt : 0);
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
    }).then(function (list) {
      // 수확 안내는 작물 화면 ⑤에 확인해 둔 내용만 모은 것. 못 읽어도 앱은 그대로 연다.
      return json(base + "data/harvest.json").catch(function () { return {}; }).then(function (all) {
        list.forEach(function (c) {
          var h = all[c.id] || {};
          if (h.days) c.harvestDays = h.days;
          c.harvestSince = h.since;
          c.harvestReady = h.ready;
          c.harvestNote = h.note;
        });
        return list;
      });
    }).then(function (list) {
      // 작물 파일 뒤에 더하는 출처. 못 읽어도 앱은 그대로 연다.
      return json(base + "data/sources.json").catch(function () { return {}; }).then(function (more) {
        list.forEach(function (c) { c.sources = c.sources.concat(more[c.id] || []); });
        return list;
      });
    });
  }

  window.FTT = { tidy: tidy, classify: classify, load: load, photoGroups: photoGroups, plantStatus: plantStatus, addNote: addNote, emptyNotes: emptyNotes, photoName: photoName, guessStep: guessStep, stepMarks: stepMarks, pastSeasons: pastSeasons, setOutcome: setOutcome, emptySeasons: emptySeasons, startSeason: startSeason, currentSeason: currentSeason, setStage: setStage, stageOf: stageOf, clearStage: clearStage, stageLine: stageLine, loadSeasons: loadSeasons, loadPlant: loadPlant, ensureSeason: ensureSeason, shrink: shrink, photoDb: photoDb, coverBox: coverBox, coverList: coverList, backupData: backupData, journalData: journalData, makeBackup: makeBackup, backupDue: backupDue, crc32: crc32, readBackup: readBackup, mergeBackup: mergeBackup, applyMerge: applyMerge, isKakao: isKakao, externalUrl: externalUrl, installGuide: installGuide, introCard: introCard, introKey: introKey, todayBox: todayBox, cropList: cropList };
  app = document.getElementById("app");
  if (app && isKakao(navigator.userAgent)) {
    kakaoGate();
    location.href = externalUrl(location.href);
  } else if (app) {
    window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); installPrompt = e; });
    window.addEventListener("appinstalled", function () {
      var card = document.querySelector(".install"); if (card) card.textContent = "";
    });
    // 설치와 인터넷이 끊겼을 때를 위한 것. 시험 화면에는 #app 이 없어 켜지 않는다.
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(function () {});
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
