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
    group("지금 심어요", r.plant);
    group("지금 밭을 준비해요", r.prep);
    group("그 밖의 작물", r.other);
  }

  function cropScreen(c) {
    var back = el("button", "← 처음으로");
    back.type = "button";
    back.onclick = function () { location.hash = ""; };
    app.appendChild(back);
    app.appendChild(el("h1", c.name));
    app.appendChild(el("p", "작물 화면은 다음 구간에서 만듭니다.", "notice"));
  }

  function render() {
    app.textContent = "";
    var id = location.hash.slice(1);
    var c = crops.filter(function (x) { return x.id === id; })[0];
    if (c) cropScreen(c); else home();
    window.scrollTo(0, 0);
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

  window.FTT = { classify: classify, load: load };
  app = document.getElementById("app");
  if (app) {
    load("").then(function (list) {
      crops = list;
      window.addEventListener("hashchange", render);
      render();
    }).catch(function () {
      app.textContent = "자료를 불러오지 못했습니다. 화면을 새로 고쳐 주세요.";
    });
  }
})();
