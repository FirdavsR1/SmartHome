/* Сценарии, смета и журнал. */
(function () {
  "use strict";

  var S;
  function esc(s) { return window.S.esc(s); }

  /* ─────────────────────────────── помощники */
  function lampIn(rooms, patch) {
    S.devices.forEach(function (d) {
      if (d.type === "lamp" && rooms.indexOf(d.room) >= 0) {
        for (var k in patch) d.cfg[k] = patch[k];
      }
    });
  }
  function allLamps(patch) {
    S.devices.forEach(function (d) {
      if (d.type === "lamp") for (var k in patch) d.cfg[k] = patch[k];
    });
  }
  function typeAll(type, patch) {
    S.devices.forEach(function (d) {
      if (d.type === type) for (var k in patch) d.cfg[k] = patch[k];
    });
  }
  function thermos(target) {
    S.devices.forEach(function (d) {
      if (d.type === "thermo") d.cfg.target = target;
    });
  }
  function speak(text) {
    var mics = S.devices.filter(function (d) { return d.type === "mic"; });
    if (mics.length) S.log_("info", "Голос: " + text, mics[0].id);
  }

  var RUN = {
    leak: function () {
      typeAll("water", { leak: 1 });
      typeAll("valve", { closed: 1 });
      lampIn([5, 6, 8, 10], { on: 1, level: 100 });
      S.log_("alarm", "Протечка: вода обнаружена, приводы кранов закрыты, сирена включена");
      speak("Внимание: протечка, вода перекрыта");
      return "Краны закрыты, свет в мокрых зонах включён, уведомление отправлено";
    },
    gas: function () {
      S.devices.forEach(function (d) { if (d.type === "gas") d.cfg.alarm = 1; });
      typeAll("valve", { closed: 1 });
      typeAll("kitchen", { on: 1, speed: 3 });
      lampIn([8, 11], { on: 1, level: 100 });
      S.log_("alarm", "Газ: тревога датчика, отсечка на вводе, вытяжка на 3 скорости");
      speak("Внимание: утечка газа, газ перекрыт");
      return "Газ перекрыт, вытяжка включена, сирена и звонок на телефон";
    },
    fire: function () {
      S.devices.forEach(function (d) { if (d.type === "gas" && d.room === 8) d.cfg.alarm = 1; });
      allLamps({ on: 1, level: 100 });
      typeAll("lock", { locked: 0 });
      S.log_("alarm", "Пожар: дым в котельной, свет во всех комнатах, замки открыты");
      speak("Внимание: пожарная тревога, покиньте дом");
      return "Свет 100 % везде, замки открыты, сирена, уведомление";
    },
    guard: function () {
      typeAll("sensor", { armed: 1, motion: 0 });
      typeAll("camera", { on: 1, record: 1, detect: 1 });
      thermos(16);
      allLamps({ on: 0 });
      S.log_("ok", "Охрана включена: датчики на охране, камеры пишут, отопление 16 °C");
      return "Дом на охране: движение и открытие под контролем";
    },
    motion: function () {
      var s = S.devices.filter(function (d) { return d.type === "sensor" && d.room === 4; })[0];
      if (s) s.cfg.motion = 1;
      lampIn([4, 12], { on: 1, level: 15 });
      S.log_("info", "Движение в коридоре: свет 15 % (ночной режим)");
      return "Свет в коридоре и гостиной включён на 15 %";
    },
    morning: function () {
      lampIn([1, 2, 3], { on: 1, level: 40 });
      thermos(22);
      typeAll("kitchen", { on: 0 });
      S.devices.forEach(function (d) { if (d.type === "socket" && d.room === 11) d.cfg.on = 1; });
      S.log_("ok", "Утро: свет в спальнях 40 %, отопление 22 °C, кофеварка включена");
      speak("Доброе утро. Отопление 22, кофе готовится");
      return "Спальни 40 %, 22 °C, кофеварка на кухне";
    },
    cinema: function () {
      lampIn([12], { on: 1, level: 15 });
      S.devices.forEach(function (d) {
        if ((d.type === "tv" && d.room === 12) || d.type === "soundbar") d.cfg.on = 1;
      });
      S.log_("info", "Кино: свет 15 %, телевизор и саундбар включены по HDMI-CEC");
      return "Свет 15 %, ТВ и саундбар включены";
    },
    game: function () {
      lampIn([12], { on: 1, level: 20 });
      typeAll("pc", { on: 1 });
      typeAll("console", { on: 1 });
      S.log_("info", "Игра: свет 20 %, ПК и консоль включены, режим «не беспокоить»");
      return "Свет 20 %, ПК и консоль включены";
    },
    silence: function () {
      typeAll("mic", { volume: 20 });
      lampIn([12, 4], { on: 1, level: 5 });
      S.log_("info", "Тишина: ответы шёпотом, уведомления только тревоги");
      return "Громкость 20 %, уведомления только тревожные";
    },
    voice: function () {
      lampIn([11], { on: 1, level: 50 });
      S.log_("ok", "Голос: «свет на кухне 50 %» — выполнено за 0,4 с");
      speak("Свет на кухне пятьдесят процентов");
      return "Кухня: свет 50 %";
    },
    away: function () {
      allLamps({ on: 0 });
      thermos(16);
      typeAll("camera", { on: 1, record: 1 });
      typeAll("sensor", { armed: 1 });
      S.log_("ok", "Отпуск: свет по расписанию, отопление 16 °C, камеры пишут все события");
      return "Режим отпуска: имитация присутствия, 16 °C";
    }
  };

  function normal() {
    typeAll("water", { leak: 0 });
    typeAll("gas", { alarm: 0 });
    typeAll("sensor", { motion: 0, armed: 0 });
    allLamps({ on: 0, level: 100 });
    typeAll("valve", { closed: 0 });
    typeAll("kitchen", { on: 0, speed: 2 });
    S.log_("ok", "Все аварии сброшены, дом вернулся в обычный режим");
    return "Аварии сброшены";
  }

  function run(id) {
    S = window.S;
    if (id === "normal") {
      var m0 = normal();
      window.S.emit("scen");
      return m0;
    }
    var sc = S.scen.filter(function (x) { return x.id === id; })[0];
    if (!sc) return "";
    if (!sc.on) {
      S.log_("warn", "Сценарий «" + sc.name + "» выключен — запуск пропущен");
      window.S.emit("scen");
      return "Сценарий выключен";
    }
    var msg = RUN[id] ? RUN[id]() : "";
    window.S.emit("scen");
    return msg;
  }

  /* ─────────────────────────────── карточки сценариев */
  function renderScen(box) {
    S = window.S;
    box.innerHTML = S.scen.map(function (sc) {
      return '<div class="scen' + (sc.on ? "" : " off") + '">' +
        '<div class="scen-top"><span class="tag ' + esc(sc.cat) + '">' + esc(sc.cat) + "</span>" +
        "<b>" + esc(sc.name) + "</b>" +
        '<label class="switch"><input type="checkbox" data-toggle="' + sc.id + '"' +
        (sc.on ? " checked" : "") + "><span></span></label></div>" +
        "<p><b>Когда:</b> " + esc(sc.when) + "</p>" +
        "<ul>" + sc.then.map(function (t) { return "<li>" + esc(t) + "</li>"; }).join("") + "</ul>" +
        '<div class="scen-actions"><button class="btn ghost" data-run="' + sc.id +
        '">Запустить</button><button class="btn ghost" data-show="' + sc.id + '">Что изменится</button></div>' +
        "</div>";
    }).join("");

    box.querySelectorAll("[data-toggle]").forEach(function (el) {
      el.addEventListener("change", function () {
        var sc = S.scen.filter(function (x) { return x.id === el.getAttribute("data-toggle"); })[0];
        sc.on = el.checked ? 1 : 0;
        S.log_("info", "Сценарий «" + sc.name + "» " + (sc.on ? "включён" : "выключен"));
        S.emit("scen");
      });
    });
    box.querySelectorAll("[data-show]").forEach(function (el) {
      el.addEventListener("click", function () {
        var sc = S.scen.filter(function (x) { return x.id === el.getAttribute("data-show"); })[0];
        window.App.toast(sc.name + ": " + sc.then.join("; "));
      });
    });
    box.querySelectorAll("[data-run]").forEach(function (el) {
      el.addEventListener("click", function () {
        var id = el.getAttribute("data-run");
        var m = run(id);
        window.App.toast(m || "Готово", "ok");
      });
    });
  }

  /* ─────────────────────────────── смета */
  function renderBudget(box) {
    S = window.S;
    var H = S.house, T = H.budget_total, P = S.cfg.provider, V = S.cfg.vpn;
    var sum = H.budget.reduce(function (a, r) { return a + r[1]; }, 0);
    var month = P.price + (V.on ? V.price : 0) + T.claude + 300;

    box.innerHTML = '<div class="bud-grid">' +
      '<div class="card"><h3>Оборудование по разделам</h3><table><thead><tr>' +
      "<th>Раздел</th><th>Что входит</th><th style=\"text-align:right\">Сумма</th></tr></thead><tbody>" +
      H.budget.map(function (r) {
        return "<tr><td><b>" + esc(r[0]) + "</b></td><td class='muted'>" + esc(r[2]) + "</td>" +
          '<td style="text-align:right" class="mono">' + r[1].toLocaleString("ru-RU") + "</td></tr>";
      }).join("") +
      '<tr><td colspan="2"><b>Система умного дома</b></td>' +
      '<td style="text-align:right" class="mono"><b>' + sum.toLocaleString("ru-RU") + "</b></td></tr>" +
      "</tbody></table>" +
      '<p class="muted" style="font-size:12px;margin:10px 0 0">Цены — розничные ориентиры на декабрь 2026 г. ' +
      "Состав и количество устройств — по плану 1 этажа и схеме сети (" + S.devices.length +
      " устройств в симуляторе).</p></div>" +

      '<div class="card"><h3>Итоги проекта</h3>' +
      '<div class="bud-total"><span>Система умного дома</span><b class="mono">' + T.system.toLocaleString("ru-RU") + " ₽</b></div>" +
      '<div class="bud-total"><span>Оконечная техника</span><b class="mono">' + T.end.toLocaleString("ru-RU") + " ₽</b></div>" +
      '<div class="bud-total"><span>Монтаж и настройка</span><b class="mono">' + T.works.toLocaleString("ru-RU") + " ₽</b></div>" +
      '<div class="bud-total all"><span><b>Всего</b></span><b class="mono">' + T.all.toLocaleString("ru-RU") + " ₽</b></div>" +
      '<h3 style="margin-top:16px">Каждый месяц</h3>' +
      '<div class="bud-total"><span>Интернет (' + esc(P.name) + ", " + esc(P.tariff) + ")</span><b>" + P.price + " ₽</b></div>" +
      '<div class="bud-total"><span>VPN (' + esc(V.provider) + (V.on ? "" : ", выключен") + ")</span><b>" + (V.on ? V.price : 0) + " ₽</b></div>" +
      '<div class="bud-total"><span>Claude Max (агент)</span><b>' + T.claude + " ₽</b></div>" +
      '<div class="bud-total"><span>Резервный 4G-канал</span><b>300 ₽</b></div>' +
      '<div class="bud-total all"><span><b>Эксплуатация</b></span><b>' + month.toLocaleString("ru-RU") + " ₽/мес</b></div>" +
      '<h3 style="margin-top:16px">Окупаемость</h3>' +
      '<div class="kpis">' +
      '<div class="kpi"><b>15–20 %</b><span>газа за сезон — отопление по комнатам</span></div>' +
      '<div class="kpi"><b>8–12 %</b><span>света и воды — датчики и сценарии</span></div>' +
      "</div></div></div>";
  }

  /* ─────────────────────────────── журнал */
  function renderLog(box) {
    S = window.S;
    if (!S.log.length) {
      box.innerHTML = '<div style="color:#6f8099">Пока пусто. Нажмите что-нибудь на плане или запустите сценарий.</div>';
      return;
    }
    box.innerHTML = S.log.map(function (e) {
      var d = e.dev && S.byId[e.dev] ? S.byId[e.dev].name : "";
      return "<div><time>" + esc(e.t) + '</time><span class="lv ' + e.level + '">' + e.level +
        '</span><span class="msg">' + esc(e.msg) + (d ? ' <span class="dev">· ' + esc(d) + "</span>" : "") +
        "</span></div>";
    }).join("");
  }

  function render() {
    renderScen(document.getElementById("scen-grid"));
    renderBudget(document.getElementById("budget-host"));
    renderLog(document.getElementById("log-host"));
  }

  window.Scen = { render: render, run: run, renderScen: renderScen,
    renderBudget: renderBudget, renderLog: renderLog };
})();
