/* Интерфейс: вкладки, таблица устройств, инспектор, экспорт и импорт. */
(function () {
  "use strict";

  var S = window.S;
  var App = window.App = {};
  var currentTab = "plan";
  var toastHost = null;

  function esc(s) { return S.esc(s); }
  function $(id) { return document.getElementById(id); }

  /* ─────────────────────────────── уведомления */
  App.toast = function (msg, kind) {
    if (!toastHost) toastHost = $("toasts");
    var t = document.createElement("div");
    t.className = "toast" + (kind ? " " + kind : "");
    t.textContent = msg;
    toastHost.appendChild(t);
    setTimeout(function () {
      t.style.opacity = "0";
      t.style.transition = "opacity .3s";
      setTimeout(function () { t.remove(); }, 320);
    }, 3600);
  };

  /* ─────────────────────────────── вкладки */
  App.tab = function (name) {
    currentTab = name;
    document.querySelectorAll(".tab").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-tab") === name);
    });
    document.querySelectorAll(".pane").forEach(function (p) {
      p.classList.toggle("hidden", p.id !== "pane-" + name);
    });
    refresh();
  };

  document.querySelectorAll(".tab").forEach(function (b) {
    b.addEventListener("click", function () { App.tab(b.getAttribute("data-tab")); });
  });

  /* ─────────────────────────────── обновление вида */
  function chip() {
    var al = S.alarm();
    var el = $("state-chip");
    if (al.length) {
      el.textContent = "авария: " + al.length + " датч.";
      el.classList.add("bad");
    } else {
      el.textContent = "система в норме";
      el.classList.remove("bad");
    }
  }

  function refresh() {
    chip();
    if (currentTab === "plan" || currentTab === "devices" || currentTab === "scen") {
      window.Plan.redraw();
      window.Plan.renderRooms($("room-list"));
    }
    if (currentTab === "devices") window.Devices.render();
    if (currentTab === "net") window.Net.render();
    if (currentTab === "scen") window.Scen.renderScen($("scen-grid"));
    if (currentTab === "budget") window.Scen.renderBudget($("budget-host"));
    if (currentTab === "log") window.Scen.renderLog($("log-host"));
  }
  S.on(function () { refresh(); });

  /* ─────────────────────────────── таблица устройств */
  var Devices = window.Devices = {};

  function statePill(d) {
    var c = d.cfg;
    if (c.leak === 1) return '<span class="pill alert">протечка</span>';
    if (c.alarm === 1) return '<span class="pill alert">тревога</span>';
    if (c.motion === 1) return '<span class="pill alert">движение</span>';
    if (d.type === "lamp") return c.on ? '<span class="pill on">' + c.level + " %</span>" : '<span class="pill off">выкл</span>';
    if (d.type === "lock") return c.locked ? '<span class="pill on">заперт</span>' : '<span class="pill off">открыт</span>';
    if (d.type === "valve") return c.closed ? '<span class="pill alert">закрыт</span>' : '<span class="pill off">открыт</span>';
    if (d.type === "thermo") return '<span class="pill on">' + c.target + " °C</span>";
    if ("on" in c) return c.on ? '<span class="pill on">вкл</span>' : '<span class="pill off">выкл</span>';
    return '<span class="pill off">—</span>';
  }

  function addr(d) {
    var c = d.cfg;
    if (c.ip) return '<span class="mono">' + esc(c.ip) + "</span>";
    if (c.ieee) return '<span class="mono">' + esc(c.ieee) + "</span>";
    return '<span class="muted">—</span>';
  }

  Devices.filtered = function () {
    var q = ($("dev-search").value || "").toLowerCase().trim();
    var room = $("dev-room").value, type = $("dev-type").value, net = $("dev-net").value;
    return S.devices.filter(function (d) {
      if (room && d.room !== +room) return false;
      if (type && d.type !== type) return false;
      if (net === "ip" && !S.isIp(d)) return false;
      if (net === "zigbee" && !d.cfg.ieee) return false;
      if (q) {
        var hay = (d.name + " " + d.model + " " + d.proto + " " + (d.cfg.ip || "") + " " +
          (d.cfg.ieee || "") + " " + (S.room(d.room) || {}).name).toLowerCase();
        if (hay.indexOf(q) < 0) return false;
      }
      return true;
    });
  };

  Devices.render = function () {
    var list = Devices.filtered();
    $("dev-count").textContent = "найдено: " + list.length + " из " + S.devices.length;
    var rows = list.map(function (d) {
      var r = S.room(d.room) || { name: "—", num: "" };
      return '<tr data-dev="' + d.id + '">' +
        '<td><span class="code" style="background:' + S.catColor(d.cat) + '">' + esc(d.code) + "</span></td>" +
        "<td><b>" + esc(d.name) + "</b><br><span class='muted' style='font-size:11.5px'>" +
        esc(d.model) + "</span></td>" +
        "<td>" + r.num + " · " + esc(r.name) + "</td>" +
        "<td>" + esc(d.proto) + "</td>" +
        "<td>" + addr(d) + "</td>" +
        '<td class="mono">' + (d.cfg.vlan ? d.cfg.vlan : "—") + "</td>" +
        "<td>" + statePill(d) + "</td></tr>";
    }).join("");
    $("dev-table").innerHTML = "<table><thead><tr><th></th><th>Устройство</th><th>Помещение</th>" +
      "<th>Интерфейс</th><th>Адрес</th><th>VLAN</th><th>Состояние</th></tr></thead><tbody>" +
      rows + "</tbody></table>";
    $("dev-table").querySelectorAll("[data-dev]").forEach(function (tr) {
      tr.addEventListener("click", function () { App.select(tr.getAttribute("data-dev")); });
    });
  };

  function fillFilters() {
    var rooms = S.house.rooms.slice().sort(function (a, b) { return a.num - b.num; });
    $("dev-room").innerHTML = '<option value="">Все помещения</option>' + rooms.map(function (r) {
      return '<option value="' + r.num + '">' + r.num + " · " + esc(r.name) + "</option>";
    }).join("");
    var types = {};
    S.devices.forEach(function (d) { types[d.type] = S.house.types[d.type]; });
    $("dev-type").innerHTML = '<option value="">Все типы</option>' +
      Object.keys(types).sort().map(function (k) {
        return '<option value="' + k + '">' + esc(types[k].name) + "</option>";
      }).join("");
  }

  ["dev-search", "dev-room", "dev-type", "dev-net"].forEach(function (id) {
    var el = $(id);
    el.addEventListener(id === "dev-search" ? "input" : "change", function () { Devices.render(); });
  });

  App.showRoom = function (num) {
    App.tab("devices");
    $("dev-room").value = String(num);
    Devices.render();
    var r = S.room(num);
    if (r) App.toast("Помещение " + r.num + " · " + r.name + ": " + S.roomDevices(num).length + " устройств");
  };

  /* ─────────────────────────────── инспектор */
  function fieldHtml(f, val) {
    var id = "f_" + f.k;
    var input;
    if (f.t === "bool") {
      input = '<input type="checkbox" data-f="' + f.k + '" id="' + id + '"' + (val ? " checked" : "") + ">";
    } else if (f.t === "sel") {
      input = '<select data-f="' + f.k + '" id="' + id + '">' + f.opts.map(function (o) {
        return "<option" + (String(o) === String(val) ? " selected" : "") + ">" + esc(o) + "</option>";
      }).join("") + "</select>";
    } else if (f.t === "range") {
      input = '<span style="display:flex;gap:6px;align-items:center">' +
        '<input type="range" data-f="' + f.k + '" id="' + id + '" min="' + f.min + '" max="' + f.max +
        '" step="' + (f.step || 1) + '" value="' + val + '" style="flex:1">' +
        '<b style="min-width:44px;text-align:right;font-size:12.5px">' + val + (f.unit || "") + "</b></span>";
    } else if (f.t === "num") {
      input = '<input type="number" data-f="' + f.k + '" id="' + id + '" value="' + val +
        '" step="' + (f.step || 1) + '"' + (f.min !== undefined ? ' min="' + f.min + '"' : "") +
        (f.max !== undefined ? ' max="' + f.max + '"' : "") + ">";
    } else {
      input = '<input type="text" data-f="' + f.k + '" id="' + id + '" value="' + esc(val) + '">';
    }
    var label = esc(f.label) + (f.unit && f.t !== "range" && f.t !== "num" ? ", " + f.unit : "");
    return '<div class="field"><label for="' + id + '">' + label + "</label>" + input + "</div>";
  }

  App.select = function (id) {
    var d = S.dev(id);
    if (!d) return;
    S.selected = id;
    var r = S.room(d.room) || { num: "", name: "" };
    $("i-code").textContent = d.code;
    $("i-code").style.background = S.catColor(d.cat);
    $("i-title").textContent = d.name;
    $("i-sub").textContent = d.model + " · " + d.proto + " · пом. " + r.num + " (" + r.name + ")";

    var groups = S.fields(d);
    var html = groups.map(function (g) {
      return '<div class="grp"><h4>' + esc(g[0]) + "</h4>" +
        g[1].map(function (f) {
          var v = d.cfg[f.k];
          return fieldHtml(f, v === undefined ? "" : v);
        }).join("") + "</div>";
    }).join("");
    html += '<p class="muted" style="font-size:11.5px;margin:4px 0 0">ID: ' + esc(d.id) +
      " · категория: " + esc(d.cat) + " · помещение: " + r.num + "</p>";

    var sib = d.grp ? S.devices.filter(function (x) { return x.grp === d.grp; }) : [d];
    if (sib.length > 1) {
      html = '<div class="grp"><h4>На этом значке схемы — ' + sib.length + " шт.</h4>" +
        '<div class="sibs">' + sib.map(function (x, i) {
          return '<button class="sib' + (x.id === d.id ? " on" : "") + '" data-sib="' + esc(x.id) +
            '">' + (i + 1) + "</button>";
        }).join("") + "</div></div>" + html;
    }

    $("i-body").innerHTML = html;
    $("i-body").querySelectorAll("[data-sib]").forEach(function (b) {
      b.addEventListener("click", function () { App.select(b.getAttribute("data-sib")); });
    });
    $("inspector").classList.remove("hidden");

    $("i-body").querySelectorAll("[data-f]").forEach(function (el) {
      var key = el.getAttribute("data-f");
      var handler = function () {
        var v = el.type === "checkbox" ? (el.checked ? 1 : 0)
          : el.type === "number" || el.type === "range" ? (+el.value || 0) : el.value;
        var patch = {};
        patch[key] = v;
        S.patch(id, patch);
        if (el.type === "range") {
          var unit = "";
          S.fields(d).forEach(function (g) {
            g[1].forEach(function (f) { if (f.k === key && f.unit) unit = f.unit; });
          });
          el.parentNode.querySelector("b").textContent = el.value + unit;
        }
      };
      el.addEventListener(el.type === "range" ? "input" : "change", handler);
    });

    if (currentTab === "plan") window.Plan.redraw();
  };

  $("i-close").addEventListener("click", function () {
    $("inspector").classList.add("hidden");
    S.selected = null;
    window.Plan.redraw();
  });
  $("i-apply").addEventListener("click", function () {
    var d = S.dev(S.selected);
    if (d) {
      App.toast("Настройки сохранены: " + d.name, "ok");
      S.log_("ok", "Изменены настройки: " + d.name, d.id);
    }
    $("inspector").classList.add("hidden");
    S.selected = null;
    S.emit("apply");
  });
  $("i-default").addEventListener("click", function () {
    var d = S.dev(S.selected);
    if (!d) return;
    S.resetDevice(d.id);
    S.log_("info", "Устройство возвращено к проекту: " + d.name, d.id);
    App.select(d.id);
    App.toast("Значения по проекту восстановлены");
  });

  /* ─────────────────────────────── быстрые события */
  var EVENTS = [
    ["leak", "Протечка в санузле", "danger"],
    ["gas", "Газ на кухне", "danger"],
    ["fire", "Дым в котельной", "danger"],
    ["motion", "Движение в коридоре", ""],
    ["guard", "Поставить на охрану", ""],
    ["away", "Ушли из дому", ""],
    ["morning", "Утро", ""],
    ["cinema", "Кино", ""],
    ["voice", "Голос: свет на кухне", ""],
    ["normal", "Сбросить аварии", ""]
  ];

  function renderEvents() {
    $("event-btns").innerHTML = EVENTS.map(function (e) {
      return '<button data-ev="' + e[0] + '" class="' + e[2] + '">' + esc(e[1]) + "</button>";
    }).join("");
    $("event-btns").querySelectorAll("[data-ev]").forEach(function (b) {
      b.addEventListener("click", function () {
        var msg = window.Scen.run(b.getAttribute("data-ev"));
        App.toast(msg || "Готово", b.classList.contains("danger") ? "bad" : "ok");
      });
    });
  }

  /* ─────────────────────────────── экспорт / импорт */
  $("btn-export").addEventListener("click", function () {
    var data = { v: 1, saved: new Date().toISOString(), devices: {}, cfg: S.cfg, scen: S.scen };
    S.devices.forEach(function (d) { data.devices[d.id] = d.cfg; });
    var blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "smart-home-config.json";
    a.click();
    URL.revokeObjectURL(a.href);
    S.log_("ok", "Конфигурация выгружена в файл");
    App.toast("Файл с настройками скачан");
  });

  $("btn-import").addEventListener("click", function () { $("file-in").click(); });
  $("file-in").addEventListener("change", function (e) {
    var f = e.target.files[0];
    if (!f) return;
    var fr = new FileReader();
    fr.onload = function () {
      try {
        var data = JSON.parse(fr.result);
        if (!data || !data.devices) throw new Error("нет данных");
        var n = 0;
        S.devices.forEach(function (d) {
          var c = data.devices[d.id];
          if (!c) return;
          for (var k in c) if (k in d.cfg) d.cfg[k] = c[k];
          n++;
        });
        if (data.cfg) ["provider", "vlans", "wifi", "vpn"].forEach(function (k) {
          if (data.cfg[k]) S.cfg[k] = data.cfg[k];
        });
        if (data.scen) S.scen = data.scen;
        S.log_("ok", "Загружена конфигурация из файла: " + n + " устройств");
        S.emit("import");
        App.toast("Конфигурация загружена");
      } catch (err) {
        App.toast("Не удалось прочитать файл: " + err.message, "bad");
      }
    };
    fr.readAsText(f);
    e.target.value = "";
  });

  $("btn-reset").addEventListener("click", function () {
    if (!confirm("Вернуть все устройства, сеть и сценарии к проекту?")) return;
    S.reset();
    App.toast("Всё как в проекте");
  });

  $("log-clear").addEventListener("click", function () {
    S.log = [];
    S.emit("log");
    window.Scen.renderLog($("log-host"));
  });

  document.querySelectorAll("[data-zoom]").forEach(function (b) {
    b.addEventListener("click", function () {
      var k = b.getAttribute("data-zoom");
      if (k === "in") window.Plan.zoom(0.7);
      else if (k === "out") window.Plan.zoom(1.4);
      else window.Plan.fit();
    });
  });

  $("ping-run").addEventListener("click", function () { window.Net.runPing(); });

  ["i-close", "i-apply"].forEach(function (id) { $(id).setAttribute("type", "button"); });

  /* ─────────────────────────────── легенда значков */
  function renderLegend() {
    var used = {}, order = [];
    S.devices.forEach(function (d) {
      if (!used[d.type]) { used[d.type] = 0; order.push(d.type); }
      used[d.type]++;
    });
    order.sort(function (a, b) {
      var ca = S.house.types[a].cat, cb = S.house.types[b].cat;
      return ca === cb ? used[b] - used[a] : ca < cb ? -1 : 1;
    });
    $("legend").innerHTML = order.map(function (k) {
      var t = S.house.types[k];
      return '<span title="' + esc(t.model) + '"><b style="background:' + S.catColor(t.cat) + '">' +
        esc(t.code) + "</b>" + esc(t.name) + ' <span class="muted">' + used[k] + "</span></span>";
    }).join("");
  }

  /* ─────────────────────────────── старт */
  window.Plan.mount($("plan-host"));
  fillFilters();
  renderLegend();
  renderEvents();
  var restored = S.load();
  S.log_(restored ? "info" : "ok",
    restored ? "Загружены сохранённые настройки (localStorage)"
      : "Дом как в проекте: " + S.devices.length + " устройств, " + S.cfg.vlans.length +
        " VLAN, " + S.scen.length + " сценариев");
  refresh();
  App.tab("plan");
})();
