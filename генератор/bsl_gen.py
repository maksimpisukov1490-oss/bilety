# -*- coding: utf-8 -*-
"""Генерация BSL-кода демо-данных и выборок для конфигураций 1С."""

import itertools
import re

BSL_LITERAL = {
    "СоциальныйСтатус": ["пенсионер", "работающий", "пенсионер", "студент", "ребёнок", "пенсионер"],
    "Исход": ["умер", "вылечился", "направлен в стационар", "умер", "вылечился", "вылечился"],
    "ВидКонтроля": ["экзамен", "зачёт", "экзамен", "зачёт", "экзамен", "зачёт"],
    "НаправлениеРекорда": ["мин", "макс", "мин", "макс", "мин", "макс"],
    "Обработка": ["пассировка", "варка", "жарка", "тушение", "пассировка", "варка"],
    "Класс": ["критический", "серверный", "нормальный", "фоновый", "критический", "серверный"],
    "СпаренныйНомер": ["101", "101", "202", "202", "303", ""],
    "ТипРоли": ["главная", "второстепенная", "главная", "эпизодическая", "главная", "второстепенная"],
    "Пол": ["мужской", "женский", "мужской", "женский", "мужской", "женский"],
    "Телефон": ["555-01-01", "555-01-02", "555-01-03", "555-01-04", "555-01-05", "555-01-06"],
    "Адрес": [
        "ул. Учебная, д. 1", "ул. Учебная, д. 2", "ул. Учебная, д. 3",
        "ул. Учебная, д. 4", "ул. Учебная, д. 5", "ул. Учебная, д. 6",
    ],
    "Фамилия": ["Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецов", "Орлов"],
    "Амплуа": ["герой", "героиня", "комик", "трагик", "герой", "комик"],
    "Звание": ["народный артист", "заслуженный артист", "артист", "народный артист", "артист", "заслуженный артист"],
    "Должность": ["профессор", "доцент", "старший преподаватель", "преподаватель", "профессор", "доцент"],
    "УченаяСтепень": ["доктор наук", "кандидат наук", "доктор наук", "кандидат наук", "доктор наук", "кандидат наук"],
    "ВидСобственности": ["государственная", "частная", "кооперативная", "государственная", "частная", "акционерная"],
    "ТехническоеСостояние": ["плохое", "хорошее", "удовлетворительное", "плохое", "хорошее", "удовлетворительное"],
    "СпособРазработки": ["открытый", "подземный", "открытый", "карьерный", "открытый", "подземный"],
    "Комплекс": ["приматы", "хищники", "копытные", "приматы", "хищники", "птицы"],
    "Семейство": ["псовые", "кошачьи", "приматы", "псовые", "кошачьи", "псовые"],
    "Континент": ["Африка", "Азия", "Европа", "Африка", "Америка", "Азия"],
    "ВидСпорта": ["бег", "плавание", "шахматы", "бег", "плавание", "шахматы"],
    "Страна": ["Россия", "Китай", "Германия", "Франция", "Россия", "Китай"],
    "Город": ["Москва", "Чебоксары", "Казань", "Москва", "Чебоксары", "Казань"],
    "Район": ["Аврора", "Невский", "Центральный", "Аврора", "Невский", "Центральный"],
    "Профиль": ["продукты", "одежда", "электроника", "продукты", "одежда", "электроника"],
    "Место": ["Москва", "Чебоксары", "Казань", "Санкт-Петербург", "Москва", "Чебоксары"],
    "ЕдиницаИзмерения": ["кг", "л", "шт", "кг", "л", "шт"],
    "Единица": ["кв.м", "чел.", "Гкал", "кв.м", "чел.", "Гкал"],
    "Язык": ["русский", "китайский", "эльфийский", "русский", "китайский", "эльфийский"],
    "КодРайона": ["101", "101", "102", "102", "103", "103"],
    "ВремяЗанятия": ["09:00", "10:30", "12:00", "14:00", "16:00", "18:00"],
}
NULL_FIELDS = {
    "ДатаВозврата", "ДатаСнятия", "ДатаДеинсталляции", "ДатаОтмены",
    "ДатаУбытия", "ДатаОкончания", "РеальнаяДата", "ДатаОплаты",
}
DATE_POOL = [
    (2024, 4, 15), (2025, 4, 20), (2024, 12, 20), (2025, 3, 15),
    (2025, 12, 31), (2024, 1, 15), (2025, 2, 15), (2022, 6, 15),
]
BIRTH_POOL = [
    (2010, 5, 1), (2008, 3, 15), (2006, 7, 20),
    (2009, 11, 10), (2005, 2, 1), (2007, 9, 1),
]
MONEY_FIELDS = {
    "Цена", "Стоимость", "Сумма", "Оклад", "Прибыль", "Задолженность",
    "Вклад", "УставныйКапитал", "ЦенаЛицензии", "ЦенаПартии",
    "СтоимостьУстановки", "СтоимостьПроезда", "ЦенаЗаЕдиницу",
    "ЗакупочнаяЦена", "СебестоимостьЕдиницы", "СебестоимостьПоставщика",
    "Стипендия",
}


def bsl_str(s):
    return '"' + str(s).replace('"', '""') + '"'


