/* Сеть: топология, провайдер, VLAN, Wi-Fi, VPN и проверка связи. */
(function () {
  "use strict";

  var S;
  function esc(s) { return window.S.esc(s); }

  function devsOf(type) { return S.devices.filter(function (d) { return d.type === type; }); }
  function one(type) { return devsOf(type)[0]; }

  /* ─────────────────────────────── топология */
  function node(d, extra) {
    if (!d) return "";
    return '<div class="node ' + (extra || "") + '" data-dev="' + d.id + '">' +
      "<b>" + esc(d.model) + "</b><i>" + esc(d.cfg.ip || "—") +
      (d.cfg.vlan ? " · VLAN " + d.cfg.vlan : "") + "</i></div>";
  }
  function link() { return '<div class="link"></div>'; }

  function renderTopo(box) {
    var P = S.cfg.provider;
    var router = one("router"), ont = one("ont"), sw = one("switch"), ups = one("ups");
    var aps = devsOf("ap"), cams = devsOf("camera"), nvr = one("nvr"),
      srv = one("server"), hub = one("hub");

    var html = '<div class="node wan" data-wan="1"><b>' + esc(P.name) + " · " + esc(P.tech) +
      "</b><i>" + P.static_ip + " · " + P.speed + " Мбит/с · " + P.price + " ₽/мес</i></div>" + link() +
      node(ont, "") + link() + node(router, "core") + link() + node(sw, "core") + link() +
      '<div class="row-of">' +
      aps.map(function (a) { return node(a, ""); }).join("") +
      "</div>" + link() +
      '<div class="row-of">' + node(nvr, "") +
      '<div class="node"><b>Камеры · ' + cams.length + '</b><i>VLAN 30 · без интернета</i></div>' +
      node(srv, "") + node(hub, "") + node(ups, "") + "</div>";

    box.innerHTML = html;
    box.querySelectorAll("[data-dev]").forEach(function (el) {
      el.addEventListener("click", function () { window.App.select(el.getAttribute("data-dev")); });
    });
    box.querySelector("[data-wan]").addEventListener("click", function () {
      window.App.tab("net");
      var el = document.getElementById("ping-out");
      el.innerHTML = "WAN: " + esc(P.static_ip) + " / " + esc(P.gw) + "\nDNS: " + esc(P.dns1) +
        ", " + esc(P.dns2) + "\nТариф: " + esc(P.tariff) + " — " + P.price + " ₽/мес\nРезерв: " + esc(P.reserve);
    });
  }

  /* ─────────────────────────────── формы */
  function field(label, inputHtml) {
    return '<div class="field"><label>' + esc(label) + "</label>" + inputHtml + "</div>";
  }

  function bindInputs(root, onChange) {
    root.querySelectorAll("[data-key]").forEach(function (el) {
      el.addEventListener("change", function () {
        var k = el.getAttribute("data-key");
        var v = el.type === "checkbox" ? (el.checked ? 1 : 0)
          : el.type === "number" ? (+el.value || 0) : el.value;
        onChange(k, v, el);
      });
    });
  }

  function renderProvider(box) {
    var P = S.cfg.provider;
    box.innerHTML =
      field("Оператор", '<input data-key="name" value="' + esc(P.name) + '">') +
      field("Тариф", '<input data-key="tariff" value="' + esc(P.tariff) + '">') +
      field("Скорость, Мбит/с", '<input type="number" data-key="speed" value="' + P.speed + '">') +
      field("Абонплата, ₽/мес", '<input type="number" data-key="price" value="' + P.price + '">') +
      field("Статический IP", '<input data-key="static_ip" value="' + esc(P.static_ip) + '">') +
      field("Шлюз провайдера", '<input data-key="gw" value="' + esc(P.gw) + '">') +
      field("DNS 1", '<input data-key="dns1" value="' + esc(P.dns1) + '">') +
      field("DNS 2", '<input data-key="dns2" value="' + esc(P.dns2) + '">') +
      field("Резервный канал", '<input data-key="reserve" value="' + esc(P.reserve) + '">') +
      '<p class="muted" style="font-size:12px;margin:8px 0 0">Альтернативы: ' +
      P.alts.map(function (a) { return esc(a[0]) + " " + a[2] + " Мбит/с — " + a[1] + " ₽"; }).join("; ") +
      "</p>";
    bindInputs(box, function (k, v) {
      P[k] = v;
      S.log_("info", "Провайдер: " + k + " = " + v);
      S.emit("net");
    });
  }

  function renderVlans(box) {
    box.innerHTML = '<table><thead><tr><th>VLAN</th><th>Название</th><th>Подсеть</th>' +
      "<th>Интернет</th><th>Изолирована</th></tr></thead><tbody>" +
      S.cfg.vlans.map(function (v, i) {
        return "<tr><td><b>" + v.id + "</b></td>" +
          '<td><input data-vlan="' + i + '" data-key="name" value="' + esc(v.name) +
          '" style="width:100%;border:1px solid var(--line);border-radius:6px;padding:4px 6px"></td>' +
          '<td class="mono">' + esc(v.net) + "</td>" +
          '<td><input type="checkbox" data-vlan="' + i + '" data-key="internet"' + (v.internet ? " checked" : "") + "></td>" +
          '<td><input type="checkbox" data-vlan="' + i + '" data-key="isolated"' + (v.isolated ? " checked" : "") + "></td></tr>";
      }).join("") + "</tbody></table>" +
      '<p class="muted" style="font-size:12px;margin:8px 0 0">' +
      S.cfg.vlans.map(function (v) { return v.id + " — " + esc(v.note); }).join("<br>") + "</p>";

    box.querySelectorAll("[data-vlan]").forEach(function (el) {
      el.addEventListener("change", function () {
        var v = S.cfg.vlans[+el.getAttribute("data-vlan")];
        var k = el.getAttribute("data-key");
        v[k] = el.type === "checkbox" ? (el.checked ? 1 : 0) : el.value;
        S.log_("info", "VLAN " + v.id + ": " + k + " = " + v[k]);
        S.emit("net");
      });
    });
  }

  function renderWifi(box) {
    box.innerHTML = '<table><thead><tr><th>SSID</th><th>VLAN</th><th>Диапазон</th>' +
      "<th>Канал</th><th>Скрыта</th><th>Вкл</th></tr></thead><tbody>" +
      S.cfg.wifi.map(function (w, i) {
        return "<tr>" +
          '<td><input data-wifi="' + i + '" data-key="ssid" value="' + esc(w.ssid) +
          '" style="width:100%;border:1px solid var(--line);border-radius:6px;padding:4px 6px"></td>' +
          '<td><select data-wifi="' + i + '" data-key="vlan">' + [10, 20, 30, 40].map(function (v) {
            return "<option" + (v === w.vlan ? " selected" : "") + ">" + v + "</option>";
          }).join("") + "</select></td>" +
          "<td>" + esc(w.band) + "</td><td>" + w.ch + "</td>" +
          '<td><input type="checkbox" data-wifi="' + i + '" data-key="hidden"' + (w.hidden ? " checked" : "") + "></td>" +
          '<td><input type="checkbox" data-wifi="' + i + '" data-key="on"' + (w.on ? " checked" : "") + "></td></tr>";
      }).join("") + "</tbody></table>";

    box.querySelectorAll("[data-wifi]").forEach(function (el) {
      el.addEventListener("change", function () {
        var w = S.cfg.wifi[+el.getAttribute("data-wifi")];
        var k = el.getAttribute("data-key");
        w[k] = el.type === "checkbox" ? (el.checked ? 1 : 0)
          : el.tagName === "SELECT" ? +el.value : el.value;
        S.log_("info", "Wi-Fi " + w.ssid + ": " + k + " = " + w[k]);
        S.emit("net");
      });
    });
  }

  function renderVpn(box) {
    var V = S.cfg.vpn;
    box.innerHTML =
      field("VPN включён", '<input type="checkbox" data-key="on"' + (V.on ? " checked" : "") + ">") +
      field("Сервис", '<select data-key="provider">' +
        ["Surfshark", "Proton VPN", "NordVPN", "свой VPS"].map(function (p) {
          return '<option' + (p === V.provider ? " selected" : "") + ">" + p + "</option>";
        }).join("") + "</select>") +
      field("Протокол", '<select data-key="proto">' +
        ["WireGuard", "OpenVPN", "AmneziaWG"].map(function (p) {
          return '<option' + (p === V.proto ? " selected" : "") + ">" + p + "</option>";
        }).join("") + "</select>") +
      field("Сервер", '<input data-key="endpoint" value="' + esc(V.endpoint) + '">') +
      field("₽/мес", '<input type="number" data-key="price" value="' + V.price + '">') +
      field("Маршрут", '<input data-key="route" value="' + esc(V.route) + '">') +
      field("Kill-switch", '<input type="checkbox" data-key="killswitch"' + (V.killswitch ? " checked" : "") + ">") +
      '<p class="muted" style="font-size:12px;margin:8px 0 0">VPN живёт на роутере: его получают все устройства дома, кроме VLAN 30 (камеры).</p>';
    bindInputs(box, function (k, v) {
      V[k] = v;
      S.log_("info", "VPN: " + k + " = " + v);
      S.emit("net");
    });
  }

  /* ─────────────────────────────── ping */
  function ipOf(d) { return d.cfg.ip; }
  function subnet(ip) { return ip.split(".").slice(0, 3).join("."); }

  function renderPingSelects() {
    var from = document.getElementById("ping-from");
    var to = document.getElementById("ping-to");
    var list = S.devices.filter(function (d) { return S.isIp(d); });
    var opts = list.map(function (d) {
      return '<option value="' + d.id + '">' + esc(d.name) + " — " + d.cfg.ip + "</option>";
    }).join("");
    from.innerHTML = opts;
    to.innerHTML = opts + '<option value="__inet">Интернет — 8.8.8.8</option>' +
      '<option value="__gw">Шлюз интернета — ' + esc(S.cfg.provider.gw) + "</option>";
    // по умолчанию: сервер → интернет
    var srv = S.devices.filter(function (d) { return d.type === "server"; })[0];
    if (srv) from.value = srv.id;
    to.value = "__inet";
  }

  function pingOut(html) {
    document.getElementById("ping-out").innerHTML = html;
  }

  function runPing() {
    var a = S.devices.filter(function (d) { return d.id === document.getElementById("ping-from").value; })[0];
    var tv = document.getElementById("ping-to").value;
    var b = tv.indexOf("__") === 0 ? null : S.devices.filter(function (d) { return d.id === tv; })[0];
    var L = [], ok = true;

    function line(cls, s) { L.push('<span class="' + cls + '">' + s + "</span>"); }

    if (!a) { pingOut("источник не выбран"); return; }
    line("", "ping " + (b ? b.cfg.ip : (tv === "__inet" ? "8.8.8.8" : S.cfg.provider.gw)) +
      " — с " + esc(a.name) + " (" + a.cfg.ip + ", VLAN " + a.cfg.vlan + ")");
    line("", "");

    var vlanA = S.cfg.vlans.filter(function (v) { return v.id === a.cfg.vlan; })[0] || { internet: 1, isolated: 0 };
    var V = S.cfg.vpn, P = S.cfg.provider;

    // 1. адрес
    if (!/^\d+\.\d+\.\d+\.\d+$/.test(a.cfg.ip)) {
      line("bad", "× у устройства нет корректного IP"); pingOut(L.join("\n")); return;
    }
    line("ok", "1. ARP: адрес " + a.cfg.ip + " в подсети " + subnet(a.cfg.ip) + ".x — ok");

    // 2. шлюз
    if (a.cfg.gw && a.cfg.gw !== "—") {
      line("ok", "2. Шлюз " + a.cfg.gw + " отвечает (VLAN " + a.cfg.vlan + ")");
    } else {
      line("warn", "2. Шлюза нет — устройство только в своей подсети");
    }

    // 3. внешний адрес
    if (tv === "__inet" || tv === "__gw") {
      if (vlanA.internet === 0 || vlanA.isolated === 1) {
        ok = false;
        line("bad", "3. Правило файрвола: VLAN " + a.cfg.vlan + " не имеет выхода в интернет");
      } else if (P.unplugged) {
        ok = false;
        line("bad", "3. Канал провайдера отключён");
      } else {
        line("ok", "3. NAT на роутере: " + a.cfg.ip + " → " + P.static_ip + " (ok)");
        if (V.on) line("ok", "4. Трафик уходит через VPN " + V.provider + " (" + V.proto + "), " + V.endpoint);
        else line("warn", "4. VPN выключен — трафик идёт напрямую");
        line("ok", "5. Ответ: " + (tv === "__inet" ? "8.8.8.8" : P.gw) + " — 4/4 пакета, 12 мс");
      }
      pingOut(L.join("\n"));
      S.log_(ok ? "ok" : "warn", "ping " + esc(a.name) + " → " + (tv === "__inet" ? "интернет" : "шлюз") +
        ": " + (ok ? "успешно" : "недоступно"));
      return;
    }

    if (!b) { pingOut(L.join("\n")); return; }
    var vlanB = S.cfg.vlans.filter(function (v) { return v.id === b.cfg.vlan; })[0] || { internet: 1, isolated: 0 };

    // 4. маршрут внутри дома
    if (subnet(a.cfg.ip) === subnet(b.cfg.ip)) {
      line("ok", "3. Одна подсеть — кадр идёт через коммутатор, без роутера");
    } else if (a.cfg.vlan === b.cfg.vlan) {
      line("ok", "3. Один VLAN, разные адреса — маршрутизация через роутер (ok)");
    } else {
      line("warn", "3. Разные VLAN: " + a.cfg.vlan + " → " + b.cfg.vlan);
      if (vlanB.isolated === 1 && a.cfg.vlan !== 10) {
        ok = false;
        line("bad", "4. VLAN " + b.cfg.vlan + " изолирован: доступ только из VLAN 10 (управление)");
        if (b.type === "camera") line("warn", "   видео смотрится через сервер Home Assistant — он в VLAN 10 и транслирует поток");
      } else if (vlanA.isolated === 1 && b.cfg.vlan !== 10) {
        ok = false;
        line("bad", "4. Источник в изолированном VLAN " + a.cfg.vlan + ": наружу только на шлюз и в VLAN 10");
      } else {
        line("ok", "4. Межвлановый маршрут разрешён правилом роутера");
      }
    }
    if (ok) {
      var hops = a.cfg.vlan === b.cfg.vlan ? 1 : 2;
      line("ok", "5. ICMP: " + b.cfg.ip + " отвечает — 4/4 пакета, " + (hops * 2) + " мс");
    }
    pingOut(L.join("\n"));
    S.log_(ok ? "ok" : "warn", "ping " + esc(a.name) + " → " + esc(b.name) + ": " +
      (ok ? "успешно" : "недоступно"));
  }

  function render() {
    S = window.S;
    renderTopo(document.getElementById("topo"));
    renderProvider(document.getElementById("provider-form"));
    renderVlans(document.getElementById("vlan-table"));
    renderWifi(document.getElementById("wifi-table"));
    renderVpn(document.getElementById("vpn-form"));
    renderPingSelects();
  }

  window.Net = { render: render, runPing: runPing };
})();
