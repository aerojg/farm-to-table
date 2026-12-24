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
    app.appendChild(figure(c.photo));
    var groups = photoGroups(c, method);
    if (groups.length) app.appendChild(button("사진 모아보기", function () { go("#" + c.id + "/photos"); }, "wide"));
    c.sections.forEach(function (s) {
      var g = groups.filter(function (x) { return x.title === s.title; })[0];
      var head = el("div", "", "stephead");
      head.appendChild(el("h2", s.title));
      if (g) head.appendChild(button("사진 " + g.list.length + "장", function () {
        go("#" + c.id + "/photo/" + encodeURIComponent(g.step) + "/0");
      }, "small"));
      app.appendChild(head);
      s.blocks.forEach(function (x) { block(app, c, x, method); });
    });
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
    history.pushState({ ftt: true }, "", hash);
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
    var over = !!c && (part[1] === "photos" || part[1] === "photo");
    var key = c ? c.id : "";

    // 작물 화면은 한 번 만든 것을 그대로 두어, 펼친 칸과 읽던 자리가 남게 한다
    if (!c || shown !== key) {
      app.textContent = "";
      if (c) cropScreen(c); else home();
      shown = key; readingAt = 0;
      if (!over) window.scrollTo(0, 0);
    }
    view.textContent = "";
    app.hidden = over; view.hidden = !over;
    if (over) {
      var method = savedMethod(c);
      if (part[1] === "photo") {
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

  window.FTT = { classify: classify, load: load, photoGroups: photoGroups };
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