def bsl_string_list(values):
    return ", ".join(bsl_str(v) for v in values)


def bsl_number(v):
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def bsl_date(d):
    return f"Дата({d[0]}, {d[1]}, {d[2]})"


def arr_name(prefix, *parts):
    return prefix + "_" + "_".join(re.sub(r"\W+", "_", p) for p in parts)


def split_top_level(text, sep=";"):
    parts, buf, depth, quote = [], [], 0, False
    for ch in text:
        if ch == "«":
            quote = True
        elif ch == "»":
            quote = False
        elif not quote and ch == "(":
            depth += 1
        elif not quote and ch == ")":
            depth = max(0, depth - 1)
        if ch == sep and depth == 0 and not quote:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return parts


def query_aliases(query):
    aliases = {}
    pat = re.compile(
        r"(?:ИЗ|СОЕДИНЕНИЕ)\s+(Справочник|Документ|РегистрСведений)\.([\wА-Яа-яЁё]+)"
        r"(?:\.([\wА-Яа-яЁё]+))?\s+КАК\s+([\wА-Яа-яЁё]+)",
        re.I,
    )
    for typ, name, sub, alias in pat.findall(query):
        typ = typ.lower()
        if typ == "справочник":
            base = ("catalog", name)
        elif typ == "документ":
            base = ("ts", name, sub) if sub else ("document", name)
        else:
            base = ("register", name)
        aliases[alias.lower()] = base
    return aliases


def collect_requirements(ticket, objects):
    """Собирает литералы из условий запросов по объектам и полям."""
    req = {}

    def add(base, field, kind, value):
        item = req.setdefault((base, field), {"strings": [], "numbers": [], "bools": [], "null": False})
        if kind == "string":
            if value not in item["strings"]:
                item["strings"].append(value)
        elif kind == "bool":
            if value not in item["bools"]:
                item["bools"].append(value)
        else:
            if value not in item["numbers"]:
                item["numbers"].append(value)

    for _, query in ticket["queries"]:
        aliases = query_aliases(query)
        if not aliases:
            continue

        def base_for(alias):
            return aliases.get(alias.lower())

        # Равенство строк.
        for alias, field, value in re.findall(
            r"\b([\wА-Яа-яЁё]+)\.([\wА-Яа-яЁё]+)\s*=\s*\"([^\"]*)\"", query
        ):
            if base_for(alias):
                add(base_for(alias), field, "string", value)
        # ПОДОБНО "%...%".
        for alias, field, value in re.findall(
            r"\b([\wА-Яа-яЁё]+)\.([\wА-Яа-яЁё]+)\s+ПОДОБНО\s+\"([^\"]*)\"", query, re.I
        ):
            if base_for(alias):
                add(base_for(alias), field, "string", value.replace("%", ""))
        # В ("...", "...").
        for alias, field, vals in re.findall(
            r'\b([\wА-Яа-яЁё]+)\.([\wА-Яа-яЁё]+)\s+В\s*\(((?:\s*"[^"]*"\s*,?)*\s*)\)', query, re.I
        ):
            if base_for(alias) and '"' in vals and "ВЫБРАТЬ" not in vals.upper():
                for value in re.findall(r'"([^"]*)"', vals):
                    add(base_for(alias), field, "string", value)
        # ЕСТЬNULL(alias.field, "...") <> "...".
        for alias, field, value in re.findall(
            r"ЕСТЬNULL\s*\(\s*([\wА-Яа-яЁё]+)\.([\wА-Яа-яЁё]+)\s*,[^)]*\)\s*<>\s*\"([^\"]*)\"",
            query,
            re.I,
        ):
            if base_for(alias):
                add(base_for(alias), field, "string", value)
        # Числовое равенство.
        for alias, field, value in re.findall(
            r"\b([\wА-Яа-яЁё]+)\.([\wА-Яа-яЁё]+)\s*=\s*(-?\d+(?:\.\d+)?)", query
        ):
            if base_for(alias):
                add(base_for(alias), field, "number", float(value) if "." in value else int(value))
        # Булево равенство.
        for alias, field, value in re.findall(
            r"\b([\wА-Яа-яЁё]+)\.([\wА-Яа-яЁё]+)\s*=\s*(ИСТИНА|ЛОЖЬ)", query, re.I
        ):
            if base_for(alias):
                add(base_for(alias), field, "bool", value.upper() == "ИСТИНА")
        # ЕСТЬ NULL.
        for alias, field in re.findall(
            r"\b([\wА-Яа-яЁё]+)\.([\wА-Яа-яЁё]+)\s+ЕСТЬ\s+NULL", query, re.I
        ):
            if base_for(alias):
                item = req.setdefault((base_for(alias), field), {"strings": [], "numbers": [], "bools": [], "null": False})
                item["null"] = True
    return req


def get_req(req, base, field):
    return req.get((base, field), {"strings": [], "numbers": [], "bools": [], "null": False})


