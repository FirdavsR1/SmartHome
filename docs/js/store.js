/* Состояние дома: устройства, сеть, сценарии, журнал.
   Всё, что меняется, лежит в S и сохраняется в localStorage. */
(function () {
  "use strict";

  var KEY = "smarthome.v1";
  var H = window.HOUSE;

  function clone(o) { return JSON.parse(JSON.stringify(o)); }

  var S = window.S = {
    house: H,
    devices: clone(H.devices),
    byId: {},
    cfg: {
      provider: clone(H.provider),
      vlans: clone(H.vlans),
      wifi: clone(H.wifi),
      vpn: clone(H.vpn)
    },
    scen: clone(H.scenarios),
    log: [],
    selected: null,
    online: true
  };

  var defaults = {};
  H.devices.forEach(function (d) { defaults[d.id] = clone(d.cfg); });
  S.defaults = defaults;

  function index() {
    S.byId = {};
    S.devices.forEach(function (d) { S.byId[d.id] = d; });
  }
  index();

  /* ───────────────────────────── журнал */
  var LEVELS = ["info", "ok", "warn", "alarm"];
  S.log_ = function (level, msg, devId) {
    var t = new Date();
    S.log.unshift({
      t: ("0" + t.getHours()).slice(-2) + ":" + ("0" + t.getMinutes()).slice(-2) +
         ":" + ("0" + t.getSeconds()).slice(-2),
      level: LEVELS.indexOf(level) < 0 ? "info" : level,
      msg: msg, dev: devId || null
    });
    if (S.log.length > 400) S.log.pop();
    emit("log");
  };

  /* ───────────────────────────── подписки */
  var subs = [];
  function on(fn) { subs.push(fn); }
  function emit(reason) {
    subs.forEach(function (f) { try { f(reason); } catch (e) { console && console.error(e); } });
    if (reason !== "log") saveSoon();
  }
  S.on = on;
  S.emit = emit;

  /* ───────────────────────────── сохранение */
  var t = null;
  function saveSoon() {
    clearTimeout(t);
    t = setTimeout(save, 400);
  }
  function save() {
    var data = { v: 1, devices: {}, cfg: S.cfg, scen: S.scen };
    S.devices.forEach(function (d) {
      var base = defaults[d.id], c = {}, diff = false;
      for (var k in d.cfg) {
        c[k] = d.cfg[k];
        if (JSON.stringify(base[k]) !== JSON.stringify(d.cfg[k])) diff = true;
      }
      if (diff) data.devices[d.id] = c;
    });
    try { localStorage.setItem(KEY, JSON.stringify(data)); } catch (e) { /* приватный режим */ }
  }
  function load() {
    var raw = null;
    try { raw = localStorage.getItem(KEY); } catch (e) { }
    if (!raw) return false;
    var data;
    try { data = JSON.parse(raw); } catch (e) { return false; }
    if (!data || data.v !== 1) return false;
    S.devices.forEach(function (d) {
      var c = data.devices && data.devices[d.id];
      if (c) for (var k in c) d.cfg[k] = c[k];
    });
    if (data.cfg) {
      ["provider", "vlans", "wifi", "vpn"].forEach(function (k) {
        if (data.cfg[k]) S.cfg[k] = data.cfg[k];
      });
    }
    if (data.scen) S.scen = data.scen;
    return true;
  }
  function reset() {
    S.devices.forEach(function (d) { d.cfg = clone(defaults[d.id]); });
    S.cfg.provider = clone(H.provider);
    S.cfg.vlans = clone(H.vlans);
    S.cfg.wifi = clone(H.wifi);
    S.cfg.vpn = clone(H.vpn);
    S.scen = clone(H.scenarios);
    S.log = [];
    try { localStorage.removeItem(KEY); } catch (e) { }
    emit("reset");
  }
  S.load = load; S.save = save; S.reset = reset;

  /* ───────────────────────────── хелперы */
  S.dev = function (id) { return S.byId[id]; };
  S.patch = function (id, patch) {
    var d = S.byId[id];
    if (!d) return;
    for (var k in patch) d.cfg[k] = patch[k];
    emit("device:" + id);
  };
  S.deviceDefault = function (id) { return defaults[id]; };
  S.resetDevice = function (id) {
    S.byId[id].cfg = clone(defaults[id]);
    emit("device:" + id);
  };
  S.room = function (n) {
    for (var i = 0; i < H.rooms.length; i++) if (H.rooms[i].num === n) return H.rooms[i];
    return null;
  };
  S.roomDevices = function (n) {
    return S.devices.filter(function (d) { return d.room === n; });
  };
  S.catColor = function (c) { return H.colors[c] || "#607080"; };
  S.byCat = function (type) {
    return S.devices.filter(function (d) { return d.type === type; });
  };
  S.isOn = function (d) {
    var c = d.cfg;
    if ("on" in c) return !!c.on;
    if ("locked" in c) return !!c.locked;
    if ("closed" in c) return !!c.closed;
    return null;
  };
  S.alarm = function () {
    return S.devices.filter(function (d) {
      return d.cfg.leak === 1 || d.cfg.alarm === 1 || d.cfg.motion === 1 && d.cfg.armed === 1;
    });
  };
  S.isIp = function (d) { return d.cfg && typeof d.cfg.ip === "string" && /\d+\.\d+\.\d+\.\d+/.test(d.cfg.ip); };

  /* ───────────────────────────── описания полей
     Поле: {k, label, t: num|range|sel|bool|text, min, max, step, unit, opts} */
  var ZIG = [
    { k: "channel", label: "Канал Zigbee", t: "sel", opts: [11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26] },
    { k: "lqi", label: "Качество связи, LQI", t: "num", min: 0, max: 255, unit: "" },
    { k: "battery", label: "Батарея, %", t: "num", min: 0, max: 100, unit: "%" }
  ];
  var NET = [
    { k: "ip", label: "IP-адрес", t: "text" },
    { k: "mask", label: "Маска", t: "text" },
    { k: "gw", label: "Шлюз", t: "text" },
    { k: "vlan", label: "VLAN", t: "sel", opts: [10, 20, 30, 40] }
  ];

  var F = {
    lamp: [
      ["Состояние", [
        { k: "on", label: "Свет включён", t: "bool" },
        { k: "level", label: "Яркость", t: "range", min: 0, max: 100, unit: "%" },
        { k: "ct", label: "Цветовая температура", t: "sel", opts: [2700, 3000, 4000, 5000, 6500], unit: "K" },
        { k: "mode", label: "Режим", t: "sel", opts: ["авто", "ручной", "выключен"] },
        { k: "delay", label: "Выключить через", t: "num", min: 0, max: 3600, unit: "с" }
      ]]
    ],
    socket: [
      ["Состояние", [
        { k: "on", label: "Розетка включена", t: "bool" },
        { k: "power", label: "Мощность нагрузки", t: "num", min: 0, max: 3500, unit: "Вт" },
        { k: "energy", label: "Израсходовано", t: "num", min: 0, max: 9999, unit: "кВт·ч" },
        { k: "timer", label: "Таймер", t: "num", min: 0, max: 1440, unit: "мин" },
        { k: "protect", label: "Защита по мощности", t: "num", min: 100, max: 3500, unit: "Вт" }
      ]]
    ],
    thermo: [
      ["Климат", [
        { k: "target", label: "Заданная температура", t: "range", min: 5, max: 30, step: .5, unit: "°C" },
        { k: "current", label: "Температура в комнате", t: "num", min: -10, max: 40, step: .5, unit: "°C" },
        { k: "mode", label: "Режим", t: "sel", opts: ["авто", "ручной", "выключен"] },
        { k: "window", label: "Датчик окна", t: "bool" },
        { k: "boost", label: "Турбо-нагрев", t: "num", min: 0, max: 30, unit: "мин" }
      ]]
    ],
    sensor: [
      ["Датчик", [
        { k: "role", label: "Что отслеживает", t: "sel", opts: ["движение", "открытие"] },
        { k: "sensitivity", label: "Чувствительность", t: "sel", opts: [1, 2, 3] },
        { k: "hold", label: "Удержание", t: "num", min: 5, max: 600, unit: "с" },
        { k: "motion", label: "Сейчас: движение есть", t: "bool" },
        { k: "armed", label: "На охране", t: "bool" }
      ]]
    ],
    water: [
      ["Протечка", [
        { k: "leak", label: "Сейчас: вода обнаружена", t: "bool" },
        { k: "sensitivity", label: "Чувствительность", t: "sel", opts: [1, 2, 3] },
        { k: "siren", label: "Сирена при аварии", t: "bool" }
      ]]
    ],
    gas: [
      ["Газ и дым", [
        { k: "role", label: "Что ловит", t: "sel", opts: ["газ", "дым", "газ и дым"] },
        { k: "threshold", label: "Порог срабатывания", t: "num", min: 1, max: 20, unit: "% НКПР" },
        { k: "alarm", label: "Сейчас: тревога", t: "bool" },
        { k: "valve_link", label: "Закрывать газ при тревоге", t: "bool" }
      ]]
    ],
    camera: [
      ["Видео", [
        { k: "on", label: "Камера включена", t: "bool" },
        { k: "res", label: "Разрешение", t: "sel", opts: ["1920×1080", "2304×1296", "2560×1440"] },
        { k: "fps", label: "Кадров в секунду", t: "num", min: 1, max: 30, unit: "к/с" },
        { k: "night", label: "ИК-подсветка", t: "sel", opts: ["авто", "включена", "выключена"] },
        { k: "detect", label: "Детекция движения", t: "bool" },
        { k: "record", label: "Запись в архив", t: "bool" },
        { k: "audio", label: "Звук", t: "bool" },
        { k: "privacy", label: "Приватность (шторка)", t: "bool" }
      ]]
    ],
    lock: [
      ["Замок", [
        { k: "locked", label: "Заперт", t: "bool" },
        { k: "autolock", label: "Автозакрытие через 30 с", t: "bool" },
        { k: "pin", label: "PIN-код", t: "text" },
        { k: "battery", label: "Батарея, %", t: "num", min: 0, max: 100, unit: "%" },
        { k: "open_count", label: "Открытий за сегодня", t: "num", min: 0, max: 999, unit: "" },
        { k: "tamper", label: "Попытка вскрытия", t: "bool" }
      ]]
    ],
    mic: [
      ["Голос", [
        { k: "on", label: "Модуль включён", t: "bool" },
        { k: "volume", label: "Громкость ответов", t: "range", min: 0, max: 100, unit: "%" },
        { k: "wake", label: "Слово обращения", t: "sel", opts: ["«Джарвис»", "«Дом»", "«Ассистент»"] },
        { k: "mute", label: "Микрофон выключен", t: "bool" },
        { k: "lang", label: "Язык", t: "sel", opts: ["ru-RU", "en-US"] },
        { k: "tts", label: "Синтез речи", t: "sel", opts: ["локально", "облако"] }
      ]]
    ],
    tablet: [
      ["Панель", [
        { k: "on", label: "Экран включён", t: "bool" },
        { k: "bright", label: "Яркость", t: "range", min: 5, max: 100, unit: "%" },
        { k: "sleep", label: "Гасить экран через", t: "num", min: 15, max: 900, unit: "с" },
        { k: "dash", label: "Экран по умолчанию", t: "sel", opts: ["Дом", "Свет", "Климат", "Камеры"] },
        { k: "kiosk", label: "Киоск-режим", t: "bool" },
        { k: "user", label: "Пользователь", t: "sel", opts: ["владелец", "гость", "все"] }
      ]]
    ],
    hub: [
      ["Zigbee", [
        { k: "zigbee_ch", label: "Канал Zigbee", t: "sel", opts: [11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26] },
        { k: "pan", label: "PAN ID", t: "text" },
        { k: "paired", label: "Привязано устройств", t: "num", min: 0, max: 200, unit: "" },
        { k: "fw", label: "Прошивка", t: "text" },
        { k: "matter", label: "Matter включён", t: "bool" }
      ]]
    ],
    kitchen: [
      ["Техника", [
        { k: "on", label: "Вытяжка включена", t: "bool" },
        { k: "speed", label: "Скорость", t: "sel", opts: [1, 2, 3] },
        { k: "light", label: "Подсветка", t: "bool" }
      ]]
    ],
    router: [
      ["Маршрутизация", [
        { k: "dns1", label: "DNS 1", t: "text" },
        { k: "dns2", label: "DNS 2", t: "text" },
        { k: "nat", label: "NAT", t: "bool" },
        { k: "upnp", label: "UPnP", t: "bool" },
        { k: "fw", label: "Прошивка", t: "text" }
      ]]
    ],
    ap: [
      ["Радио", [
        { k: "ssid", label: "SSID", t: "text" },
        { k: "band", label: "Диапазон", t: "sel", opts: ["2.4 ГГц", "5 ГГц"] },
        { k: "channel", label: "Канал", t: "sel", opts: [1, 6, 11, 36, 40, 44, 48, 100, 104] },
        { k: "power", label: "Мощность", t: "range", min: 5, max: 20, unit: "дБм" },
        { k: "poe", label: "Питание", t: "sel", opts: ["PoE 802.3af", "адаптер 12 В"] }
      ]]
    ],
    switch: [
      ["Коммутатор", [
        { k: "ports", label: "Портов", t: "num", min: 1, max: 8, unit: "" },
        { k: "poe_budget", label: "Бюджет PoE", t: "num", min: 0, max: 120, unit: "Вт" },
        { k: "poe_used", label: "Израсходовано PoE", t: "num", min: 0, max: 120, unit: "Вт" },
        { k: "managed", label: "Управляемый", t: "bool" },
        { k: "fw", label: "Прошивка", t: "text" }
      ]]
    ],
    ont: [
      ["Линия", [
        { k: "mode", label: "Режим", t: "sel", opts: ["bridge", "route"] },
        { k: "gpon", label: "Профиль GPON", t: "text" },
        { k: "fw", label: "Прошивка", t: "text" }
      ]]
    ],
    ups: [
      ["Питание", [
        { k: "line", label: "Напряжение в сети", t: "num", min: 170, max: 260, unit: "В" },
        { k: "load", label: "Нагрузка", t: "num", min: 0, max: 100, unit: "%" },
        { k: "runtime", label: "Автономия", t: "num", min: 0, max: 120, unit: "мин" },
        { k: "battery", label: "Батарея, %", t: "num", min: 0, max: 100, unit: "%" }
      ]]
    ],
    server: [
      ["Сервер", [
        { k: "ha", label: "Home Assistant", t: "text" },
        { k: "cpu", label: "Процессор", t: "num", min: 0, max: 100, unit: "%" },
        { k: "ram", label: "Память", t: "num", min: 0, max: 100, unit: "%" },
        { k: "disk", label: "Диск", t: "num", min: 0, max: 100, unit: "%" },
        { k: "backup", label: "Резервные копии", t: "text" },
        { k: "docker", label: "Docker (Claude, VPN)", t: "bool" }
      ]]
    ],
    nvr: [
      ["Регистратор", [
        { k: "channels", label: "Каналов", t: "num", min: 1, max: 8, unit: "" },
        { k: "keep", label: "Хранить архив", t: "num", min: 1, max: 90, unit: "дн" },
        { k: "hdd", label: "Диск", t: "num", min: 1, max: 8, unit: "ТБ" },
        { k: "fw", label: "Прошивка", t: "text" }
      ]]
    ],
    valve: [
      ["Кран", [
        { k: "closed", label: "Закрыт", t: "bool" },
        { k: "auto", label: "Закрывать при протечке", t: "bool" }
      ]]
    ],
    tv: [["Медиа", [
      { k: "on", label: "Включён", t: "bool" },
      { k: "cec", label: "HDMI-CEC", t: "bool" }
    ]]],
    soundbar: [["Медиа", [
      { k: "on", label: "Включён", t: "bool" },
      { k: "cec", label: "HDMI-CEC", t: "bool" }
    ]]],
    console: [["Медиа", [
      { k: "on", label: "Включена", t: "bool" },
      { k: "cec", label: "HDMI-CEC", t: "bool" }
    ]]],
    pc: [["Компьютер", [
      { k: "on", label: "Включён", t: "bool" },
      { k: "wol", label: "Wake-on-LAN", t: "bool" }
    ]]],
    monitor: [["Монитор", [{ k: "on", label: "Включён", t: "bool" }]]],
    laptop: [["Ноутбук", [{ k: "on", label: "Включён", t: "bool" }]]]
  };

  S.fields = function (d) {
    var groups = clone(F[d.type] || []);
    var net = [];
    for (var i = 0; i < NET.length; i++) {
      if (d.cfg[NET[i].k] !== undefined && d.cfg[NET[i].k] !== "") net.push(NET[i]);
    }
    if (net.length) groups.push(["Сеть", net]);
    if (d.cfg.poe !== undefined && d.type === "camera") groups.push(["Порт", [{ k: "poe", label: "Питание и порт", t: "sel", opts: ["PoE 802.3af", "адаптер 12 В", "Wi-Fi 2.4"] }]]);
    if (d.cfg.ssid !== undefined && (d.type === "mic" || d.type === "tablet")) groups.push(["Wi-Fi", [
      { k: "ssid", label: "SSID", t: "text" },
      { k: "band", label: "Диапазон", t: "sel", opts: ["2.4 ГГц", "5 ГГц"] }
    ]]);
    if (d.cfg.channel !== undefined && d.cfg.ieee) groups.push(["Zigbee", ZIG]);
    return groups;
  };

  /* ───────────────────────────── утилиты */
  S.money = function (n) { return n.toLocaleString("ru-RU") + " ₽"; };
  S.esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  };
})();
