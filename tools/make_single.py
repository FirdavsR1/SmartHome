# -*- coding: utf-8 -*-
"""Сборка сайта в один HTML-файл (docs/smart-home.html).

Нужно, чтобы симулятор открывался двойным щелчком на любом ПК — без сервера,
без GitHub Pages и без папок: CSS, скрипты и данные дома внутри файла.
"""
import base64
import os
import re

ROOT = "/home/user/SmartHome/docs"
OUT = os.path.join(ROOT, "smart-home.html")


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


html = read("index.html")

# картинка плана внутрь файла — data URI
img_path = os.path.join(ROOT, "img", "plan.jpg")
if os.path.exists(img_path):
    with open(img_path, "rb") as f:
        uri = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("ascii")
    for name in ("data/house.js",):
        pass
    HOUSE_ASIDE = uri
else:
    HOUSE_ASIDE = None

# css → <style>
css = read("css/style.css")
html = re.sub(r'<link rel="stylesheet" href="css/style\.css">',
              "<style>\n" + css + "\n</style>", html)

# скрипты по порядку: данные, состояние, план, сеть, сценарии, интерфейс
order = ["data/house.js", "js/store.js", "js/plan.js", "js/net.js", "js/scen.js", "js/app.js"]
for name in order:
    code = read(name)
    if name == "data/house.js" and HOUSE_ASIDE:
        code = code.replace('"img/plan.jpg"', '"' + HOUSE_ASIDE + '"')
    if "</script" in code:
        raise SystemExit("в %s есть </script> — так инлайнить нельзя" % name)
    tag = '<script src="%s"></script>' % name
    if tag not in html:
        raise SystemExit("не найден тег " + tag)
    html = html.replace(tag, "<script>\n/* %s */\n%s\n</script>" % (name, code))

assert "src=\"js/" not in html and "href=\"css/" not in html, "остались внешние ссылки"

with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)

print("готово:", OUT, os.path.getsize(OUT), "байт")