def default_strings(field, base, count, catalog_name=None):
    if field in BSL_LITERAL:
        vals = list(BSL_LITERAL[field])
    elif field == "Наименование":
        title = catalog_name or (base[1] if len(base) > 1 else "Элемент")
        vals = [f"{title} {i}" for i in range(1, 7)]
    elif field == "Телефон":
        vals = [f"555-01-{i:02d}" for i in range(1, 7)]
    elif field == "Адрес":
        vals = [f"ул. Учебная, д. {i}" for i in range(1, 7)]
    elif field == "Фамилия":
        vals = ["Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецов", "Орлов"]
    elif field == "Номер":
        vals = [str(i) for i in range(1, 7)]
    elif field == "НомерПомещения":
        vals = ["101", "102", "201", "202", "301", "302"]
    elif field == "Ключ":
        vals = [str(i) for i in range(1, 7)]
    else:
        vals = [f"{field} {i}" for i in range(1, 7)]
    return vals


def default_numbers(field, base):
    kind = base[0] if base else ""
    if field == "Год" and base == ("document", "ВыпускПродукции"):
        return [2024, 2025, 2023, 2024, 2023, 2024, 2025, 2025]
    if field == "ОбъемВыпуска" and base == ("document", "ВыпускПродукции"):
        return [100, 90, 80, 70, 60, 50, 40, 30]
    if field in ("Год", "ГодИздания", "ГодВыпуска", "ГодЗачисления"):
        if field == "ГодЗачисления":
            return [2020, 2021, 2022, 2023, 2024, 2025]
        if field == "ГодВыпуска":
            return [1940, 1965, 1985, 2000, 2010, 2020]
        if field == "Год":
            return [2024, 2025, 2023, 2024, 2025, 2024]
        return [2018, 2020, 2022, 2024, 2025, 2023]
    if field == "Курс":
        return [1, 2, 3, 4, 5, 6]
    if field in ("Место", "Разряд"):
        return [1, 2, 3, 4, 5, 6]
    if field == "Оценка":
        return [5, 4, 3, 2, 5, 4]
    if field == "Приоритет":
        return [6, 5, 4, 3, 2, 1]
    if field == "Запрошено":
        return [20, 15, 10, 8, 6, 4]
    if field == "Выделено":
        return [5, 10, 0, 3, 7, 2]
    if field == "Количество":
        if kind == "register":
            return [10, 20, 30, 40, 50, 60]
        if kind == "document":
            return [5, 10, 15, 20, 25, 30]
        return [1, 2, 3, 4, 5, 6]
    if field == "Порций":
        return [2, 3, 4, 5, 6, 7]
    if field == "Запасы":
        return [100, 500, 1000, 2000, 3000, 5000]
    if field == "ГодоваяДобыча":
        return [100, 150, 200, 250, 300, 400]
    if field == "ГодоваяПотребность":
        return [10000, 20000, 30000, 40000, 50000, 60000]
    if field in ("ЗакупочнаяЦена",):
        return [50, 100, 150, 200, 250, 300]
    if field == "СебестоимостьЕдиницы":
        return [150, 250, 350, 450, 550, 650]
    if field == "Прибыль":
        return [-500, 1500, 800, 200, -100, 300]
    if field == "МировойРекорд":
        return [5, 5, 5, 5, 5, 5]
    if field == "ПоказанныйРезультат":
        return [3, 8, 2, 9, 4, 7]
    if field in ("Цена", "Стоимость", "Сумма", "Оклад", "Прибыль", "Вклад", "УставныйКапитал",
                 "ЦенаЛицензии", "ЦенаПартии", "СтоимостьУстановки", "СтоимостьПроезда",
                 "ЦенаЗаЕдиницу", "СебестоимостьПоставщика"):
        return [1500, 800, 400, 200, 100, 50]
    if field == "Стипендия":
        return [1500, 2000, 2500, 3000, 3500, 4000]
    if field == "Задолженность":
        return [500, 50, 20, 300, 0, 150]
    if field == "ТактоваяЧастота":
        return [1800, 2200, 2600, 3000, 3400, 3800]
    if field == "ЧислоМест":
        return [100, 120, 150, 180, 200, 220]
    if field == "КоличествоПроданныхБилетов":
        return [50, 100, 130, 60, 190, 210]
    if field == "ЧисленностьНаселения":
        return [1000000, 5000000, 2000000, 1500000, 3000000, 2500000]
    if field == "Численность":
        return [200000, 300000, 400000, 150000, 250000, 100000]
    if field in ("ЧислоЖильцов",):
        return [2, 3, 4, 5, 6, 7]
    if field == "Площадь":
        return [30, 45, 60, 72, 85, 100]
    if field == "ДнейНетрудоспособности":
        return [3, 5, 7, 10, 14, 21]
    if field == "Грузоподъемность":
        return [1, 2, 3, 5, 7, 10]
    if field == "Пробег":
        return [10000, 20000, 30000, 40000, 50000, 60000]
    if field == "РасходТоплива":
        return [8, 10, 12, 14, 16, 18]
    if field == "МассаГруза":
        return [1, 2, 3, 4, 5, 6]
    if field in ("ЧислоРаботников",):
        return [20, 30, 40, 50, 60, 70]
    if field in ("КоличествоСтудентов",):
        return [25, 30, 35, 20, 15, 40]
    if field in ("КоличествоЭкземпляров",):
        return [5, 10, 15, 20, 25, 30]
    if field in ("ГодоваяДобыча", "Объем", "ОбъемВыпуска", "ОбъемПартии"):
        return [10, 20, 30, 40, 50, 60]
    if field == "Остаток":
        return [10, 20, 30, 40, 50, 60]
    if field == "Расстояние":
        return [10, 20, 30, 40, 50, 60]
    return [1, 2, 3, 4, 5, 6]


