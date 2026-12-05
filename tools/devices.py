# -*- coding: utf-8 -*-
"""Оборудование проекта: реальные модели, цены и ссылки на магазины (Москва, 2026)."""

# (категория, устройство, модель, ссылка, кол-во, цена, интерфейс, назначение)
DEVICES = [
    # A. Сеть и сервер
    ("A", "Роутер", "Keenetic Giga (KN-1012)",
     "https://www.dns-shop.ru/product/427ee29a4b18d0a4/wi-fi-router-keenetic-giga/",
     1, 14999, "Ethernet, Wi-Fi 6", "ядро сети, VLAN, VPN WireGuard для всех устройств"),
    ("A", "Коммутатор PoE", "TP-Link TL-SG1008P",
     "https://www.dns-shop.ru/product/3d6345dfc1deed20/kommutator-tp-link-tl-sg1008p-v60-8xgbe/",
     1, 5490, "8×1 Гбит/с, PoE", "объединение проводных линий, питание камер и точек доступа"),
    ("A", "Точка доступа Wi-Fi", "TP-Link EAP610 (Wi-Fi 6)",
     "https://www.dns-shop.ru/product/a10be6e3bf6c2eb1/tocka-dostupa-tp-link-eap610/",
     3, 10499, "Wi-Fi 6 + PoE", "покрытие дома и террасы, роуминг"),
    ("A", "Хаб Zigbee", "Aqara Hub M3",
     "https://www.dns-shop.ru/product/875a1b5a1f2bd21a/centr-upravlenia-umnym-domom-aqara-m3/",
     1, 15999, "Zigbee 3.0, Matter", "связь датчиков и реле с сервером"),
    ("A", "Мини-ПК (сервер)", "DEXP MINI ENTRY (N100/16 ГБ/512 ГБ)",
     "https://www.dns-shop.ru/product/e10bde6713a607a3/mini-pk-dexp-mini-entry/",
     1, 27999, "Ethernet, Linux", "Home Assistant, голосовой сервер, агент Claude"),
    ("A", "ИБП", "APC Back-UPS 650VA",
     "https://www.dns-shop.ru/product/645bc84a5cb13330/ibp-apc-back-ups-650va/",
     1, 9499, "220 В", "питание сети и сервера при отключении света"),

    # B. Голос и интерфейсы
    ("B", "Микрофон + динамик (голос)", "Home Assistant Voice PE (ESP32-S3)",
     "https://www.ozon.ru/product/domashniy-pomoshchnik-voice-home-assistant-preview-edition-esp32-s3-soc-2026551207/",
     6, 5967, "Wi-Fi, 3,5 мм выход", "голосовые команды в каждой зоне, ответы системы"),
    ("B", "Потолочная колонка", "громкоговоритель 20 Вт, встраиваемый",
     "https://www.ozon.ru/category/gromkogovoritel-vstraivaemyy/",
     6, 1984, "100 В / 8 Ом", "громкие объявления, сигнализация, музыка"),
    ("B", "Мини-усилитель", "PAM8403 2×3 Вт",
     "https://www.ozon.ru/category/usiliteli-zvuka/",
     6, 450, "3,5 мм → колонка", "согласование выхода Voice PE с потолочной колонкой"),
    ("B", "Планшет управления", "Xiaomi Pad 7 (8/128 ГБ)",
     "https://www.dns-shop.ru/product/0d7e95d9ecefd0a4/1116-planset-xiaomi-pad-7-wi-fi-128-gb-goluboj/",
     3, 27699, "Wi-Fi", "настенные панели: прихожая, кухня, мастер-спальня"),
    ("B", "Крепление планшета", "настенный держатель с зарядкой",
     "https://www.ozon.ru/category/krepleniya-dlya-planshetov/",
     3, 2500, "220 В", "постоянное питание панелей"),

    # C. Безопасность и датчики
    ("C", "Датчик движения", "Aqara Motion Sensor P1",
     "https://aqara.ru/product/%D0%B4%D0%B0%D1%82%D1%87%D0%B8%D0%BA-%D0%B4%D0%B2%D0%B8%D0%B6%D0%B5%D0%BD%D0%B8%D1%8F-aqara-motion-sensor-p1/",
     8, 2900, "Zigbee 3.0", "охрана, свет по движению, присутствие"),
    ("C", "Датчик открытия", "Aqara Door & Window T1 (DW-S03D)",
     "https://www.dns-shop.ru/product/c347c590bff2ed20/datcik-aqara-t1-dw-s03d/",
     12, 1799, "Zigbee 3.0", "двери, окна, ворота гаража"),
    ("C", "Датчик протечки", "Aqara Water Leak Sensor",
     "https://www.dns-shop.ru/product/c915f8af47e73332/datcik-protecki-aqara-sjcgq11lm/",
     7, 1599, "Zigbee 3.0", "санузлы, кухня, котельная, стиральная машина"),
    ("C", "Датчик температуры и влажности", "Aqara T1 (TH-S02D)",
     "https://www.dns-shop.ru/product/2d0c5296785ced20/datcik-aqara-t1/",
     8, 1699, "Zigbee 3.0", "климат по комнатам, вентиляция"),
    ("C", "Датчик дыма", "Aqara JY-GZ-03AQ",
     "https://www.dns-shop.ru/product/f143cba028f1ed20/datcik-aqara-jy-gz-03aq/",
     6, 4299, "Zigbee 3.0", "пожарная защита, сирена"),
    ("C", "Датчик газа", "Aqara JT-BZ-03AQ/A",
     "https://www.dns-shop.ru/product/bcaeb4c555afed20/datcik-aqara-jt-bz-03aqa/",
     2, 4799, "Zigbee 3.0", "кухня и котельная, отсечка газа"),
    ("C", "Умный замок", "Aqara Door Lock A100",
     "https://www.dns-shop.ru/product/d91c4549299eed20/umnyj-dvernoj-zamok-aqara-door-lock-a100/",
     2, 24199, "Zigbee + BLE", "входная дверь и дверь из гаража, журнал входов"),
    ("C", "Камера", "EZVIZ C6N (4 Мп, поворотная)",
     "https://www.dns-shop.ru/product/632ff22179c2ed20/ip-kamera-ezviz-c6n-4mp/",
     6, 4899, "Wi-Fi / Ethernet", "периметр, гараж, прихожая"),
    ("C", "Видеорегистратор", "Hikvision 8 каналов + HDD 2 ТБ",
     "https://www.dns-shop.ru/catalog/recipe/e1c8efc95f090fd6/dla-8-ip-kamer/",
     1, 14899, "Ethernet", "локальный архив записей 30 дней"),

    # D. Свет и климат
    ("D", "Умное реле в подрозетник", "Aqara T1 SSM-U02",
     "https://www.dns-shop.ru/product/fc3453f15b953332/umnoe-rele-aqara-single-switch-module-t1-ssm-u02/",
     18, 2699, "Zigbee 3.0", "управление светом без замены проводки"),
    ("D", "Термоголовка на радиатор", "Aqara Radiator Thermostat E1",
     "https://www.dns-shop.ru/product/0b36d8a0299aed20/umnaa-termostaticeskaa-golovka-aqara-smart-radiator-thermostat-e1/",
     8, 6999, "Zigbee 3.0", "температура по комнатам, экономия газа"),

    # E. Вода
    ("E", "Привод шарового крана", "Gidrolock-Tuya ZigBee 3/4″",
     "https://gidrolock.msk.ru/umnyy-privod-dlya-sharovogo-krana-s-ruchkoy-rychag-gidrolock-tuya-1/",
     4, 7200, "Zigbee / реле", "автоматическое перекрытие воды при протечке"),
]

CAT_NAMES = {
    "A": "Сеть и сервер",
    "B": "Голос, интерфейсы, панели",
    "C": "Безопасность и датчики",
    "D": "Свет и климат",
    "E": "Вода",
}

# Работы и услуги
WORKS = [
    ("Проектирование и схема размещения", 1, 12000),
    ("Кабельные работы (UTP ~120 м, 20 розеток RJ-45)", 1, 30000),
    ("Монтаж датчиков, реле, замков, камер, колонок", 1, 38000),
    ("Пусконаладка: сеть, VPN, голос, сценарии", 1, 35000),
]

# Периодические расходы
SUBS = [
    ("Claude Max (у владельца есть)", "$100/мес ≈ 9 200 ₽", "110 400 ₽/год",
     "агент пишет скрипты, отвечает, разбирает события"),
    ("VPN Surfshark Starter, 27 мес.", "≈ 230 ₽/мес", "6 200 ₽ / 27 мес.",
     "доступ к Claude и обновлениям, туннель на роутере"),
    ("Интернет 500 Мбит/с + статический IP", "1 250 ₽/мес", "15 000 ₽/год",
     "канал дома, удалённый доступ, камеры"),
]

RATE = 92  # ₽ за $
