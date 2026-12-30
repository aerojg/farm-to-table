// Copyright (c) 2026 aerojg. All rights reserved. See LICENSE.
// 인터넷이 되면 늘 새 것을 받고, 끊겼을 때만 저장해 둔 것을 보여 준다.
var CACHE = "ftt-v75";
var CORE = [
  "./",
  "index.html",
  "css/style.css",
  "js/app.js",
  "js/weather.js",
  "manifest.webmanifest",
  "data/crops.json",
  "data/harvest.json",
  "data/sources.json",
  "tools/regions.json",
  "data/lettuce.json",
  "data/crown-daisy.json",
  "data/chicory.json",
  "data/kale.json",
  "data/chard.json",
  "data/potato.json",
  "data/pea.json",
  "data/carrot.json",
  "data/green-onion.json",
  "data/chive.json",
  "data/pepper.json", "data/tomato.json", "data/eggplant.json", "data/cucumber.json", "data/pumpkin.json", "data/ginger.json", "data/corn.json", "data/kidney-bean.json", "data/perilla-leaf.json", "data/perilla.json", "data/sesame.json", "data/sweet-potato.json", "data/watermelon.json", "data/oriental-melon.json", "data/seoritae.json", "data/kimchi-cabbage.json", "data/radish.json", "data/mustard.json", "data/scallion.json", "data/garlic.json", "data/onion.json",
  "assets/drawings/planting-pepper.svg", "assets/drawings/planting-tomato.svg", "assets/drawings/planting-eggplant.svg", "assets/drawings/planting-cucumber.svg", "assets/drawings/planting-pumpkin.svg", "assets/drawings/planting-ginger.svg", "assets/drawings/planting-corn.svg", "assets/drawings/planting-kidney-bean.svg", "assets/drawings/planting-perilla-leaf.svg", "assets/drawings/planting-perilla.svg", "assets/drawings/planting-sesame.svg", "assets/drawings/planting-sweet-potato.svg", "assets/drawings/planting-watermelon.svg", "assets/drawings/planting-oriental-melon.svg", "assets/drawings/planting-hole.svg", "assets/drawings/planting-seoritae.svg", "assets/drawings/planting-kimchi-cabbage.svg", "assets/drawings/planting-radish.svg", "assets/drawings/planting-mustard.svg", "assets/drawings/planting-scallion.svg", "assets/drawings/planting-garlic.svg", "assets/drawings/planting-onion.svg", "assets/drawings/planting-green-onion.svg", "assets/drawings/planting-carrot.svg", "assets/drawings/planting-chard.svg", "assets/drawings/planting-chicory.svg", "assets/drawings/planting-chive.svg", "assets/drawings/planting-crown-daisy.svg", "assets/drawings/planting-pea.svg", "assets/drawings/planting-kale.svg",
  "assets/icons/icon-192.png",
  "assets/drawings/bed-leaf.svg",
  "assets/drawings/harvest-lettuce.svg",
  "assets/drawings/planting-lettuce.svg",
  "assets/photos/lettuce-basket.jpg",
  "assets/photos/lettuce-red.jpg",
  "assets/photos/crown-daisy.jpg",
  "assets/photos/chicory.jpg",
  "assets/photos/kale.jpg",
  "assets/photos/chard.jpg",
  "assets/drawings/planting-potato.svg",
  "assets/photos/potato.jpg",
  "assets/photos/potato-ladybird.jpg",
  "assets/photos/carrot.jpg",
  "assets/photos/green-onion.jpg"
];

self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener("activate", function (e) {
  e.waitUntil(self.clients.claim());
});

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  e.respondWith(fetch(req.url, { cache: "no-cache" }).then(function (res) {
    if (res.ok) {
      var copy = res.clone();
      e.waitUntil(caches.open(CACHE).then(function (c) { return c.put(req, copy); }));
    }
    return res;
  }).catch(function () {
    return caches.match(req, { ignoreSearch: true }).then(function (hit) { return hit || Response.error(); });
  }));
});