def value_array_name(base, field):
    return "МассивЗн_" + "_".join(re.sub(r"\W+", "_", p) for p in base) + "_" + re.sub(r"\W+", "_", field)


def value_array_decls(base, field, kind, values, bsl_type="string"):
    """Генерирует объявление массива значений и возвращает имя массива."""
    name = value_array_name(base, field)
    lines = [f"    {name} = Новый Массив;"]
    for v in values:
        if bsl_type == "string":
            lit = bsl_str(v)
        elif bsl_type == "bool":
            lit = "Истина" if v else "Ложь"
        elif bsl_type == "number":
            lit = bsl_number(v)
        else:
            lit = bsl_date(v)
        lines.append(f"    {name}.Добавить({lit});")
    return name, "\n".join(lines)


def value_expr_for_matrix(base, field, kind, values, count, bsl_type="string"):
    arr, decl = value_array_decls(base, field, kind, values, bsl_type)
    return f"{arr}[({count} - 1) % {arr}.Количество()]", decl


def make_value_plan(ticket, objects, req, count_catalog=6, count_doc=8, count_ts=4):
    """Возвращает структуры значений по объектам/полям и объявления массивов."""
    decls = []
    plans = {}

    def plan_string(base, field, count, catalog_name=None):
        r = get_req(req, base, field)
        vals = list(r["strings"])
        if field == "Наименование":
            for extra in default_strings(field, base, count, catalog_name):
                if extra not in vals:
                    vals.append(extra)
                if len(vals) >= max(count, 6):
                    break
        if not vals:
            vals = default_strings(field, base, count, catalog_name)
        arr, decl = value_array_decls(base, field, "string", vals, "string")
        plans[(base, field)] = (arr, count, None, None)
        decls.append(decl)

    def plan_number(base, field, count):
        r = get_req(req, base, field)
        if base == ("document", "ВыпускПродукции") and field in ("Год", "ОбъемВыпуска"):
            vals = default_numbers(field, base)
        else:
            vals = list(r["numbers"]) or default_numbers(field, base)
        arr, decl = value_array_decls(base, field, "number", vals, "number")
        plans[(base, field)] = (arr, count, None, None)
        decls.append(decl)

    def plan_bool(base, field, count):
        r = get_req(req, base, field)
        if r["bools"]:
            # Если нужен только один литерал, оставляем и противоположное значение.
            vals = list(r["bools"])
            if len(set(vals)) == 1 and count > 1:
                vals = vals + [not vals[0]]
        else:
            vals = [True, False]
        arr, decl = value_array_decls(base, field, "bool", vals, "bool")
        plans[(base, field)] = (arr, count, None, None)
        decls.append(decl)

    def plan_date(base, field, count, birth=False):
        r = get_req(req, base, field)
        allow_null = r["null"] or field in NULL_FIELDS
        if field == "ДатаЗанятия":
            pool = [
                (2025, 3, 10), (2025, 3, 11), (2025, 3, 12),
                (2025, 3, 13), (2025, 3, 14), (2025, 3, 15),
            ]
        elif base == ("document", "НазначениеНаРоль") and field == "ДатаСнятия":
            pool = [
                (2024, 1, 1), (2024, 2, 1), (2022, 6, 15), (2024, 4, 1),
                (2024, 5, 1), (2022, 7, 1), (2024, 7, 1), (2022, 8, 1),
            ]
        elif base and base[0] == "document" and field == "Дата":
            pool = DATE_POOL[:6]
        elif base == ("catalog", "Работы") and field == "ДатаЗавершения":
            pool = [
                (2024, 1, 1), (2024, 2, 1), (2024, 3, 1),
                (2024, 4, 1), (2024, 5, 1), (2024, 6, 1),
            ]
        else:
            pool = BIRTH_POOL if birth else DATE_POOL
        vals = [bsl_date(d) for d in pool]
        arr, decl = value_array_decls(base, field, "date", pool, "date")
        plans[(base, field)] = (arr, count, allow_null, None)
        decls.append(decl)

    # Справочники.
    for c in objects["catalog"]:
        base = ("catalog", c["name"])
        plan_string(base, "Наименование", count_catalog, c["name"])
        # Стандартный код: первый литерал из запроса, остальные уникальные.
        r = get_req(req, base, "Код")
        code_lits = list(r["strings"])
        if code_lits:
            code_vals = [code_lits[0]]
            for i in range(2, count_catalog + 1):
                code_vals.append(f"K{i}")
            arr, decl = value_array_decls(base, "Код", "string", code_vals, "string")
            plans[(base, "Код")] = (arr, count_catalog, None, None)
            decls.append(decl)
        for a in c["attrs"]:
            if a["name"] in ("Наименование", "Код", "Ссылка", "ПометкаУдаления", "ЭтоГруппа", "Родитель"):
                continue
            if a["kind"] == "string":
                plan_string(base, a["name"], count_catalog)
            elif a["kind"] == "number":
                plan_number(base, a["name"], count_catalog)
            elif a["kind"] == "bool":
                plan_bool(base, a["name"], count_catalog)
            elif a["kind"] == "date":
                plan_date(base, a["name"], count_catalog, birth=(a["name"] == "ДатаРождения"))

    # Документы и табличные части.
    for d in objects["document"]:
        base = ("document", d["name"])
        plan_date(base, "Дата", count_doc)
        for a in d["attrs"]:
            if a["kind"] == "string":
                plan_string(base, a["name"], count_doc)
            elif a["kind"] == "number":
                plan_number(base, a["name"], count_doc)
            elif a["kind"] == "bool":
                plan_bool(base, a["name"], count_doc)
            elif a["kind"] == "date":
                plan_date(base, a["name"], count_doc, birth=(a["name"] == "ДатаРождения"))
        for ts in d["tabulars"]:
            base_ts = ("ts", d["name"], ts["name"])
            for a in ts["attrs"]:
                if a["kind"] == "string":
                    plan_string(base_ts, a["name"], count_ts)
                elif a["kind"] == "number":
                    plan_number(base_ts, a["name"], count_ts)
                elif a["kind"] == "bool":
                    plan_bool(base_ts, a["name"], count_ts)
                elif a["kind"] == "date":
                    plan_date(base_ts, a["name"], count_ts)

    # Регистры.
    for r in objects["register"]:
        base = ("register", r["name"])
        for d in r["dims"]:
            if d["kind"] == "string":
                plan_string(base, d["name"], 6)
        for res in r["resources"]:
            if res["kind"] == "string":
                plan_string(base, res["name"], 6)
            elif res["kind"] == "number":
                plan_number(base, res["name"], 6)
            elif res["kind"] == "bool":
                plan_bool(base, res["name"], 6)
            elif res["kind"] == "date":
                plan_date(base, res["name"], 6)
    return plans, decls


