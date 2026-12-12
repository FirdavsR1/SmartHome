/* План этажа: SVG из данных плана (те же стены, двери, окна и точки устройств,
   что в отчёте), масштабирование, выбор устройства. */
(function () {
  "use strict";

  var BASE = { x: -700, y: -2300, w: 21000, h: 18200 };
  var view = { x: BASE.x, y: BASE.y, w: BASE.w, h: BASE.h };
  var host = null;

  function esc(s) { return window.S.esc(s); }
  function n(v) { return Math.round(v); }

  /* ─────────────────────────────── геометрия */
  function roomsSvg() {
    return window.S.house.rooms.map(function (r) {
      var pts = r.poly.map(function (p) { return n(p[0]) + "," + n(p[1]); }).join(" ");
      return '<polygon class="room" data-room="' + r.num + '" points="' + pts +
        '" fill="' + r.fill + '"/>';
    }).join("");
  }

  function labelsSvg() {
    return window.S.house.rooms.map(function (r) {
      return '<text x="' + r.label[0] + '" y="' + (r.label[1] - 120) + '" text-anchor="middle" ' +
        'font-family="Segoe UI, Arial, sans-serif" font-size="' + r.lfs + '" font-weight="600" ' +
        'fill="#4f5a6c" stroke="#ffffff" stroke-width="' + Math.round(r.lfs * 0.42) +
        '" paint-order="stroke" pointer-events="none">' +
        '<tspan x="' + r.label[0] + '">' + r.num + ' · ' + esc(r.name) + '</tspan>' +
        '<tspan x="' + r.label[0] + '" dy="' + Math.round(r.lfs * 1.15) + '" font-size="' +
        Math.round(r.lfs * 0.82) + '" font-weight="400" fill="#7b8695" stroke-width="' +
        Math.round(r.lfs * 0.36) + '">' + esc(r.area) + '</tspan></text>';
    }).join("");
  }

  function wallsSvg() {
    return window.S.house.walls.map(function (w) {
      var o = w[0], c = w[1], a = w[2], b = w[3], t = w[4];
      if (o === "v") return '<rect x="' + n(c - t / 2) + '" y="' + n(a) + '" width="' + t +
        '" height="' + n(b - a) + '" fill="#333a46"/>';
      return '<rect x="' + n(a) + '" y="' + n(c - t / 2) + '" width="' + n(b - a) + '" height="' + t +
        '" fill="#333a46"/>';
    }).join("");
  }

  function windowsSvg() {
    return window.S.house.windows.map(function (w) {
      var o = w[0], a = w[1], b = w[2], c = w[3], t = w[4];
      if (o === "h") {
        return '<rect x="' + n(a) + '" y="' + n(c - t / 2) + '" width="' + n(b - a) + '" height="' + t +
          '" fill="#cfe0f0" stroke="#7896b9" stroke-width="26"/>' +
          '<line x1="' + n(a) + '" y1="' + n(c) + '" x2="' + n(b) + '" y2="' + n(c) +
          '" stroke="#7896b9" stroke-width="20"/>';
      }
      return '<rect x="' + n(c - t / 2) + '" y="' + n(a) + '" width="' + t + '" height="' + n(b - a) +
        '" fill="#cfe0f0" stroke="#7896b9" stroke-width="26"/>' +
        '<line x1="' + n(c) + '" y1="' + n(a) + '" x2="' + n(c) + '" y2="' + n(b) +
        '" stroke="#7896b9" stroke-width="20"/>';
    }).join("");
  }

  function doorsSvg() {
    return window.S.house.doors.map(function (d) {
      var o = d[0], s = d[1], c = d[2], w = d[3], hinge = d[4], dir = d[5], fill = d[6];
      var t = 200, out = '<g class="door">';
      if (o === "h") {
        // проём
        out += '<rect x="' + n(s) + '" y="' + n(c - t / 2) + '" width="' + n(w) + '" height="' + t +
          '" fill="#ffffff"/>';
        // полотно и дуга
        var hx = hinge ? s + w : s;
        out += '<line x1="' + n(hx) + '" y1="' + n(c) + '" x2="' + n(hx) + '" y2="' + n(c + dir * w) +
          '" stroke="#7d8493" stroke-width="34"/>';
        out += '<path d="M ' + n(hx) + ' ' + n(c + dir * w) + ' A ' + n(w) + ' ' + n(w) + ' 0 0 ' +
          (hinge ? 1 : 0) + ' ' + n(hinge ? s : s + w) + ' ' + n(c) +
          '" fill="none" stroke="#c3c9d4" stroke-width="22"/>';
      } else {
        out += '<rect x="' + n(c - t / 2) + '" y="' + n(s) + '" width="' + t + '" height="' + n(w) +
          '" fill="#ffffff"/>';
        var hy = hinge ? s + w : s;
        out += '<line x1="' + n(c) + '" y1="' + n(hy) + '" x2="' + n(c + dir * w) + '" y2="' + n(hy) +
          '" stroke="#7d8493" stroke-width="34"/>';
        out += '<path d="M ' + n(c + dir * w) + ' ' + n(hy) + ' A ' + n(w) + ' ' + n(w) + ' 0 0 ' +
          (hinge ? 0 : 1) + ' ' + n(c) + ' ' + n(hinge ? s : s + w) +
          '" fill="none" stroke="#c3c9d4" stroke-width="22"/>';
      }
      return out + "</g>";
    }).join("");
  }

  function furnitureSvg() {
    return window.S.house.furniture.map(function (f) {
      var k = f[0];
      if (k === "rect") {
        return '<rect x="' + n(f[1]) + '" y="' + n(f[2]) + '" width="' + n(f[3] - f[1]) +
          '" height="' + n(f[4] - f[2]) + '" fill="#f1eee7" stroke="#d3cec1" stroke-width="14"/>';
      }
      if (k === "ellipse") {
        return '<ellipse cx="' + n(f[1]) + '" cy="' + n(f[2]) + '" rx="' + n(f[3]) + '" ry="' + n(f[4]) +
          '" fill="#f1eee7" stroke="#d3cec1" stroke-width="14"/>';
      }
      return '<line x1="' + n(f[1]) + '" y1="' + n(f[2]) + '" x2="' + n(f[3]) + '" y2="' + n(f[4]) +
        '" stroke="#d3cec1" stroke-width="14"/>';
    }).join("");
  }

  function terraceSvg() {
    var H = window.S.house;
    var out = "";
    H.terrace.forEach(function (l) {
      out += '<line x1="' + n(l[0][0]) + '" y1="' + n(l[0][1]) + '" x2="' + n(l[1][0]) + '" y2="' +
        n(l[1][1]) + '" stroke="#b8ae9c" stroke-width="40" stroke-dasharray="160 120"/>';
    });
    var g = H.gate;
    out += '<line x1="' + n(g[0]) + '" y1="' + n(g[2]) + '" x2="' + n(g[1]) + '" y2="' + n(g[2]) +
      '" stroke="#8a90a0" stroke-width="60" stroke-dasharray="220 90"/>';
    return out;
  }

  function devicesSvg() {
    var S = window.S;
    return S.devices.map(function (d) {
      var c = d.cfg, cls = "dev";
      var color = S.catColor(d.cat);
      var on = S.isOn(d);
      if (on === false) cls += " off";
      if (c.leak === 1 || c.alarm === 1) cls += " alarm";
      else if (on === true && (d.type === "lamp" || d.type === "switch")) cls += " live";
      if (S.selected === d.id) cls += " selected";
      var ring = "";
      if (S.selected === d.id) ring += '<circle r="500" fill="none" stroke="#2f6feb" stroke-width="90" stroke-dasharray="150 120"/>';
      if (c.leak === 1 || c.alarm === 1) ring = '<circle class="ring" r="540" fill="none" stroke="#c0392b" stroke-width="70"/>';
      else if (d.type === "lamp" && on) ring = '<circle r="470" fill="#e3a008" opacity="0.18"/>';
      return '<g class="' + cls + '" data-dev="' + d.id + '" transform="translate(' + n(d.x) + ',' + n(d.y) + ')">' +
        ring +
        '<circle r="272" fill="' + color + '" stroke="#ffffff" stroke-width="38"/>' +
        '<text y="92" text-anchor="middle" font-size="228" font-weight="700" fill="#fff" font-family="Segoe UI, Arial, sans-serif">' +
        esc(d.code) + "</text>" +
        '<title>' + esc(d.name) + " — " + esc(d.model) + "</title></g>";
    }).join("");
  }

  function svgMarkup() {
    return '<svg id="plan" viewBox="' + n(view.x) + " " + n(view.y) + " " + n(view.w) + " " +
      n(view.h) + '" preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg">' +
      '<rect x="-4000" y="-4000" width="40000" height="40000" fill="#ffffff"/>' +
      '<g class="world">' + roomsSvg() + furnitureSvg() + terraceSvg() +
      wallsSvg() + windowsSvg() + doorsSvg() + devicesSvg() + labelsSvg() + "</g></svg>";
  }

  /* ─────────────────────────────── масштаб и сдвиг */
  function svgEl() { return host && host.querySelector("svg"); }

  function toSvg(evt) {
    var el = svgEl();
    var r = el.getBoundingClientRect();
    var k = Math.min(r.width / view.w, r.height / view.h);
    var ox = (r.width - view.w * k) / 2, oy = (r.height - view.h * k) / 2;
    return {
      x: view.x + (evt.clientX - r.left - ox) / k,
      y: view.y + (evt.clientY - r.top - oy) / k,
      k: k
    };
  }

  function apply() {
    var el = svgEl();
    if (el) el.setAttribute("viewBox", n(view.x) + " " + n(view.y) + " " + n(view.w) + " " + n(view.h));
  }

  function zoom(factor, pt) {
    var p = pt || { x: view.x + view.w / 2, y: view.y + view.h / 2 };
    var w = Math.max(BASE.w * 0.12, Math.min(BASE.w * 2.2, view.w * factor));
    var f = w / view.w;
    view.x = p.x - (p.x - view.x) * f;
    view.y = p.y - (p.y - view.y) * f;
    view.w = w;
    view.h = view.h * f;
    apply();
  }
  function zoomRoom(num) {
    var r = window.S.room(num);
    if (!r) return;
    var cx = (r.box[0] + r.box[2]) / 2, cy = (r.box[1] + r.box[3]) / 2;
    var w = Math.max(r.box[2] - r.box[0], r.box[3] - r.box[1]) * 2.2;
    var k = view.h / view.w;
    view = { x: cx - w / 2, y: cy - (w * k) / 2, w: w, h: w * k };
    apply();
  }

  function fit() { view = { x: BASE.x, y: BASE.y, w: BASE.w, h: BASE.h }; apply(); }

  function bind() {
    var el = svgEl();
    var drag = null;

    el.addEventListener("click", function (e) {
      var g = e.target.closest("[data-dev]");
      if (g) { window.App.select(g.getAttribute("data-dev")); return; }
      var room = e.target.closest("[data-room]");
      if (room) zoomRoom(+room.getAttribute("data-room"));
    });

    el.addEventListener("wheel", function (e) {
      e.preventDefault();
      zoom(e.deltaY < 0 ? 0.86 : 1.16, toSvg(e));
    }, { passive: false });

    el.addEventListener("pointerdown", function (e) {
      if (e.button !== 0) return;
      drag = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, k: toSvg(e).k };
      el.setPointerCapture(e.pointerId);
    });
    el.addEventListener("pointermove", function (e) {
      if (!drag) return;
      view.x = drag.vx - (e.clientX - drag.x) / drag.k;
      view.y = drag.vy - (e.clientY - drag.y) / drag.k;
      apply();
    });
    el.addEventListener("pointerup", function (e) {
      drag = null;
      try { el.releasePointerCapture(e.pointerId); } catch (err) { }
    });
    el.addEventListener("pointerleave", function () { drag = null; });
  }

  function render() {
    if (!host) return;
    host.innerHTML = svgMarkup();
    bind();
  }

  function mount(el) { host = el; render(); }
  function redraw() { if (host) { host.innerHTML = svgMarkup(); bind(); } }

  /* ─────────────────────────────── список помещений */
  function renderRooms(box) {
    if (!box) return;
    var S = window.S;
    var html = S.house.rooms.map(function (r) {
      var devs = S.roomDevices(r.num);
      var lit = devs.filter(function (d) { return d.type === "lamp" && d.cfg.on; }).length;
      return '<div class="room-row" data-room="' + r.num + '">' +
        '<span class="num">' + r.num + "</span>" +
        '<span class="nm">' + esc(r.name) + "</span>" +
        '<span class="ar">' + esc(r.area) + "</span>" +
        '<span class="dot' + (lit ? " on" : "") + '" title="свет включён: ' + lit + '"></span>' +
        "</div>";
    }).join("");
    box.innerHTML = html;
    box.querySelectorAll("[data-room]").forEach(function (el) {
      el.addEventListener("click", function () { zoomRoom(+el.getAttribute("data-room")); });
    });
  }

  window.Plan = { mount: mount, render: render, redraw: redraw, renderRooms: renderRooms,
    zoom: zoom, fit: fit, BASE: BASE };
})();
