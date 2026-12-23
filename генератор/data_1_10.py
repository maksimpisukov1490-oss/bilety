# -*- coding: utf-8 -*-
# Билеты 1-10

TICKETS_1_10 = [
{
    "n": 1,
    "title": "Библиотека",
    "web": False,
    "tables": [
        """CREATE TABLE book (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author TEXT NOT NULL,
    title TEXT NOT NULL,
    year INTEGER,
    price REAL,
    copies_total INTEGER NOT NULL,
    annotation TEXT
);""",
        """CREATE TABLE reader (
    card_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT
);""",
        """CREATE TABLE loan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL REFERENCES book(id),
    card_no TEXT NOT NULL REFERENCES reader(card_no),
    issue_date DATE NOT NULL,
    return_date DATE,
    write_off INTEGER NOT NULL DEFAULT 0
);"""
    ],
    "relations": "book 1 — ∞ loan ∞ — 1 reader. Один экземпляр книги выдаётся одному читателю; запись loan фиксирует выдачу, возврат (return_date) и отметку о выбытии (write_off).",
    "queries": [
        ("Книга с наибольшим числом экземпляров «на полках»",
         """SELECT b.id, b.title,
       b.copies_total - COUNT(l.id) AS on_shelf
FROM book b
LEFT JOIN loan l
       ON l.book_id = b.id
      AND l.return_date IS NULL
      AND l.write_off = 0
GROUP BY b.id, b.title, b.copies_total
ORDER BY on_shelf DESC
LIMIT 1;"""),
        ("Читатели с задолженностью более 4 месяцев",
         """SELECT DISTINCT r.card_no, r.fio, b.title, l.issue_date
FROM reader r
JOIN loan l ON l.card_no = r.card_no
JOIN book b ON b.id = l.book_id
WHERE l.return_date IS NULL
  AND l.write_off = 0
  AND julianday('now') - julianday(l.issue_date) > 120;"""),
        ("Самая популярная книга весной 2025 года",
         """SELECT b.title, COUNT(*) AS loans_count
FROM loan l
JOIN book b ON b.id = l.book_id
WHERE l.issue_date BETWEEN '2025-03-01' AND '2025-05-31'
GROUP BY b.id, b.title
ORDER BY loans_count DESC
LIMIT 1;"""),
        ("Читатели, у которых на руках книги на сумму более 1000 руб.",
         """SELECT r.card_no, r.fio, SUM(b.price) AS total_price
FROM reader r
JOIN loan l ON l.card_no = r.card_no
JOIN book b ON b.id = l.book_id
WHERE l.return_date IS NULL
  AND l.write_off = 0
GROUP BY r.card_no, r.fio
HAVING SUM(b.price) > 1000;""")
    ],
},
{
    "n": 2,
    "title": "Изучение студентами дисциплин по выбору",
    "web": True,
    "tables": [
        """CREATE TABLE deanery (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT NOT NULL
);""",
        """CREATE TABLE study_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    specialty TEXT NOT NULL,
    deanery_id INTEGER REFERENCES deanery(id)
);""",
        """CREATE TABLE student (
    gradebook_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT,
    group_id INTEGER REFERENCES study_group(id)
);""",
        """CREATE TABLE discipline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    lecture_hours INTEGER DEFAULT 0,
    seminar_hours INTEGER DEFAULT 0,
    lab_hours INTEGER DEFAULT 0
);""",
        """CREATE TABLE enrollment (
    student_no TEXT REFERENCES student(gradebook_no),
    discipline_id INTEGER REFERENCES discipline(id),
    mark INTEGER,
    passed INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (student_no, discipline_id)
);"""
    ],
    "relations": "deanery 1 — ∞ study_group 1 — ∞ student; student ∞ — ∞ discipline через enrollment (отметка о сдаче: passed, mark).",
    "web_pages": [
        ("index.html", "Главная страница, меню разделов справочника."),
        ("students.php", "Список студентов, поиск по ФИО и группе, переход к карточке."),
        ("disciplines.php", "Список дисциплин с объёмом часов."),
        ("groups.php", "Список групп, специальностей и деканатов."),
        ("enrollment.php", "Ведомость: студент — дисциплина — оценка/сдача."),
        ("query.php", "Страница выполнения выборок с параметрами (дисциплина, студент).")
    ],
    "queries": [
        ("Студенты, изучающие заданную дисциплину и сдавшие её",
         """SELECT s.fio, s.gradebook_no, g.number AS group_number, e.mark
FROM enrollment e
JOIN student s ON s.gradebook_no = e.student_no
JOIN study_group g ON g.id = s.group_id
JOIN discipline d ON d.id = e.discipline_id
WHERE d.name = 'Базы данных'
  AND e.passed = 1;"""),
        ("Дисциплины заданного студента и их объём",
         """SELECT d.name,
       d.lecture_hours + d.seminar_hours + d.lab_hours AS total_hours,
       e.mark, e.passed
FROM enrollment e
JOIN discipline d ON d.id = e.discipline_id
WHERE e.student_no = 'ИС-21-01';"""),
        ("Список адресов деканатов",
         """SELECT DISTINCT name AS deanery, address
FROM deanery
ORDER BY name;"""),
        ("Дополнительно: студенты, сдавшие дисциплину на «отлично» (пример параметризованного запроса)",
         """SELECT s.fio, e.mark
FROM enrollment e
JOIN student s ON s.gradebook_no = e.student_no
WHERE e.discipline_id = 1
  AND e.passed = 1
  AND e.mark = 5;""")
    ],
},
{
    "n": 3,
    "title": "Кулинария",
    "web": False,
    "tables": [
        """CREATE TABLE dish (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    recipe TEXT,
    portion_weight REAL
);""",
        """CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    calories REAL,
    price REAL,
    unit TEXT
);""",
        """CREATE TABLE dish_product (
    dish_id INTEGER REFERENCES dish(id),
    product_id INTEGER REFERENCES product(id),
    qty REAL NOT NULL,
    add_order INTEGER NOT NULL,
    portions INTEGER NOT NULL DEFAULT 1,
    processing TEXT,
    PRIMARY KEY (dish_id, product_id)
);"""
    ],
    "relations": "dish ∞ — ∞ product через dish_product (количество, очерёдность добавления, число порций, предварительная обработка).",
    "queries": [
        ("Блюда, где овощи предварительно пассируются",
         """SELECT DISTINCT d.name
FROM dish d
JOIN dish_product dp ON dp.dish_id = d.id
JOIN product p ON p.id = dp.product_id
WHERE p.category = 'овощи'
  AND dp.processing = 'пассировка';"""),
        ("Названия блюд с калорийностью одной порции",
         """SELECT d.name,
       SUM(p.calories * dp.qty) / MAX(dp.portions) AS calories_per_portion
FROM dish d
JOIN dish_product dp ON dp.dish_id = d.id
JOIN product p ON p.id = dp.product_id
GROUP BY d.id, d.name;"""),
        ("Блюдо с наибольшим числом продуктов категории «пряность»",
         """SELECT d.name, COUNT(*) AS spices_count
FROM dish d
JOIN dish_product dp ON dp.dish_id = d.id
JOIN product p ON p.id = dp.product_id
WHERE p.category = 'пряность'
GROUP BY d.id, d.name
ORDER BY spices_count DESC
LIMIT 1;"""),
        ("Продукты первых блюд в порядке добавления",
         """SELECT d.name AS dish, p.name AS product, dp.add_order
FROM dish d
JOIN dish_product dp ON dp.dish_id = d.id
JOIN product p ON p.id = dp.product_id
WHERE d.category = 'первое блюдо'
ORDER BY d.name, dp.add_order;""")
    ],
},
{
    "n": 4,
    "title": "Справочная аптек",
    "web": True,
    "tables": [
        """CREATE TABLE pharmacy (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number INTEGER NOT NULL,
    specialization TEXT,
    district TEXT NOT NULL,
    phone TEXT
);""",
        """CREATE TABLE disease (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);""",
        """CREATE TABLE medicine (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    manufacturer TEXT,
    type TEXT,
    dosage TEXT,
    price REAL NOT NULL
);""",
        """CREATE TABLE pharmacy_medicine (
    pharmacy_id INTEGER REFERENCES pharmacy(id),
    medicine_id INTEGER REFERENCES medicine(id),
    quantity INTEGER NOT NULL DEFAULT 0,
    expiry_date DATE,
    PRIMARY KEY (pharmacy_id, medicine_id)
);""",
        """CREATE TABLE medicine_indication (
    medicine_id INTEGER REFERENCES medicine(id),
    disease_id INTEGER REFERENCES disease(id),
    PRIMARY KEY (medicine_id, disease_id)
);""",
        """CREATE TABLE medicine_contraindication (
    medicine_id INTEGER REFERENCES medicine(id),
    disease_id INTEGER REFERENCES disease(id),
    PRIMARY KEY (medicine_id, disease_id)
);"""
    ],
    "relations": "pharmacy ∞ — ∞ medicine через pharmacy_medicine (наличие, срок годности); medicine ∞ — ∞ disease через medicine_indication (показания) и medicine_contraindication (противопоказания).",
    "web_pages": [
        ("index.html", "Главное меню: аптеки, лекарства, болезни, выборки."),
        ("pharmacies.php", "Список аптек с районом и специализацией."),
        ("medicines.php", "Список лекарств с ценами и производителями."),
        ("medicine_card.php", "Карточка лекарства: показания и противопоказания."),
        ("query.php", "Выборки: болезнь по району, убытки аптеки, цены на анальгин, совместимость."),
    ],
    "queries": [
        ("Болезнь, которой чаще всего страдают жители района «Аврора» (по ассортименту аптек)",
         """SELECT d.name AS disease, COUNT(DISTINCT m.id) AS medicines_count
FROM pharmacy p
JOIN pharmacy_medicine pm ON pm.pharmacy_id = p.id
JOIN medicine m ON m.id = pm.medicine_id
JOIN medicine_indication mi ON mi.medicine_id = m.id
JOIN disease d ON d.id = mi.disease_id
WHERE p.district = 'Аврора'
GROUP BY d.id, d.name
ORDER BY medicines_count DESC
LIMIT 1;"""),
        ("Убытки аптеки № 7 от лекарств с истекающим в течение месяца сроком годности",
         """SELECT p.number AS pharmacy,
       SUM(pm.quantity * m.price) AS loss
FROM pharmacy p
JOIN pharmacy_medicine pm ON pm.pharmacy_id = p.id
JOIN medicine m ON m.id = pm.medicine_id
WHERE p.number = 7
  AND pm.expiry_date BETWEEN date('now') AND date('now', '+1 month');"""),
        ("Аптеки, где дешевле всего анальгин",
         """SELECT p.number AS pharmacy, p.district, m.price
FROM pharmacy p
JOIN pharmacy_medicine pm ON pm.pharmacy_id = p.id
JOIN medicine m ON m.id = pm.medicine_id
WHERE LOWER(m.name) = 'анальгин'
ORDER BY m.price ASC, p.number;"""),
        ("Лекарства, подходящие больному с болезнями «цирроз печени» и «ветрянка» одновременно",
         """SELECT m.name, m.type, m.dosage, m.price
FROM medicine m
WHERE m.id IN (
        SELECT mi.medicine_id
        FROM medicine_indication mi
        JOIN disease d ON d.id = mi.disease_id
        WHERE d.name IN ('цирроз печени', 'ветрянка')
    )
  AND NOT EXISTS (
        SELECT 1
        FROM medicine_contraindication mc
        JOIN disease d ON d.id = mc.disease_id
        WHERE mc.medicine_id = m.id
          AND d.name IN ('цирроз печени', 'ветрянка')
    );""")
    ],
},
{
    "n": 5,
    "title": "Театр",
    "web": False,
    "tables": [
        """CREATE TABLE actor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    title TEXT,
    amplua TEXT,
    gender TEXT
);""",
        """CREATE TABLE play (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL
);""",
        """CREATE TABLE role (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    role_type TEXT,
    play_id INTEGER REFERENCES play(id)
);""",
        """CREATE TABLE director (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL
);""",
        """CREATE TABLE cast_assignment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id INTEGER REFERENCES actor(id),
    role_id INTEGER REFERENCES role(id),
    director_id INTEGER REFERENCES director(id),
    cast_no INTEGER,
    appoint_date DATE,
    dismiss_date DATE
);"""
    ],
    "relations": "play 1 — ∞ role 1 — ∞ cast_assignment ∞ — 1 actor; cast_assignment ∞ — 1 director. На одну роль назначаются разные актёры; период работы задают appoint_date и dismiss_date.",
    "queries": [
        ("Любимый актёр режиссёра Михалкова",
         """SELECT a.fio, COUNT(*) AS roles_count
FROM cast_assignment ca
JOIN actor a ON a.id = ca.actor_id
JOIN director d ON d.id = ca.director_id
WHERE d.fio LIKE '%Михалков%'
GROUP BY a.id, a.fio
ORDER BY roles_count DESC
LIMIT 1;"""),
        ("Актёры, у которых более 50% ролей назывались «кушать подано»",
         """SELECT a.fio,
       COUNT(*) AS total_roles,
       SUM(CASE WHEN r.name = 'кушать подано' THEN 1 ELSE 0 END) AS role_kpd
FROM cast_assignment ca
JOIN actor a ON a.id = ca.actor_id
JOIN role r ON r.id = ca.role_id
GROUP BY a.id, a.fio
HAVING SUM(CASE WHEN r.name = 'кушать подано' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) > 0.5;"""),
        ("Пьесы, в которых исполнители главных ролей менялись более 3 раз",
         """SELECT p.title, COUNT(DISTINCT ca.actor_id) AS lead_actors
FROM play p
JOIN role r ON r.play_id = p.id
JOIN cast_assignment ca ON ca.role_id = r.id
WHERE r.role_type = 'главная'
GROUP BY p.id, p.title
HAVING COUNT(DISTINCT ca.actor_id) > 3;"""),
        ("Актёры, находящиеся в «творческом простое» с начала 2023 г.",
         """SELECT a.fio
FROM actor a
WHERE EXISTS (
        SELECT 1 FROM cast_assignment ca
        WHERE ca.actor_id = a.id
          AND (ca.dismiss_date IS NULL OR ca.dismiss_date < '2023-01-01')
      )
  AND NOT EXISTS (
        SELECT 1 FROM cast_assignment ca
        WHERE ca.actor_id = a.id
          AND (ca.dismiss_date IS NULL OR ca.dismiss_date >= '2023-01-01')
      );""")
    ],
},
{
    "n": 6,
    "title": "Научные конференции",
    "web": True,
    "tables": [
        """CREATE TABLE scientist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    organization TEXT,
    country TEXT,
    degree TEXT
);""",
        """CREATE TABLE conference (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    place TEXT,
    date DATE NOT NULL
);""",
        """CREATE TABLE participation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scientist_id INTEGER REFERENCES scientist(id),
    conference_id INTEGER REFERENCES conference(id),
    participation_type TEXT,
    topic TEXT,
    published INTEGER NOT NULL DEFAULT 0
);"""
    ],
    "relations": "scientist ∞ — ∞ conference через participation (тип участия, тема доклада, признак публикации).",
    "web_pages": [
        ("index.html", "Главное меню справочника конференций."),
        ("scientists.php", "Учёные: организация, страна, учёная степень."),
        ("conferences.php", "Конференции: место, дата."),
        ("participation.php", "Участие: учёный — конференция — доклад — публикация."),
        ("query.php", "Страница выборок: публикации за 2024 г., неопубликованные материалы, доктора наук, страны.")
    ],
    "queries": [
        ("Учёные, имевшие публикации в 2024 г., и число публикаций",
         """SELECT s.name, COUNT(*) AS publications
FROM participation p
JOIN scientist s ON s.id = p.scientist_id
JOIN conference c ON c.id = p.conference_id
WHERE p.published = 1
  AND strftime('%Y', c.date) = '2024'
GROUP BY s.id, s.name
ORDER BY publications DESC;"""),
        ("Конференции, материалы которых не опубликованы",
         """SELECT c.name, c.place, c.date
FROM conference c
WHERE NOT EXISTS (
        SELECT 1 FROM participation p
        WHERE p.conference_id = c.id AND p.published = 1
      );"""),
        ("Конференция, в которой участвовало больше всего докторов наук",
         """SELECT c.name, COUNT(DISTINCT s.id) AS doctors
FROM conference c
JOIN participation p ON p.conference_id = c.id
JOIN scientist s ON s.id = p.scientist_id
WHERE s.degree LIKE '%доктор%'
GROUP BY c.id, c.name
ORDER BY doctors DESC
LIMIT 1;"""),
        ("Конференции с указанием числа представленных стран",
         """SELECT c.name, COUNT(DISTINCT s.country) AS countries_count
FROM conference c
LEFT JOIN participation p ON p.conference_id = c.id
LEFT JOIN scientist s ON s.id = p.scientist_id
GROUP BY c.id, c.name
ORDER BY c.date;""")
    ],
},
{
    "n": 7,
    "title": "Авторемонтные мастерские",
    "web": False,
    "tables": [
        """CREATE TABLE owner (
    license_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT
);""",
        """CREATE TABLE car (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    brand TEXT NOT NULL,
    power INTEGER,
    year INTEGER,
    color TEXT,
    owner_license TEXT REFERENCES owner(license_no)
);""",
        """CREATE TABLE mechanic (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT,
    grade INTEGER
);""",
        """CREATE TABLE workshop (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    phone TEXT
);""",
        """CREATE TABLE repair_order (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    car_id INTEGER REFERENCES car(id),
    mechanic_id INTEGER REFERENCES mechanic(id),
    workshop_id INTEGER REFERENCES workshop(id),
    cost REAL,
    issue_date DATE,
    category TEXT,
    plan_end DATE,
    fact_end DATE
);"""
    ],
    "relations": "owner 1 — ∞ car 1 — ∞ repair_order ∞ — 1 mechanic; repair_order ∞ — 1 workshop. Наряд связывает автомобиль, механика и мастерскую.",
    "queries": [
        ("Механик, который чаще всех работает с довоенными автомобилями",
         """SELECT m.fio, COUNT(*) AS orders_count
FROM repair_order ro
JOIN car c ON c.id = ro.car_id
JOIN mechanic m ON m.id = ro.mechanic_id
WHERE c.year < 1946
GROUP BY m.id, m.fio
ORDER BY orders_count DESC
LIMIT 1;"""),
        ("Случаи задержки ремонта автомобилей «Мерседес-600»",
         """SELECT ro.id, c.number, c.brand, ro.plan_end, ro.fact_end
FROM repair_order ro
JOIN car c ON c.id = ro.car_id
WHERE c.brand = 'Мерседес-600'
  AND (ro.fact_end > ro.plan_end
       OR (ro.fact_end IS NULL AND ro.plan_end < date('now')));"""),
        ("Владельцы, которых всегда обслуживает один и тот же механик",
         """SELECT o.fio AS owner_fio, m.fio AS mechanic_fio
FROM repair_order ro
JOIN car c ON c.id = ro.car_id
JOIN owner o ON o.license_no = c.owner_license
JOIN mechanic m ON m.id = ro.mechanic_id
GROUP BY o.license_no, o.fio, m.id, m.fio
HAVING COUNT(DISTINCT ro.mechanic_id) = 1
   AND COUNT(DISTINCT c.id) = (SELECT COUNT(DISTINCT c2.id)
                               FROM car c2
                               JOIN repair_order ro2 ON ro2.car_id = c2.id
                               WHERE c2.owner_license = o.license_no);"""),
        ("Для каждой категории работ — механик какого разряда назначается чаще всего",
         """WITH stats AS (
    SELECT ro.category, m.grade, COUNT(*) AS cnt,
           ROW_NUMBER() OVER (PARTITION BY ro.category ORDER BY COUNT(*) DESC, m.grade DESC) AS rn
    FROM repair_order ro
    JOIN mechanic m ON m.id = ro.mechanic_id
    GROUP BY ro.category, m.grade
)
SELECT category, grade AS most_frequent_grade, cnt
FROM stats
WHERE rn = 1;""")
    ],
},
{
    "n": 8,
    "title": "Договорная деятельность организации",
    "web": True,
    "tables": [
        """CREATE TABLE employee (
    tab_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    position TEXT
);""",
        """CREATE TABLE work (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    labor_intensity REAL,
    completion_date DATE
);""",
        """CREATE TABLE assignment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    work_code TEXT REFERENCES work(code),
    tab_no TEXT REFERENCES employee(tab_no),
    issue_date DATE,
    labor_intensity REAL,
    plan_end DATE,
    fact_end DATE
);"""
    ],
    "relations": "work ∞ — ∞ employee через assignment (дата выдачи поручения, трудоёмкость, плановая и реальная даты окончания).",
    "web_pages": [
        ("index.html", "Главное меню: работы, сотрудники, поручения, выборки."),
        ("works.php", "Справочник работ: шифр, название, трудоёмкость, дата завершения."),
        ("employees.php", "Справочник сотрудников: ФИО, должность, табельный номер."),
        ("assignments.php", "Поручения: работа — сотрудник — сроки — трудоёмкость."),
        ("query.php", "Выборки по срокам, загрузке сотрудника, выполнению работ, должностям.")
    ],
    "queries": [
        ("Работы 2024 г., по которым плановые сроки превышают дату завершения работы",
         """SELECT DISTINCT w.code, w.name, w.completion_date, a.plan_end
FROM work w
JOIN assignment a ON a.work_code = w.code
WHERE strftime('%Y', w.completion_date) = '2024'
  AND a.plan_end > w.completion_date;"""),
        ("Общее количество работ на сотруднике весной 2024 г.",
         """SELECT COUNT(DISTINCT a.work_code) AS works_count
FROM assignment a
WHERE a.tab_no = 'Т-001'
  AND a.issue_date BETWEEN '2024-03-01' AND '2024-05-31';"""),
        ("Работы, выполненные к дате завершения не более чем наполовину",
         """SELECT w.code, w.name,
       SUM(CASE WHEN a.fact_end IS NOT NULL AND a.fact_end <= w.completion_date
                THEN a.labor_intensity ELSE 0 END) * 1.0 / SUM(a.labor_intensity) AS done_share
FROM work w
JOIN assignment a ON a.work_code = w.code
GROUP BY w.code, w.name
HAVING SUM(CASE WHEN a.fact_end IS NOT NULL AND a.fact_end <= w.completion_date
                THEN a.labor_intensity ELSE 0 END) * 1.0 / SUM(a.labor_intensity) <= 0.5;"""),
        ("Должностной состав сотрудников, выполняющих работу «проект Гелиограф»",
         """SELECT DISTINCT e.position
FROM assignment a
JOIN work w ON w.code = a.work_code
JOIN employee e ON e.tab_no = a.tab_no
WHERE w.name = 'проект Гелиограф';""")
    ],
},
{
    "n": 9,
    "title": "Городской транспорт",
    "web": False,
    "tables": [
        """CREATE TABLE transport_type (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    avg_speed REAL NOT NULL,
    fleet_count INTEGER,
    fare REAL NOT NULL
);""",
        """CREATE TABLE route (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    stops_count INTEGER,
    cars_on_route INTEGER,
    passengers_per_day INTEGER,
    transport_type_id INTEGER REFERENCES transport_type(id),
    start_point TEXT,
    end_point TEXT,
    distance REAL
);"""
    ],
    "relations": "transport_type 1 — ∞ route: один вид транспорта имеет несколько маршрутов с разными пунктами и расстоянием.",
    "queries": [
        ("Оптимальный по времени маршрут между пунктами «Холодная Гора» и «Парк»",
         """SELECT r.number, tt.name AS transport,
       r.distance / tt.avg_speed AS travel_time
FROM route r
JOIN transport_type tt ON tt.id = r.transport_type_id
WHERE r.start_point = 'Холодная Гора'
  AND r.end_point = 'Парк'
ORDER BY travel_time ASC
LIMIT 1;"""),
        ("Среднее время ожидания на остановке троллейбуса № 54",
         """SELECT AVG((2.0 * r.distance / tt.avg_speed) / r.cars_on_route / 2.0) AS avg_wait_hours
FROM route r
JOIN transport_type tt ON tt.id = r.transport_type_id
WHERE tt.name = 'троллейбус'
  AND r.number = '54';"""),
        ("Маршруты трамваев в порядке убывания протяжённости",
         """SELECT r.number, r.start_point, r.end_point, r.distance
FROM route r
JOIN transport_type tt ON tt.id = r.transport_type_id
WHERE tt.name = 'трамвай'
ORDER BY r.distance DESC;"""),
        ("Ежедневные денежные поступления по всем видам транспорта",
         """SELECT tt.name AS transport,
       tt.fare * SUM(COALESCE(r.passengers_per_day, 0)) AS daily_revenue
FROM transport_type tt
LEFT JOIN route r ON r.transport_type_id = tt.id
GROUP BY tt.id, tt.name;""")
    ],
},
]