def array_value_expr(name):
    return f"{name}[Сч % {name}.Количество()]"


def field_expr(plans, base, field, count_var="Сч"):
    """Выражение для значения поля по переменной номера (1..N)."""
    p = plans.get((base, field))
    if not p:
        return None
    arr, count, allow_null, _ = p
    return f"{arr}[({count_var} - 1) % {arr}.Количество()]"


def ref_expr(catalog_name, count_var="Сч"):
    return f"Массив_{catalog_name}[({count_var} - 1) % Массив_{catalog_name}.Количество()]"


def assignment_line(target, attr, base, field, plans, count_var="Сч", indent="        "):
    """Строка(и) присваивания реквизита с учётом дат/null."""
    p = plans.get((base, field))
    if not p:
        return []
    arr, count, allow_null, _ = p
    expr = f"{arr}[({count_var} - 1) % {arr}.Количество()]"
    if allow_null:
        return [
            f"{indent}Если {count_var} % 3 <> 1 Тогда",
            f"{indent}    {target}.{attr} = {expr};",
            f"{indent}КонецЕсли;",
        ]
    return [f"{indent}{target}.{attr} = {expr};"]


def generate_demo_module(ticket, objects, req):
    plans, decls = make_value_plan(ticket, objects, req)
    lines = []
    lines.append("#Область ПрограммныйИнтерфейс")
    lines.append("")
    lines.append("Функция ЗаполнитьДемоДанные() Экспорт")
    lines.append("")
    first_catalog = objects["catalog"][0]["name"] if objects["catalog"] else None
    if first_catalog:
        lines.append("    Проверка = Новый Запрос;")
        lines.append(f"    Проверка.Текст = \"ВЫБРАТЬ ПЕРВЫЕ 1 Ссылка ИЗ Справочник.{first_catalog}\";")
        lines.append("    Если Не Проверка.Выполнить().Пустой() Тогда")
        lines.append("        Возврат \"Демо-данные уже заполнены\";")
        lines.append("    КонецЕсли;")
    lines.append("")
    lines.extend(decls)
    lines.append("")

    # Создание элементов справочников.
    for c in objects["catalog"]:
        name = c["name"]
        base = ("catalog", name)
        lines.append(f"    Массив_{name} = Новый Массив;")
        lines.append(f"    Для Сч = 1 По 6 Цикл")
        lines.append(f"        Эл = Справочники.{name}.СоздатьЭлемент();")
        lines.append(f"        Эл.Наименование = {field_expr(plans, base, 'Наименование')};")
        if (base, "Код") in plans:
            lines.append(f"        Эл.Код = {field_expr(plans, base, 'Код')};")
        else:
            lines.append("        Эл.Код = Строка(Сч);")
        lines.append("        Эл.Записать();")
        lines.append(f"        Массив_{name}.Добавить(Эл.Ссылка);")
        lines.append("    КонецЦикла;")
        lines.append("")

    # Заполнение реквизитов справочников.
    for c in objects["catalog"]:
        name = c["name"]
        base = ("catalog", name)
        attrs = [a for a in c["attrs"] if a["name"] not in ("Наименование", "Код", "Ссылка", "ПометкаУдаления", "ЭтоГруппа", "Родитель")]
        if not attrs:
            continue
        lines.append(f"    Для Сч = 1 По 6 Цикл")
        lines.append(f"        Эл = Массив_{name}[Сч - 1].ПолучитьОбъект();")
        for a in attrs:
            if a["kind"] == "ref":
                lines.append(f"        Эл.{a['name']} = {ref_expr(a['target'])};")
            else:
                lines.extend(assignment_line("Эл", a["name"], base, a["name"], plans))
        lines.append("        Эл.Записать();")
        lines.append("    КонецЦикла;")
        lines.append("")

    # Документы.
    for d in objects["document"]:
        name = d["name"]
        base = ("document", name)
        lines.append(f"    Для Сч = 1 По 8 Цикл")
        lines.append(f"        Док = Документы.{name}.СоздатьДокумент();")
        lines.append(f"        Док.Дата = {field_expr(plans, base, 'Дата')};")
        lines.append("        Док.Номер = Строка(Сч);")
        for a in d["attrs"]:
            if a["kind"] == "ref":
                if d["name"] == "НазначениеНаРоль" and a["name"] == "Роль":
                    lines.append(f"        Док.{a['name']} = Массив_Роли[0];")
                elif d["name"] == "ЗаявкаНаРесурс" and a["name"] == "Процесс":
                    lines.append(f"        Док.{a['name']} = Массив_Процессы[Цел((Сч - 1) / 4)];")
                elif d["name"] == "УчастиеВТурнире" and a["name"] == "Шахматист":
                    lines.append(f"        Док.{a['name']} = Массив_Шахматисты[0];")
                elif d["name"] == "Лечение" and a["name"] == "Пациент":
                    lines.append(f"        Док.{a['name']} = Массив_Пациенты[0];")
                elif d["name"] == "Поставка" and a["name"] == "Поставщик":
                    lines.append(f"        Док.{a['name']} = Массив_Поставщики[0];")
                elif d["name"] == "Результат" and a["name"] == "Спортсмен":
                    lines.append(f"        Док.{a['name']} = Массив_Спортсмены[0];")
                elif d["name"] == "ПосещениеПорта" and a["name"] == "Порт":
                    lines.append("        Док.Порт = Массив_Порты[?(Сч = 1, 1, (Сч - 1) % 6)];")
                else:
                    lines.append(f"        Док.{a['name']} = {ref_expr(a['target'])};")
            else:
                lines.extend(assignment_line("Док", a["name"], base, a["name"], plans))
        # Табличные части.
        for ts in d["tabulars"]:
            base_ts = ("ts", name, ts["name"])
            lines.append(f"        ТЧ = Док.{ts['name']};")
            lines.append("        Для СчТ = 1 По 4 Цикл")
            lines.append("            НоваяСтрока = ТЧ.Добавить();")
            for a in ts["attrs"]:
                if a["kind"] == "ref":
                    lines.append(f"            НоваяСтрока.{a['name']} = {ref_expr(a['target'], 'СчТ')};")
                else:
                    lines.extend(assignment_line("НоваяСтрока", a["name"], base_ts, a["name"], plans, "СчТ", "            "))
            lines.append("        КонецЦикла;")
        lines.append("        Док.Записать();")
        lines.append("    КонецЦикла;")
        lines.append("")

    # Регистры сведений.
    for r in objects["register"]:
        name = r["name"]
        base = ("register", name)
        dims = r["dims"]
        lines.append("    Сч = 0;")
        indent = "    "
        loop_vars = []
        for idx, dim in enumerate(dims):
            v = f"Инд{idx + 1}"
            loop_vars.append(v)
            lines.append(f"{indent}Для {v} = 0 По {6 - 1} Цикл")
            indent += "    "
        if name == "Противопоказания":
            lines.append(f"{indent}Если Инд1 = 0 Тогда")
            lines.append(f"{indent}    Продолжить;")
            lines.append(f"{indent}КонецЕсли;")
        lines.append(f"{indent}Сч = Сч + 1;")
        lines.append(f"{indent}МЗ = РегистрыСведений.{name}.СоздатьМенеджерЗаписи();")
        for idx, dim in enumerate(dims):
            v = loop_vars[idx]
            if dim["kind"] == "ref":
                lines.append(f"{indent}МЗ.{dim['name']} = Массив_{dim['target']}[{v}];")
            elif dim["kind"] == "string":
                arr_name_dim = value_array_name(base, dim["name"])
                lines.append(f"{indent}МЗ.{dim['name']} = {arr_name_dim}[{v} % {arr_name_dim}.Количество()];")
        for res in r["resources"]:
            if res["kind"] == "date" and res["name"] == "СрокГодности":
                lines.append(f"{indent}Если Сч % 5 = 1 Тогда")
                lines.append(f"{indent}    МЗ.{res['name']} = ТекущаяДата() + 10 * 86400;")
                arr_name_res = value_array_name(base, res["name"])
                lines.append(f"{indent}Иначе")
                lines.append(f"{indent}    МЗ.{res['name']} = {arr_name_res}[(Сч - 1) % {arr_name_res}.Количество()];")
                lines.append(f"{indent}КонецЕсли;")
            else:
                lines.extend(assignment_line("МЗ", res["name"], base, res["name"], plans, "Сч", indent))
        lines.append(f"{indent}МЗ.Записать();")
        for _ in dims:
            indent = indent[:-4]
            lines.append(f"{indent}КонецЦикла;")
        lines.append("")

    lines.append("    Возврат \"Демо-данные заполнены\";")
    lines.append("")
    lines.append("КонецФункции")
    lines.append("")
    lines.append("#КонецОбласти")
    return "\n".join(lines) + "\n"


