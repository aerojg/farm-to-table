// Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
// 날씨: GitHub의 weather(충주)·weather-all(그 밖의 지역) 가지에 올라온 기상청 예보를 보여 준다.
(function () {
  "use strict";
  var URL_ = "https://raw.githubusercontent.com/aerojg/farm-to-table/weather/weather.json";
  var ALL = "https://raw.githubusercontent.com/aerojg/farm-to-table/weather-all/w/"; // 충주 밖의 지역
  var SAVE = "ftt.weather";
  function source(code) { // 고른 지역이 없으면 충주
    return code ? { url: ALL + encodeURIComponent(code) + ".json", save: SAVE + "." + code } : { url: URL_, save: SAVE };
  }
  var STALE = 36 * 3600000; // 받은 지 이보다 오래되면 예보를 숨긴다
  var FROST_MONTHS = [3, 4, 5, 9, 10, 11];
  var COLD_MONTHS = [12, 1, 2];
  var WEEK = "일월화수목금토";

  var RULES = [
    { name: "서리·저온", tip: "부직포나 비닐로 덮을 준비를 하세요.",
      hit: function (d) { return d.min <= 0 && FROST_MONTHS.indexOf(+d.date.slice(5, 7)) >= 0; } },
    { name: "한파", tip: "겨울 작물(마늘·양파·쪽파)의 짚이나 비닐 덮개를 살피세요.",
      hit: function (d) { return d.min <= -12 && COLD_MONTHS.indexOf(+d.date.slice(5, 7)) >= 0; } },
    { name: "더위", tip: "낮 12~17시에는 밭일을 쉬세요.", hit: function (d) { return d.max >= 33; } },
    { name: "많은 비", tip: "물 빠질 고랑을 살피세요.", hit: function (d) { return d.rain3 >= 60 || d.rain12 >= 110; } },
    { name: "강한 바람", tip: "지지대와 덮개를 살피세요.", hit: function (d) { return d.wind >= 14; } }
  ];

  function iso(d) {
    function two(n) { return (n < 10 ? "0" : "") + n; }
    return d.getFullYear() + "-" + two(d.getMonth() + 1) + "-" + two(d.getDate());
  }
  function date(s) { var p = s.split("-"); return new Date(p[0], p[1] - 1, +p[2]); }
  function label(s) { var d = date(s); return (d.getMonth() + 1) + "월 " + d.getDate() + "일(" + WEEK[d.getDay()] + ")"; }
  function when(s) { // "2026-12-26 00:06"
    var t = String(s || "").split(" ");
    return t.length === 2 ? label(t[0]) + " " + t[1] : "알 수 없음";
  }

  // 보여 줄 날짜와 주의를 고른다. 오래된 자료면 stale
  function read(data, now) {
    var got = data && data.updated ? new Date(data.updated.replace(" ", "T") + "+09:00") : null;
    var days = data && data.days ? data.days.filter(function (d) { return d.date >= iso(now); }) : [];
    var stale = !got || now - got > STALE || !days.length;
    var alerts = stale ? [] : RULES.map(function (r) {
      return { name: r.name, tip: r.tip, dates: days.filter(r.hit).map(function (d) { return d.date; }) };
    }).filter(function (a) { return a.dates.length; });
    return { days: stale ? [] : days, alerts: alerts, stale: stale };
  }

  function el(tag, text, cls) {
    var e = document.createElement(tag);
    if (text) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }

  function line(d) {
    var parts = [];
    if (d.sky) parts.push(d.sky);
    if (d.min !== undefined) parts.push("최저 " + d.min + "℃");
    if (d.max !== undefined) parts.push("최고 " + d.max + "℃");
    if (d.pop !== undefined) parts.push("비 올 확률 " + d.pop + "%");
    return parts.join(" · ");
  }

  function tidy(e) { return window.FTT ? window.FTT.tidy(e) : e; }

  function footer(box, data) {
    box.appendChild(el("p", "자료: 기상청 (" + when(data.updated) + "에 받음)", "note"));
    box.appendChild(el("p", "산간은 더 낮을 수 있고, 먼 날의 예보는 바뀔 수 있습니다.", "note"));
  }

  // 특보 연결은 접지 않고 늘 보인다
  function alertLink(box) {
    var p = el("p", "", "note center"), a = el("a", "특보는 기상청에서 확인하세요");
    a.href = "https://www.weather.go.kr"; a.target = "_blank"; a.rel = "noopener";
    p.appendChild(a); box.appendChild(p);
  }

  function missing(box, data) {
    var n = el("div", "", "notice");
    n.appendChild(el("strong", "날씨를 받지 못했습니다."));
    if (data && data.updated) n.appendChild(el("p", "마지막으로 받은 시각: " + when(data.updated)));
    box.appendChild(n);
  }

  function alertList(box, alerts) {
    var card = el("div", "", "card warn");
    box.appendChild(card);
    box = card;
    box.appendChild(el("h3", "이번 주 영농 기상"));
    if (!alerts.length) {
      box.appendChild(tidy(el("p", "서리·한파·더위·많은 비·강한 바람 주의에 해당하는 날은 없습니다.", "zone-note")));
      return;
    }
    alerts.forEach(function (a) {
      var n = el("div", "", "notice");
      n.appendChild(el("strong", a.name + ": " + a.dates.map(label).join(", ")));
      n.appendChild(tidy(el("p", a.tip, "zone-note")));
      box.appendChild(n);
    });
  }

  function dayCard(d, now) {
    var card = el("div", "", "card sky");
    var today = d.date === iso(now); // 오늘만 밑줄 제목
    card.appendChild(el(today ? "h3" : "strong", (today ? "오늘 " : "") + label(d.date)));
    card.appendChild(el("p", line(d), "mark-line"));
    return card;
  }

  // 첫 화면: 오늘 날씨와 주의는 늘 보이고, 주간 예보는 접어 둔다
  function fillHome(box, data, now) {
    var r = read(data, now);
    box.textContent = "";
    if (r.stale) { missing(box, data); return; }
    box.appendChild(dayCard(r.days[0], now));
    alertList(box, r.alerts);
    var week = el("div"), b = el("button", "주간 예보 펴기 ▼");
    week.hidden = true; b.type = "button"; b.setAttribute("aria-expanded", "false");
    r.days.slice(1).forEach(function (d) { week.appendChild(dayCard(d, now)); });
    week.appendChild(el("p", "많은 비와 강한 바람 주의는 가까운 며칠만 알립니다.", "note"));
    b.onclick = function () {
      week.hidden = !week.hidden;
      b.textContent = week.hidden ? "주간 예보 펴기 ▼" : "주간 예보 접기 ▲";
      b.setAttribute("aria-expanded", String(!week.hidden));
    };
    footer(week, data);
    box.appendChild(b); box.appendChild(week);
    alertLink(box);
  }

  var memo = {};
  function saved(key) { try { return JSON.parse(localStorage.getItem(key)); } catch (e) { return null; } }
  function load(code) {
    var from = source(code), had = memo[from.url];
    if (had && Date.now() - had.at < 600000) return Promise.resolve(had.data);
    return fetch(from.url, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error("weather");
      return r.json();
    }).then(function (data) {
      memo[from.url] = { data: data, at: Date.now() };
      try { localStorage.setItem(from.save, JSON.stringify(data)); } catch (e) {}
      return data;
    }).catch(function () { return saved(from.save); });
  }

  function into(code, fill) {
    var box = el("div");
    box.appendChild(el("p", "날씨를 불러오는 중입니다.", "note"));
    load(code).then(function (data) { fill(box, data, new Date()); });
    return box;
  }

  window.FTTWeather = {
    read: read, fillHome: fillHome,
    source: source,
    home: function (code) { return into(code, fillHome); }
  };
})();
