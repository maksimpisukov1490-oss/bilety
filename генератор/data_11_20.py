# -*- coding: utf-8 -*-
# Билеты 11-20

TICKETS_11_20 = [
{
    "n": 10,
    "title": "Аэропорт",
    "web": True,
    "tables": [
        """CREATE TABLE aircraft (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    type TEXT NOT NULL,
    seats INTEGER NOT NULL,
    speed REAL NOT NULL
);""",
        """CREATE TABLE route (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    distance REAL NOT NULL,
    departure_point TEXT NOT NULL,
    destination_point TEXT NOT NULL
);""",
        """CREATE TABLE flight (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_number TEXT NOT NULL,
    aircraft_id INTEGER REFERENCES aircraft(id),
    route_id INTEGER REFERENCES route(id),
    departure_datetime DATETIME NOT NULL,
    arrival_datetime DATETIME,
    tickets_sold INTEGER NOT NULL DEFAULT 0
);"""
    ],
    "relations": "aircraft ∞ — ∞ route через flight (рейс: борт, маршрут, дата/время вылета и прилёта, проданные билеты).",
    "web_pages": [
        ("index.html", "Главное меню: самолёты, маршруты, рейсы, выборки."),
        ("aircrafts.php", "Список самолётов: номер, тип, число мест, скорость."),
        ("routes.php", "Список маршрутов: расстояние, пункт вылета и назначения."),
        ("flights.php", "Рейсы: номер, борт, маршрут, дата/время, проданные билеты."),
        ("query.php", "Выборки: время полёта, популярный тип, недозаполненные рейсы, свободные места.")
    ],
    "queries": [
        ("Среднее расчётное время полёта SSJ 100-95 по маршруту Псков — Москва",
         """SELECT AVG(r.distance / a.speed) AS avg_flight_time_hours
FROM flight f
JOIN aircraft a ON a.id = f.aircraft_id
JOIN route r ON r.id = f.route_id
WHERE a.type = 'Sukhoi Superjet 100-95'
  AND r.departure_point = 'Псков'
  AND r.destination_point = 'Москва';"""),
        ("Марка самолёта, которая чаще всего летает по маршруту Москва — Сочи",
         """SELECT a.type, COUNT(*) AS flights_count
FROM flight f
JOIN aircraft a ON a.id = f.aircraft_id
JOIN route r ON r.id = f.route_id
WHERE r.departure_point = 'Москва'
  AND r.destination_point = 'Сочи'
GROUP BY a.type
ORDER BY flights_count DESC
LIMIT 1;"""),
        ("Маршрут(ы), по которым чаще всего летают рейсы, заполненные менее чем на 70%",
         """SELECT r.number, r.departure_point || ' — ' || r.destination_point AS route_name,
       COUNT(*) AS low_load_flights
FROM flight f
JOIN route r ON r.id = f.route_id
JOIN aircraft a ON a.id = f.aircraft_id
WHERE f.tickets_sold < 0.7 * a.seats
GROUP BY r.id, r.number, r.departure_point, r.destination_point
ORDER BY low_load_flights DESC;"""),
        ("Свободные места на рейс № A4 7138 31 декабря 2025 г.",
         """SELECT f.flight_number, f.departure_datetime,
       a.seats - f.tickets_sold AS free_seats
FROM flight f
JOIN aircraft a ON a.id = f.aircraft_id
WHERE f.flight_number = 'A4 7138'
  AND date(f.departure_datetime) = '2025-12-31';""")
    ],
},
{
    "n": 11,
    "title": "Учебная часть",
    "web": False,
    "tables": [
        """CREATE TABLE study_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    course INTEGER,
    students_count INTEGER,
    total_hours INTEGER
);""",
        """CREATE TABLE teacher (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL
);""",
        """CREATE TABLE discipline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    hours INTEGER
);""",
        """CREATE TABLE exam_event (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id INTEGER REFERENCES study_group(id),
    discipline_id INTEGER REFERENCES discipline(id),
    teacher_id INTEGER REFERENCES teacher(id),
    control_type TEXT NOT NULL,
    event_date DATE NOT NULL
);"""
    ],
    "relations": "study_group ∞ — ∞ discipline через exam_event; teacher 1 — ∞ exam_event. Вид контроля: «зачёт» или «экзамен», дата события.",
    "queries": [
        ("Продолжительность сессии для каждой группы",
         """SELECT g.code,
       MIN(e.event_date) AS first_exam,
       MAX(e.event_date) AS last_exam,
       CAST(julianday(MAX(e.event_date)) - julianday(MIN(e.event_date)) AS INTEGER) + 1 AS days
FROM study_group g
JOIN exam_event e ON e.group_id = g.id
GROUP BY g.id, g.code;"""),
        ("Преподаватель, принявший экзамены у наибольшего числа студентов",
         """SELECT t.fio, SUM(g.students_count) AS students_on_exams
FROM exam_event e
JOIN teacher t ON t.id = e.teacher_id
JOIN study_group g ON g.id = e.group_id
WHERE e.control_type = 'экзамен'
GROUP BY t.id, t.fio
ORDER BY students_on_exams DESC
LIMIT 1;"""),
        ("Доля дисциплин каждой категории от общего объёма для группы 303ИС",
         """SELECT d.category,
       SUM(d.hours) AS category_hours,
       ROUND(SUM(d.hours) * 100.0 / (SELECT SUM(d2.hours)
                                      FROM exam_event e2
                                      JOIN discipline d2 ON d2.id = e2.discipline_id
                                      JOIN study_group g2 ON g2.id = e2.group_id
                                      WHERE g2.code = '303ИС'), 2) AS percent
FROM exam_event e
JOIN discipline d ON d.id = e.discipline_id
JOIN study_group g ON g.id = e.group_id
WHERE g.code = '303ИС'
GROUP BY d.category;"""),
        ("Группы, сдающие два экзамена в один день",
         """SELECT g.code, e.event_date, COUNT(*) AS exams_count
FROM exam_event e
JOIN study_group g ON g.id = e.group_id
WHERE e.control_type = 'экзамен'
GROUP BY g.id, g.code, e.event_date
HAVING COUNT(*) > 1;""")
    ],
},
{
    "n": 12,
    "title": "Операционная система",
    "web": True,
    "tables": [
        """CREATE TABLE process (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    priority INTEGER,
    class TEXT NOT NULL,
    owner_id INTEGER
);""",
        """CREATE TABLE resource (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL
);""",
        """CREATE TABLE allocation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    process_id INTEGER REFERENCES process(id),
    resource_id INTEGER REFERENCES resource(id),
    requested INTEGER NOT NULL,
    allocated INTEGER NOT NULL DEFAULT 0
);"""
    ],
    "relations": "process ∞ — ∞ resource через allocation (запрошенное и выделенное количество). Классы процессов по убыванию приоритета: критический, серверный, нормальный, запасной.",
    "web_pages": [
        ("index.html", "Главное меню: процессы, ресурсы, распределение, выборки."),
        ("processes.php", "Процессы: имя, приоритет, класс, владелец."),
        ("resources.php", "Ресурсы: название, количество, цена за единицу."),
        ("allocations.php", "Заявки: процесс — ресурс — запрошено/выделено."),
        ("query.php", "Выборки: превышение возможностей, очередь к файлу, приоритеты, «аппетиты» владельцев.")
    ],
    "queries": [
        ("Процессы с запросами, превышающими возможности системы",
         """SELECT p.name AS process, p.class, r.name AS resource,
       a.requested, r.quantity
FROM allocation a
JOIN process p ON p.id = a.process_id
JOIN resource r ON r.id = a.resource_id
WHERE a.requested > r.quantity;"""),
        ("Очередь к ресурсу «файл data1» в порядке убывания приоритетов",
         """SELECT p.name AS process, p.class, p.priority, a.requested, a.allocated
FROM allocation a
JOIN process p ON p.id = a.process_id
JOIN resource r ON r.id = a.resource_id
WHERE r.name = 'файл data1'
  AND a.allocated < a.requested
ORDER BY CASE p.class
            WHEN 'критический' THEN 4
            WHEN 'серверный' THEN 3
            WHEN 'нормальный' THEN 2
            ELSE 1
         END DESC,
         p.priority DESC;"""),
        ("Ресурсы, в очередях к которым есть процессы с приоритетом выше владельцев ресурса",
         """SELECT DISTINCT r.name AS resource
FROM allocation q
JOIN process pq ON pq.id = q.process_id
JOIN resource r ON r.id = q.resource_id
WHERE q.allocated < q.requested
  AND EXISTS (
      SELECT 1
      FROM allocation o
      JOIN process po ON po.id = o.process_id
      WHERE o.resource_id = q.resource_id
        AND o.allocated > 0
        AND (CASE pq.class
                WHEN 'критический' THEN 4
                WHEN 'серверный' THEN 3
                WHEN 'нормальный' THEN 2
                ELSE 1
             END) >
            (CASE po.class
                WHEN 'критический' THEN 4
                WHEN 'серверный' THEN 3
                WHEN 'нормальный' THEN 2
                ELSE 1
             END)
  );"""),
        ("Владелец с самыми большими «аппетитами» в ценовом выражении",
         """SELECT p.owner_id, SUM(a.requested * r.price) AS total_requested_value
FROM allocation a
JOIN process p ON p.id = a.process_id
JOIN resource r ON r.id = a.resource_id
GROUP BY p.owner_id
ORDER BY total_requested_value DESC
LIMIT 1;""")
    ],
},
{
    "n": 13,
    "title": "География",
    "web": False,
    "tables": [
        """CREATE TABLE country (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    region TEXT,
    capital TEXT,
    area REAL,
    developed INTEGER,
    total_population INTEGER
);""",
        """CREATE TABLE nationality (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    language TEXT,
    total_population INTEGER
);""",
        """CREATE TABLE country_nationality (
    country_id INTEGER REFERENCES country(id),
    nationality_id INTEGER REFERENCES nationality(id),
    population INTEGER NOT NULL,
    PRIMARY KEY (country_id, nationality_id)
);"""
    ],
    "relations": "country ∞ — ∞ nationality через country_nationality (численность национальности в стране).",
    "queries": [
        ("Государственные языки Китая (язык, на котором говорит не менее 20% населения)",
         """SELECT n.language,
       ROUND(SUM(cn.population) * 100.0 / c.total_population, 2) AS percent
FROM country c
JOIN country_nationality cn ON cn.country_id = c.id
JOIN nationality n ON n.id = cn.nationality_id
WHERE c.name = 'Китай'
GROUP BY n.language, c.total_population
HAVING SUM(cn.population) * 100.0 / c.total_population >= 20;"""),
        ("Численность населения по всем странам",
         """SELECT c.name, COALESCE(SUM(cn.population), 0) AS population
FROM country c
LEFT JOIN country_nationality cn ON cn.country_id = c.id
GROUP BY c.id, c.name
ORDER BY population DESC;"""),
        ("Столица страны, где проживает больше всего представителей национальности «светлый эльф»",
         """SELECT c.capital, c.name, cn.population
FROM country_nationality cn
JOIN country c ON c.id = cn.country_id
JOIN nationality n ON n.id = cn.nationality_id
WHERE n.name = 'светлый эльф'
ORDER BY cn.population DESC
LIMIT 1;"""),
        ("Национальности, проживающие в регионе «Драконовы Горы»",
         """SELECT DISTINCT n.name
FROM country c
JOIN country_nationality cn ON cn.country_id = c.id
JOIN nationality n ON n.id = cn.nationality_id
WHERE c.region = 'Драконовы Горы';""")
    ],
},
{
    "n": 14,
    "title": "Сельскохозяйственные работы",
    "web": True,
    "tables": [
        """CREATE TABLE enterprise (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    reg_date DATE,
    ownership TEXT,
    workers INTEGER,
    main_product TEXT,
    advanced INTEGER,
    profit REAL,
    note TEXT
);""",
        """CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit TEXT,
    purchase_price REAL
);""",
        """CREATE TABLE supply (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    enterprise_id INTEGER REFERENCES enterprise(id),
    product_id INTEGER REFERENCES product(id),
    supply_date DATE,
    volume REAL,
    cost_price REAL
);"""
    ],
    "relations": "enterprise ∞ — ∞ product через supply (дата поставки, объём, себестоимость поставщика).",
    "web_pages": [
        ("index.html", "Главное меню: предприятия, продукция, поставки, выборки."),
        ("enterprises.php", "Предприятия: регистрация, собственность, работники, прибыль."),
        ("products.php", "Продукция: единица измерения, закупочная цена."),
        ("supplies.php", "Поставки: предприятие — продукт — объём — себестоимость."),
        ("query.php", "Выборки: нерентабельные, лидер по «банану», доход на работника, цены.")
    ],
    "queries": [
        ("Нерентабельные предприятия текущего года",
         """SELECT e.name, e.profit
FROM enterprise e
WHERE e.profit < 0;"""),
        ("Вид собственности предприятия, ведущего в поставке продукта «банан»",
         """SELECT e.ownership, SUM(s.volume) AS total_volume
FROM supply s
JOIN enterprise e ON e.id = s.enterprise_id
JOIN product p ON p.id = s.product_id
WHERE p.name = 'банан'
GROUP BY e.ownership
ORDER BY total_volume DESC
LIMIT 1;"""),
        ("Объём дохода на одного работника в предприятии «КАМАЗ»",
         """SELECT e.name, e.profit / e.workers AS profit_per_worker
FROM enterprise e
WHERE e.name = 'КАМАЗ';"""),
        ("Продукты, у которых закупочная цена, как правило, ниже себестоимости производителя",
         """SELECT p.name,
       AVG(p.purchase_price) AS avg_purchase_price,
       AVG(s.cost_price) AS avg_cost_price
FROM product p
JOIN supply s ON s.product_id = p.id
GROUP BY p.id, p.name
HAVING AVG(p.purchase_price) < AVG(s.cost_price);""")
    ],
},
{
    "n": 15,
    "title": "Автотранспортное предприятие",
    "web": False,
    "tables": [
        """CREATE TABLE car (
    plate_no TEXT PRIMARY KEY,
    brand TEXT NOT NULL,
    tech_state TEXT,
    mileage INTEGER,
    capacity REAL,
    fuel_rate REAL
);""",
        """CREATE TABLE driver (
    tab_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    birth_date DATE,
    experience INTEGER,
    salary REAL,
    category TEXT
);""",
        """CREATE TABLE trip (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    car_plate TEXT REFERENCES car(plate_no),
    driver_tab TEXT REFERENCES driver(tab_no),
    departure_date DATE,
    arrival_date DATE,
    destination TEXT,
    distance REAL,
    fuel_used REAL,
    cargo_mass REAL
);"""
    ],
    "relations": "car ∞ — ∞ driver через trip (дата выезда/прибытия, место назначения, расстояние, расход топлива, масса груза).",
    "queries": [
        ("Автомобиль с наименьшим расходом горючего за заданный период",
         """SELECT c.plate_no, c.brand, SUM(t.fuel_used) AS total_fuel
FROM trip t
JOIN car c ON c.plate_no = t.car_plate
WHERE t.departure_date BETWEEN '2025-01-01' AND '2025-03-31'
GROUP BY c.plate_no, c.brand
ORDER BY total_fuel ASC
LIMIT 1;"""),
        ("Водители, использующие заданную марку автомобиля",
         """SELECT DISTINCT d.fio, d.tab_no
FROM trip t
JOIN driver d ON d.tab_no = t.driver_tab
JOIN car c ON c.plate_no = t.car_plate
WHERE c.brand = 'ГАЗель';"""),
        ("Количество автомобилей в плохом техническом состоянии",
         """SELECT COUNT(*) AS bad_cars_count
FROM car
WHERE tech_state = 'плохое';"""),
        ("Водители, которые чаще всего ездят по данному маршруту",
         """SELECT d.fio, COUNT(*) AS trips_count
FROM trip t
JOIN driver d ON d.tab_no = t.driver_tab
WHERE t.destination = 'Псков'
GROUP BY d.tab_no, d.fio
ORDER BY trips_count DESC
LIMIT 1;""")
    ],
},
{
    "n": 16,
    "title": "Спорт",
    "web": True,
    "tables": [
        """CREATE TABLE sport (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit TEXT,
    world_record REAL,
    record_date DATE,
    record_direction TEXT DEFAULT 'min'
);""",
        """CREATE TABLE athlete (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    birth_year INTEGER,
    team TEXT,
    rank TEXT
);""",
        """CREATE TABLE competition (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    date DATE,
    place TEXT
);""",
        """CREATE TABLE result (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    athlete_id INTEGER REFERENCES athlete(id),
    sport_id INTEGER REFERENCES sport(id),
    competition_id INTEGER REFERENCES competition(id),
    result_value REAL,
    place INTEGER
);"""
    ],
    "relations": "athlete ∞ — ∞ sport ∞ — ∞ competition через result (показанный результат и занятое место). record_direction: min — меньше лучше, max — больше лучше.",
    "web_pages": [
        ("index.html", "Главное меню: виды спорта, спортсмены, соревнования, результаты."),
        ("sports.php", "Виды спорта: единица измерения, мировой рекорд и дата."),
        ("athletes.php", "Спортсмены: ФИО, год рождения, команда, разряд."),
        ("competitions.php", "Соревнования: наименование, дата, место."),
        ("query.php", "Выборки: протокол соревнования, многоборцы, рекордсмены, лучший результат.")
    ],
    "queries": [
        ("Распределение мест на соревновании «открытый чемпионат» в Чебоксарах по шахматам в 2024 г.",
         """SELECT a.fio, r.place, r.result_value
FROM result r
JOIN athlete a ON a.id = r.athlete_id
JOIN sport s ON s.id = r.sport_id
JOIN competition c ON c.id = r.competition_id
WHERE c.name = 'открытый чемпионат'
  AND c.place = 'Чебоксары'
  AND s.name = 'шахматы'
  AND strftime('%Y', c.date) = '2024'
ORDER BY r.place;"""),
        ("Спортсмены, выступающие более чем в 3 видах спорта",
         """SELECT a.fio, COUNT(DISTINCT r.sport_id) AS sports_count
FROM result r
JOIN athlete a ON a.id = r.athlete_id
GROUP BY a.id, a.fio
HAVING COUNT(DISTINCT r.sport_id) > 3;"""),
        ("Спортсмены, превысившие мировые рекорды",
         """SELECT DISTINCT a.fio, s.name AS sport, r.result_value, s.world_record
FROM result r
JOIN athlete a ON a.id = r.athlete_id
JOIN sport s ON s.id = r.sport_id
WHERE (s.record_direction = 'min' AND r.result_value < s.world_record)
   OR (s.record_direction = 'max' AND r.result_value > s.world_record);"""),
        ("Наилучший результат спортсмена «Санаев» в виде спорта «бег»",
         """SELECT a.fio, s.name, s.record_direction,
       CASE WHEN s.record_direction = 'min' THEN MIN(r.result_value)
            ELSE MAX(r.result_value) END AS best_result
FROM result r
JOIN athlete a ON a.id = r.athlete_id
JOIN sport s ON s.id = r.sport_id
WHERE a.fio LIKE '%Санаев%'
  AND s.name = 'бег'
GROUP BY a.id, a.fio, s.name, s.record_direction;""")
    ],
},
{
    "n": 17,
    "title": "Домоуправление",
    "web": False,
    "tables": [
        """CREATE TABLE house (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number INTEGER NOT NULL
);""",
        """CREATE TABLE apartment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    house_id INTEGER REFERENCES house(id),
    number INTEGER NOT NULL,
    residents INTEGER NOT NULL,
    area REAL NOT NULL
);""",
        """CREATE TABLE payment_type (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit_type TEXT NOT NULL,
    price_per_unit REAL NOT NULL
);""",
        """CREATE TABLE payment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    apartment_id INTEGER REFERENCES apartment(id),
    payment_type_id INTEGER REFERENCES payment_type(id),
    month INTEGER NOT NULL,
    year INTEGER NOT NULL,
    amount REAL NOT NULL,
    payment_date DATE
);"""
    ],
    "relations": "house 1 — ∞ apartment ∞ — ∞ payment_type через payment (сумма, месяц/год, дата оплаты; payment_date IS NULL — задолженность). unit_type: «площадь» или «жилец».",
    "queries": [
        ("Сумма месячной оплаты для всех квартир дома № 5",
         """SELECT SUM(p.amount) AS total_month_payment
FROM payment p
JOIN apartment a ON a.id = p.apartment_id
JOIN house h ON h.id = a.house_id
WHERE h.number = 5
  AND p.month = CAST(strftime('%m', 'now') AS INTEGER)
  AND p.year = CAST(strftime('%Y', 'now') AS INTEGER);"""),
        ("Задолженность по «теплоснабжению» квартиры № 12 дома № 5",
         """SELECT COALESCE(SUM(p.amount), 0) AS debt
FROM payment p
JOIN apartment a ON a.id = p.apartment_id
JOIN house h ON h.id = a.house_id
JOIN payment_type pt ON pt.id = p.payment_type_id
WHERE h.number = 5
  AND a.number = 12
  AND pt.name = 'теплоснабжение'
  AND p.payment_date IS NULL;"""),
        ("Общее число жильцов дома № 5",
         """SELECT SUM(a.residents) AS total_residents
FROM apartment a
JOIN house h ON h.id = a.house_id
WHERE h.number = 5;"""),
        ("Квартиры без задолженностей на начало текущего года",
         """SELECT a.number AS apartment
FROM apartment a
JOIN house h ON h.id = a.house_id
WHERE NOT EXISTS (
    SELECT 1
    FROM payment p
    WHERE p.apartment_id = a.id
      AND p.payment_date IS NULL
      AND (p.year < CAST(strftime('%Y', 'now') AS INTEGER)
           OR (p.year = CAST(strftime('%Y', 'now') AS INTEGER)
               AND p.month < CAST(strftime('%m', 'now') AS INTEGER)))
);""")
    ],
},
{
    "n": 18,
    "title": "Личные данные о студентах",
    "web": True,
    "tables": [
        """CREATE TABLE faculty (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    places INTEGER
);""",
        """CREATE TABLE study_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    faculty_id INTEGER REFERENCES faculty(id)
);""",
        """CREATE TABLE student (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    birth_date DATE,
    course INTEGER,
    marital_status TEXT,
    family_info TEXT
);""",
        """CREATE TABLE student_group (
    student_id INTEGER REFERENCES student(id),
    group_id INTEGER REFERENCES study_group(id),
    scholarship REAL DEFAULT 0,
    enrollment_year INTEGER,
    PRIMARY KEY (student_id, group_id)
);"""
    ],
    "relations": "faculty 1 — ∞ study_group; student ∞ — ∞ study_group через student_group (стипендия, год зачисления); один студент может обучаться на разных факультетах.",
    "web_pages": [
        ("index.html", "Главное меню: факультеты, группы, студенты, выборки."),
        ("faculties.php", "Факультеты: название, число мест."),
        ("groups.php", "Группы: номер, факультет, численность."),
        ("students.php", "Студенты: ФИО, дата рождения, курс, семейное положение."),
        ("query.php", "Выборки: студенты по курсам, стипендия группы, группы ИТ, младше 18 при зачислении.")
    ],
    "queries": [
        ("Количество студентов на каждом курсе",
         """SELECT s.course, COUNT(DISTINCT s.id) AS students_count
FROM student s
GROUP BY s.course
ORDER BY s.course;"""),
        ("Суммарная стипендия группы",
         """SELECT g.number, SUM(sg.scholarship) AS total_scholarship
FROM student_group sg
JOIN study_group g ON g.id = sg.group_id
WHERE g.number = 'ИС-21-01'
GROUP BY g.id, g.number;"""),
        ("Список групп факультета «ИТ» с численностью студентов",
         """SELECT g.number, COUNT(sg.student_id) AS students_count
FROM study_group g
JOIN faculty f ON f.id = g.faculty_id
LEFT JOIN student_group sg ON sg.group_id = g.id
WHERE f.name = 'ИТ'
GROUP BY g.id, g.number;"""),
        ("Студенты, не достигшие 18 лет к моменту зачисления",
         """SELECT s.fio, s.birth_date, sg.enrollment_year
FROM student_group sg
JOIN student s ON s.id = sg.student_id
WHERE date(sg.enrollment_year || '-09-01') < date(s.birth_date, '+18 years');""")
    ],
},
{
    "n": 19,
    "title": "Персональные ЭВМ",
    "web": False,
    "tables": [
        """CREATE TABLE manufacturer (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    location TEXT
);""",
        """CREATE TABLE pc_model (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    manufacturer_id INTEGER REFERENCES manufacturer(id),
    name TEXT NOT NULL,
    processor TEXT,
    clock_freq REAL,
    ram INTEGER,
    hdd INTEGER,
    release_date DATE
);""",
        """CREATE TABLE seller (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT,
    phone TEXT
);""",
        """CREATE TABLE offer (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pc_model_id INTEGER REFERENCES pc_model(id),
    seller_id INTEGER REFERENCES seller(id),
    batch_volume INTEGER,
    batch_price REAL
);"""
    ],
    "relations": "manufacturer 1 — ∞ pc_model ∞ — ∞ seller через offer (объём партии рыночного предложения, цена партии).",
    "queries": [
        ("Фирма, представившая самую новую модель на базе процессора INTEL Xeon E5-2680 v4",
         """SELECT m.name AS manufacturer, p.name AS model, p.release_date
FROM pc_model p
JOIN manufacturer m ON m.id = p.manufacturer_id
WHERE p.processor = 'INTEL Xeon E5-2680 v4'
ORDER BY p.release_date DESC
LIMIT 1;"""),
        ("Модель с наибольшей тактовой частотой, выпускаемая на Тайване",
         """SELECT p.name AS model, p.clock_freq, m.name AS manufacturer
FROM pc_model p
JOIN manufacturer m ON m.id = p.manufacturer_id
WHERE m.location = 'Тайвань'
ORDER BY p.clock_freq DESC
LIMIT 1;"""),
        ("Фирма, представляющая на рынке товары на наибольшую сумму",
         """SELECT m.name AS manufacturer,
       SUM(o.batch_volume * o.batch_price) AS total_value
FROM manufacturer m
JOIN pc_model p ON p.manufacturer_id = m.id
JOIN offer o ON o.pc_model_id = p.id
GROUP BY m.id, m.name
ORDER BY total_value DESC
LIMIT 1;"""),
        ("Города, в которых выпускаются ПЭВМ на базе процессора INTEL Xeon E5-2680 v4",
         """SELECT DISTINCT m.location AS city
FROM pc_model p
JOIN manufacturer m ON m.id = p.manufacturer_id
WHERE p.processor = 'INTEL Xeon E5-2680 v4';""")
    ],
},
{
    "n": 20,
    "title": "Судоходство",
    "web": True,
    "tables": [
        """CREATE TABLE ship (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    displacement REAL,
    home_port TEXT,
    captain TEXT
);""",
        """CREATE TABLE port (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT,
    category TEXT
);""",
        """CREATE TABLE visit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ship_id INTEGER REFERENCES ship(id),
    port_id INTEGER REFERENCES port(id),
    arrival_date DATE NOT NULL,
    departure_date DATE,
    berth_no INTEGER,
    purpose TEXT
);"""
    ],
    "relations": "ship ∞ — ∞ port через visit (дата прибытия/убытия, номер причала, цель посещения).",
    "web_pages": [
        ("index.html", "Главное меню: корабли, порты, визиты, выборки."),
        ("ships.php", "Корабли: название, водоизмещение, порт приписки, капитан."),
        ("ports.php", "Порты: название, страна, категория."),
        ("visits.php", "Визиты: корабль — порт — даты — причал — цель."),
        ("query.php", "Выборки: Владивосток зимой, «Кузнецов» в Астрахани, страны без туризма, цели СПб.")
    ],
    "queries": [
        ("Корабли, посещавшие Владивосток зимой 2024/2025 г.",
         """SELECT DISTINCT s.name
FROM visit v
JOIN ship s ON s.id = v.ship_id
JOIN port p ON p.id = v.port_id
WHERE p.name = 'Владивосток'
  AND v.arrival_date BETWEEN '2024-12-01' AND '2025-02-28';"""),
        ("Когда корабль «Кузнецов» посещал порт Астрахань с целью «починка такелажа»",
         """SELECT v.arrival_date, v.departure_date, v.berth_no
FROM visit v
JOIN ship s ON s.id = v.ship_id
JOIN port p ON p.id = v.port_id
WHERE s.name = 'Кузнецов'
  AND p.name = 'Астрахань'
  AND v.purpose = 'починка такелажа';"""),
        ("Страны, в которые никогда не заходят корабли с целью «туризм»",
         """SELECT DISTINCT p.country
FROM port p
WHERE p.country NOT IN (
    SELECT p2.country
    FROM visit v
    JOIN port p2 ON p2.id = v.port_id
    WHERE v.purpose = 'туризм'
);"""),
        ("С какой целью чаще всего заходят корабли в порт Санкт-Петербург",
         """SELECT v.purpose, COUNT(*) AS visits_count
FROM visit v
JOIN port p ON p.id = v.port_id
WHERE p.name = 'Санкт-Петербург'
GROUP BY v.purpose
ORDER BY visits_count DESC
LIMIT 1;""")
    ],
},
]