def bsl_multiline(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    lines = text.split("\n")
    if len(lines) == 1:
        return bsl_str(lines[0])
    out = ['"' + lines[0].replace('"', '""')]
    for line in lines[1:]:
        out.append("|" + line.replace('"', '""'))
    out[-1] += '"'
    return "\n".join(out)


def generate_queries_module(ticket, objects=None):
    tab_names = set()
    if objects:
        for doc in objects.get("document", []):
            for tab in doc.get("tabulars", []):
                tab_names.add(tab["name"])
    lines = []
    lines.append("#Область ПрограммныйИнтерфейс")
    lines.append("")
    lines.append("Функция СписокЗапросов() Экспорт")
    lines.append("")
    lines.append("    Запросы = Новый Массив;")
    for i, (name, query) in enumerate(ticket["queries"], 1):
        lines.append("    Запрос = Новый Структура;")
        lines.append(f"    Запрос.Вставить(\"Номер\", {i});")
        lines.append(f"    Запрос.Вставить(\"Название\", {bsl_str(name)});")
        # Если алиас табличной части совпадает с её именем, 1С ругается
        # на неоднозначность поля (например, «Состав.Ссылка»).
        for tab_name in sorted(tab_names):
            if re.search(r"\bКАК\s+" + re.escape(tab_name) + r"\b", query, re.IGNORECASE):
                new_alias = "Строки" + tab_name
                query = re.sub(r"(\bКАК\s+)" + re.escape(tab_name) + r"\b", r"\1" + new_alias, query, flags=re.IGNORECASE)
                query = re.sub(r"(?<![.\w])" + re.escape(tab_name) + r"\.", new_alias + ".", query)
        query = query.replace("ТЕКУЩАЯДАТА()", "&ТекущаяДата")
        query = query.replace("ТЕКУЩАЯ_ДАТА()", "&ТекущаяДата")
        # В языке запросов 1С незаполненная дата — это не NULL, а ДАТАВРЕМЯ(1,1,1).
        query = re.sub(
            r"((?:[\wА-Яа-яЁё]+\.)*(?:ДатаВозврата|ДатаСнятия|РеальнаяДата|ДатаОплаты|ДатаОтмены))\s+ЕСТЬ\s+NULL",
            r"\1 = ДАТАВРЕМЯ(1, 1, 1)",
            query,
        )
        lines.append("    Запрос.Вставить(\"Текст\", " + bsl_multiline(query) + ");")
        lines.append("    Запросы.Добавить(Запрос);")
    lines.append("    Возврат Запросы;")
    lines.append("")
    lines.append("КонецФункции")
    lines.append("")
    lines.append("Функция ОписаниеВыборок() Экспорт")
    lines.append("")
    lines.append("    Строки = Новый Массив;")
    lines.append("    Для Каждого Запрос Из СписокЗапросов() Цикл")
    lines.append("        Строки.Добавить(Формат(Запрос.Номер, \"ЧГ=0\") + \". \" + Запрос.Название);")
    lines.append("    КонецЦикла;")
    lines.append("    Возврат СтрСоединить(Строки, Символы.ПС);")
    lines.append("")
    lines.append("КонецФункции")
    lines.append("")
    lines.append("#КонецОбласти")
    lines.append("")
    lines.append("#Область СлужебныеПроцедурыИФункции")
    lines.append("")
    lines.append("Функция НайтиЗапрос(НомерЗапроса)")
    lines.append("")
    lines.append("    Для Каждого Запрос Из СписокЗапросов() Цикл")
    lines.append("        Если Запрос.Номер = НомерЗапроса Тогда")
    lines.append("            Возврат Запрос;")
    lines.append("        КонецЕсли;")
    lines.append("    КонецЦикла;")
    lines.append("    Возврат Неопределено;")
    lines.append("")
    lines.append("КонецФункции")
    lines.append("")
    lines.append("Процедура ВывестиРезультат(ТабДок, Запрос, Результат)")
    lines.append("")
    lines.append("    ТабДок.Очистить();")
    lines.append("    Область = ТабДок.Область(1, 1, 1, 1);")
    lines.append("    Область.Текст = \"Выборка \" + Формат(Запрос.Номер, \"ЧГ=0\") + \". \" + Запрос.Название;")
    lines.append("    Область.Шрифт = Новый Шрифт(, 12, Истина);")
    lines.append("    НомерКолонки = 0;")
    lines.append("    Для Каждого Колонка Из Результат.Колонки Цикл")
    lines.append("        НомерКолонки = НомерКолонки + 1;")
    lines.append("        Область = ТабДок.Область(2, НомерКолонки, 2, НомерКолонки);")
    lines.append("        Область.Текст = Колонка.Заголовок;")
    lines.append("        Область.Шрифт = Новый Шрифт(, , Истина);")
    lines.append("    КонецЦикла;")
    lines.append("    НомерСтроки = 2;")
    lines.append("    Выборка = Результат.Выбрать();")
    lines.append("    Пока Выборка.Следующий() Цикл")
    lines.append("        НомерСтроки = НомерСтроки + 1;")
    lines.append("        НомерКолонки = 0;")
    lines.append("        Для Каждого Колонка Из Результат.Колонки Цикл")
    lines.append("            НомерКолонки = НомерКолонки + 1;")
    lines.append("            Значение = Выборка[Колонка.Имя];")
    lines.append("            Если ТипЗнч(Значение) = Тип(\"Дата\") И Значение = Дата(1, 1, 1) Тогда")
    lines.append("                Текст = \"\";")
    lines.append("            Иначе")
    lines.append("                Текст = Строка(Значение);")
    lines.append("            КонецЕсли;")
    lines.append("            Область = ТабДок.Область(НомерСтроки, НомерКолонки, НомерСтроки, НомерКолонки);")
    lines.append("            Область.Текст = Текст;")
    lines.append("        КонецЦикла;")
    lines.append("    КонецЦикла;")
    lines.append("    Если НомерСтроки = 2 Тогда")
    lines.append("        ТабДок.Область(3, 1, 3, 1).Текст = \"Нет данных\";")
    lines.append("    КонецЕсли;")
    lines.append("    ТабДок.АвтоШиринаКолонок = Истина;")
    lines.append("")
    lines.append("КонецПроцедуры")
    lines.append("")
    lines.append("Функция ВыполнитьЗапросПоНомеру(НомерЗапроса, ТабДок = Неопределено)")
    lines.append("")
    lines.append("    Запрос = НайтиЗапрос(НомерЗапроса);")
    lines.append("    Если Запрос = Неопределено Тогда")
    lines.append("        ВызватьИсключение \"Не найден запрос № \" + Строка(НомерЗапроса);")
    lines.append("    КонецЕсли;")
    lines.append("    ЗапросОбъект = Новый Запрос;")
    lines.append("    ЗапросОбъект.Текст = Запрос.Текст;")
    lines.append("    ЗапросОбъект.УстановитьПараметр(\"ТекущаяДата\", ТекущаяДата());")
    lines.append("    Результат = ЗапросОбъект.Выполнить();")
    lines.append("    Если ТабДок <> Неопределено Тогда")
    lines.append("        ВывестиРезультат(ТабДок, Запрос, Результат);")
    lines.append("    КонецЕсли;")
    lines.append("    Возврат Результат;")
    lines.append("")
    lines.append("КонецФункции")
    lines.append("")
    lines.append("Функция Сформировать(НомерЗапроса) Экспорт")
    lines.append("")
    lines.append("    Запрос = НайтиЗапрос(НомерЗапроса);")
    lines.append("    Если Запрос = Неопределено Тогда")
    lines.append("        Запрос = СписокЗапросов()[0];")
    lines.append("    КонецЕсли;")
    lines.append("    ТабДок = Новый ТабличныйДокумент;")
    lines.append("    ВыполнитьЗапросПоНомеру(Запрос.Номер, ТабДок);")
    lines.append("    Результат = Новый Структура;")
    lines.append("    Результат.Вставить(\"ТабличныйДокумент\", ТабДок);")
    lines.append("    Результат.Вставить(\"Описание\", ОписаниеВыборок());")
    lines.append("    Результат.Вставить(\"Номер\", Запрос.Номер);")
    lines.append("    Возврат Результат;")
    lines.append("")
    lines.append("КонецФункции")
    lines.append("")
    lines.append("Функция ПроверитьВсеЗапросы() Экспорт")
    lines.append("")
    lines.append("    Строки = Новый Массив;")
    lines.append("    Строки.Добавить(\"Проверка запросов: \" + Строка(СписокЗапросов().Количество()));")
    lines.append("    Для Каждого Запрос Из СписокЗапросов() Цикл")
    lines.append("        Попытка")
    lines.append("            Результат = ВыполнитьЗапросПоНомеру(Запрос.Номер);")
    lines.append("            Количество = 0;")
    lines.append("            Выборка = Результат.Выбрать();")
    lines.append("            Пока Выборка.Следующий() Цикл")
    lines.append("                Количество = Количество + 1;")
    lines.append("            КонецЦикла;")
    lines.append("            Строки.Добавить(\"OK \" + Формат(Запрос.Номер, \"ЧГ=0\") + \" строк=\" + Строка(Количество) + \" | \" + Запрос.Название);")
    lines.append("        Исключение")
    lines.append("            Строки.Добавить(\"ERROR \" + Формат(Запрос.Номер, \"ЧГ=0\") + \" | \" + Запрос.Название + \" | \" + ПодробноеПредставлениеОшибки(ИнформацияОбОшибке()));")
    lines.append("        КонецПопытки;")
    lines.append("    КонецЦикла;")
    lines.append("    Возврат СтрСоединить(Строки, Символы.ПС);")
    lines.append("")
    lines.append("КонецФункции")
    lines.append("")
    lines.append("#КонецОбласти")
    return "\n".join(lines) + "\n"
