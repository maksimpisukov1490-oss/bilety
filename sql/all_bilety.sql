-- =====================================================
-- Билет № 1. Библиотека
-- =====================================================
CREATE TABLE book (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author TEXT NOT NULL,
    title TEXT NOT NULL,
    year INTEGER,
    price REAL,
    copies_total INTEGER NOT NULL,
    annotation TEXT
);

CREATE TABLE reader (
    card_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT
);

CREATE TABLE loan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL REFERENCES book(id),
    card_no TEXT NOT NULL REFERENCES reader(card_no),
    issue_date DATE NOT NULL,
    return_date DATE,
    write_off INTEGER NOT NULL DEFAULT 0
);

-- 1) Книга с наибольшим числом экземпляров «на полках»
SELECT b.id, b.title,
       b.copies_total - COUNT(l.id) AS on_shelf
FROM book b
LEFT JOIN loan l
       ON l.book_id = b.id
      AND l.return_date IS NULL
      AND l.write_off = 0
GROUP BY b.id, b.title, b.copies_total
ORDER BY on_shelf DESC
LIMIT 1;

-- 2) Читатели с задолженностью более 4 месяцев
SELECT DISTINCT r.card_no, r.fio, b.title, l.issue_date
FROM reader r
JOIN loan l ON l.card_no = r.card_no
JOIN book b ON b.id = l.book_id
WHERE l.return_date IS NULL
  AND l.write_off = 0
  AND julianday('now') - julianday(l.issue_date) > 120;

-- 3) Самая популярная книга весной 2025 года
SELECT b.title, COUNT(*) AS loans_count
FROM loan l
JOIN book b ON b.id = l.book_id
WHERE l.issue_date BETWEEN '2025-03-01' AND '2025-05-31'
GROUP BY b.id, b.title
ORDER BY loans_count DESC
LIMIT 1;

-- 4) Читатели, у которых на руках книги на сумму более 1000 руб.
SELECT r.card_no, r.fio, SUM(b.price) AS total_price
FROM reader r
JOIN loan l ON l.card_no = r.card_no
JOIN book b ON b.id = l.book_id
WHERE l.return_date IS NULL
  AND l.write_off = 0
GROUP BY r.card_no, r.fio
HAVING SUM(b.price) > 1000;

-- =====================================================
-- Билет № 2. Изучение студентами дисциплин по выбору
-- =====================================================
CREATE TABLE deanery (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT NOT NULL
);

CREATE TABLE study_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    specialty TEXT NOT NULL,
    deanery_id INTEGER REFERENCES deanery(id)
);

CREATE TABLE student (
    gradebook_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT,
    group_id INTEGER REFERENCES study_group(id)
);

CREATE TABLE discipline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    lecture_hours INTEGER DEFAULT 0,
    seminar_hours INTEGER DEFAULT 0,
    lab_hours INTEGER DEFAULT 0
);

CREATE TABLE enrollment (
    student_no TEXT REFERENCES student(gradebook_no),
    discipline_id INTEGER REFERENCES discipline(id),
    mark INTEGER,
    passed INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (student_no, discipline_id)
);

-- 1) Студенты, изучающие заданную дисциплину и сдавшие её
SELECT s.fio, s.gradebook_no, g.number AS group_number, e.mark
FROM enrollment e
JOIN student s ON s.gradebook_no = e.student_no
JOIN study_group g ON g.id = s.group_id
JOIN discipline d ON d.id = e.discipline_id
WHERE d.name = 'Базы данных'
  AND e.passed = 1;

-- 2) Дисциплины заданного студента и их объём
SELECT d.name,
       d.lecture_hours + d.seminar_hours + d.lab_hours AS total_hours,
       e.mark, e.passed
FROM enrollment e
JOIN discipline d ON d.id = e.discipline_id
WHERE e.student_no = 'ИС-21-01';

-- 3) Список адресов деканатов
SELECT DISTINCT name AS deanery, address
FROM deanery
ORDER BY name;

-- 4) Дополнительно: студенты, сдавшие дисциплину на «отлично» (пример параметризованного запроса)
SELECT s.fio, e.mark
FROM enrollment e
JOIN student s ON s.gradebook_no = e.student_no
WHERE e.discipline_id = 1
  AND e.passed = 1
  AND e.mark = 5;

-- =====================================================
-- Билет № 3. Кулинария
-- =====================================================
CREATE TABLE dish (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    recipe TEXT,
    portion_weight REAL
);

CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    calories REAL,
    price REAL,
    unit TEXT
);

CREATE TABLE dish_product (
    dish_id INTEGER REFERENCES dish(id),
    product_id INTEGER REFERENCES product(id),
    qty REAL NOT NULL,
    add_order INTEGER NOT NULL,
    portions INTEGER NOT NULL DEFAULT 1,
    processing TEXT,
    PRIMARY KEY (dish_id, product_id)
);

-- 1) Блюда, где овощи предварительно пассируются
SELECT DISTINCT d.name
FROM dish d
JOIN dish_product dp ON dp.dish_id = d.id
JOIN product p ON p.id = dp.product_id
WHERE p.category = 'овощи'
  AND dp.processing = 'пассировка';

-- 2) Названия блюд с калорийностью одной порции
SELECT d.name,
       SUM(p.calories * dp.qty) / MAX(dp.portions) AS calories_per_portion
FROM dish d
JOIN dish_product dp ON dp.dish_id = d.id
JOIN product p ON p.id = dp.product_id
GROUP BY d.id, d.name;

-- 3) Блюдо с наибольшим числом продуктов категории «пряность»
SELECT d.name, COUNT(*) AS spices_count
FROM dish d
JOIN dish_product dp ON dp.dish_id = d.id
JOIN product p ON p.id = dp.product_id
WHERE p.category = 'пряность'
GROUP BY d.id, d.name
ORDER BY spices_count DESC
LIMIT 1;

-- 4) Продукты первых блюд в порядке добавления
SELECT d.name AS dish, p.name AS product, dp.add_order
FROM dish d
JOIN dish_product dp ON dp.dish_id = d.id
JOIN product p ON p.id = dp.product_id
WHERE d.category = 'первое блюдо'
ORDER BY d.name, dp.add_order;

-- =====================================================
-- Билет № 4. Справочная аптек
-- =====================================================
CREATE TABLE pharmacy (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number INTEGER NOT NULL,
    specialization TEXT,
    district TEXT NOT NULL,
    phone TEXT
);

CREATE TABLE disease (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE medicine (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    manufacturer TEXT,
    type TEXT,
    dosage TEXT,
    price REAL NOT NULL
);

CREATE TABLE pharmacy_medicine (
    pharmacy_id INTEGER REFERENCES pharmacy(id),
    medicine_id INTEGER REFERENCES medicine(id),
    quantity INTEGER NOT NULL DEFAULT 0,
    expiry_date DATE,
    PRIMARY KEY (pharmacy_id, medicine_id)
);

CREATE TABLE medicine_indication (
    medicine_id INTEGER REFERENCES medicine(id),
    disease_id INTEGER REFERENCES disease(id),
    PRIMARY KEY (medicine_id, disease_id)
);

CREATE TABLE medicine_contraindication (
    medicine_id INTEGER REFERENCES medicine(id),
    disease_id INTEGER REFERENCES disease(id),
    PRIMARY KEY (medicine_id, disease_id)
);

-- 1) Болезнь, которой чаще всего страдают жители района «Аврора» (по ассортименту аптек)
SELECT d.name AS disease, COUNT(DISTINCT m.id) AS medicines_count
FROM pharmacy p
JOIN pharmacy_medicine pm ON pm.pharmacy_id = p.id
JOIN medicine m ON m.id = pm.medicine_id
JOIN medicine_indication mi ON mi.medicine_id = m.id
JOIN disease d ON d.id = mi.disease_id
WHERE p.district = 'Аврора'
GROUP BY d.id, d.name
ORDER BY medicines_count DESC
LIMIT 1;

-- 2) Убытки аптеки № 7 от лекарств с истекающим в течение месяца сроком годности
SELECT p.number AS pharmacy,
       SUM(pm.quantity * m.price) AS loss
FROM pharmacy p
JOIN pharmacy_medicine pm ON pm.pharmacy_id = p.id
JOIN medicine m ON m.id = pm.medicine_id
WHERE p.number = 7
  AND pm.expiry_date BETWEEN date('now') AND date('now', '+1 month');

-- 3) Аптеки, где дешевле всего анальгин
SELECT p.number AS pharmacy, p.district, m.price
FROM pharmacy p
JOIN pharmacy_medicine pm ON pm.pharmacy_id = p.id
JOIN medicine m ON m.id = pm.medicine_id
WHERE LOWER(m.name) = 'анальгин'
ORDER BY m.price ASC, p.number;

-- 4) Лекарства, подходящие больному с болезнями «цирроз печени» и «ветрянка» одновременно
SELECT m.name, m.type, m.dosage, m.price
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
    );

-- =====================================================
-- Билет № 5. Театр
-- =====================================================
CREATE TABLE actor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    title TEXT,
    amplua TEXT,
    gender TEXT
);

CREATE TABLE play (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL
);

CREATE TABLE role (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    role_type TEXT,
    play_id INTEGER REFERENCES play(id)
);

CREATE TABLE director (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL
);

CREATE TABLE cast_assignment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id INTEGER REFERENCES actor(id),
    role_id INTEGER REFERENCES role(id),
    director_id INTEGER REFERENCES director(id),
    cast_no INTEGER,
    appoint_date DATE,
    dismiss_date DATE
);

-- 1) Любимый актёр режиссёра Михалкова
SELECT a.fio, COUNT(*) AS roles_count
FROM cast_assignment ca
JOIN actor a ON a.id = ca.actor_id
JOIN director d ON d.id = ca.director_id
WHERE d.fio LIKE '%Михалков%'
GROUP BY a.id, a.fio
ORDER BY roles_count DESC
LIMIT 1;

-- 2) Актёры, у которых более 50% ролей назывались «кушать подано»
SELECT a.fio,
       COUNT(*) AS total_roles,
       SUM(CASE WHEN r.name = 'кушать подано' THEN 1 ELSE 0 END) AS role_kpd
FROM cast_assignment ca
JOIN actor a ON a.id = ca.actor_id
JOIN role r ON r.id = ca.role_id
GROUP BY a.id, a.fio
HAVING SUM(CASE WHEN r.name = 'кушать подано' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) > 0.5;

-- 3) Пьесы, в которых исполнители главных ролей менялись более 3 раз
SELECT p.title, COUNT(DISTINCT ca.actor_id) AS lead_actors
FROM play p
JOIN role r ON r.play_id = p.id
JOIN cast_assignment ca ON ca.role_id = r.id
WHERE r.role_type = 'главная'
GROUP BY p.id, p.title
HAVING COUNT(DISTINCT ca.actor_id) > 3;

-- 4) Актёры, находящиеся в «творческом простое» с начала 2023 г.
SELECT a.fio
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
      );

-- =====================================================
-- Билет № 6. Научные конференции
-- =====================================================
CREATE TABLE scientist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    organization TEXT,
    country TEXT,
    degree TEXT
);

CREATE TABLE conference (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    place TEXT,
    date DATE NOT NULL
);

CREATE TABLE participation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scientist_id INTEGER REFERENCES scientist(id),
    conference_id INTEGER REFERENCES conference(id),
    participation_type TEXT,
    topic TEXT,
    published INTEGER NOT NULL DEFAULT 0
);

-- 1) Учёные, имевшие публикации в 2024 г., и число публикаций
SELECT s.name, COUNT(*) AS publications
FROM participation p
JOIN scientist s ON s.id = p.scientist_id
JOIN conference c ON c.id = p.conference_id
WHERE p.published = 1
  AND strftime('%Y', c.date) = '2024'
GROUP BY s.id, s.name
ORDER BY publications DESC;

-- 2) Конференции, материалы которых не опубликованы
SELECT c.name, c.place, c.date
FROM conference c
WHERE NOT EXISTS (
        SELECT 1 FROM participation p
        WHERE p.conference_id = c.id AND p.published = 1
      );

-- 3) Конференция, в которой участвовало больше всего докторов наук
SELECT c.name, COUNT(DISTINCT s.id) AS doctors
FROM conference c
JOIN participation p ON p.conference_id = c.id
JOIN scientist s ON s.id = p.scientist_id
WHERE s.degree LIKE '%доктор%'
GROUP BY c.id, c.name
ORDER BY doctors DESC
LIMIT 1;

-- 4) Конференции с указанием числа представленных стран
SELECT c.name, COUNT(DISTINCT s.country) AS countries_count
FROM conference c
LEFT JOIN participation p ON p.conference_id = c.id
LEFT JOIN scientist s ON s.id = p.scientist_id
GROUP BY c.id, c.name
ORDER BY c.date;

-- =====================================================
-- Билет № 7. Авторемонтные мастерские
-- =====================================================
CREATE TABLE owner (
    license_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT
);

CREATE TABLE car (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    brand TEXT NOT NULL,
    power INTEGER,
    year INTEGER,
    color TEXT,
    owner_license TEXT REFERENCES owner(license_no)
);

CREATE TABLE mechanic (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT,
    grade INTEGER
);

CREATE TABLE workshop (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    phone TEXT
);

CREATE TABLE repair_order (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    car_id INTEGER REFERENCES car(id),
    mechanic_id INTEGER REFERENCES mechanic(id),
    workshop_id INTEGER REFERENCES workshop(id),
    cost REAL,
    issue_date DATE,
    category TEXT,
    plan_end DATE,
    fact_end DATE
);

-- 1) Механик, который чаще всех работает с довоенными автомобилями
SELECT m.fio, COUNT(*) AS orders_count
FROM repair_order ro
JOIN car c ON c.id = ro.car_id
JOIN mechanic m ON m.id = ro.mechanic_id
WHERE c.year < 1946
GROUP BY m.id, m.fio
ORDER BY orders_count DESC
LIMIT 1;

-- 2) Случаи задержки ремонта автомобилей «Мерседес-600»
SELECT ro.id, c.number, c.brand, ro.plan_end, ro.fact_end
FROM repair_order ro
JOIN car c ON c.id = ro.car_id
WHERE c.brand = 'Мерседес-600'
  AND (ro.fact_end > ro.plan_end
       OR (ro.fact_end IS NULL AND ro.plan_end < date('now')));

-- 3) Владельцы, которых всегда обслуживает один и тот же механик
SELECT o.fio AS owner_fio, m.fio AS mechanic_fio
FROM repair_order ro
JOIN car c ON c.id = ro.car_id
JOIN owner o ON o.license_no = c.owner_license
JOIN mechanic m ON m.id = ro.mechanic_id
GROUP BY o.license_no, o.fio, m.id, m.fio
HAVING COUNT(DISTINCT ro.mechanic_id) = 1
   AND COUNT(DISTINCT c.id) = (SELECT COUNT(DISTINCT c2.id)
                               FROM car c2
                               JOIN repair_order ro2 ON ro2.car_id = c2.id
                               WHERE c2.owner_license = o.license_no);

-- 4) Для каждой категории работ — механик какого разряда назначается чаще всего
WITH stats AS (
    SELECT ro.category, m.grade, COUNT(*) AS cnt,
           ROW_NUMBER() OVER (PARTITION BY ro.category ORDER BY COUNT(*) DESC, m.grade DESC) AS rn
    FROM repair_order ro
    JOIN mechanic m ON m.id = ro.mechanic_id
    GROUP BY ro.category, m.grade
)
SELECT category, grade AS most_frequent_grade, cnt
FROM stats
WHERE rn = 1;

-- =====================================================
-- Билет № 8. Договорная деятельность организации
-- =====================================================
CREATE TABLE employee (
    tab_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    position TEXT
);

CREATE TABLE work (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    labor_intensity REAL,
    completion_date DATE
);

CREATE TABLE assignment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    work_code TEXT REFERENCES work(code),
    tab_no TEXT REFERENCES employee(tab_no),
    issue_date DATE,
    labor_intensity REAL,
    plan_end DATE,
    fact_end DATE
);

-- 1) Работы 2024 г., по которым плановые сроки превышают дату завершения работы
SELECT DISTINCT w.code, w.name, w.completion_date, a.plan_end
FROM work w
JOIN assignment a ON a.work_code = w.code
WHERE strftime('%Y', w.completion_date) = '2024'
  AND a.plan_end > w.completion_date;

-- 2) Общее количество работ на сотруднике весной 2024 г.
SELECT COUNT(DISTINCT a.work_code) AS works_count
FROM assignment a
WHERE a.tab_no = 'Т-001'
  AND a.issue_date BETWEEN '2024-03-01' AND '2024-05-31';

-- 3) Работы, выполненные к дате завершения не более чем наполовину
SELECT w.code, w.name,
       SUM(CASE WHEN a.fact_end IS NOT NULL AND a.fact_end <= w.completion_date
                THEN a.labor_intensity ELSE 0 END) * 1.0 / SUM(a.labor_intensity) AS done_share
FROM work w
JOIN assignment a ON a.work_code = w.code
GROUP BY w.code, w.name
HAVING SUM(CASE WHEN a.fact_end IS NOT NULL AND a.fact_end <= w.completion_date
                THEN a.labor_intensity ELSE 0 END) * 1.0 / SUM(a.labor_intensity) <= 0.5;

-- 4) Должностной состав сотрудников, выполняющих работу «проект Гелиограф»
SELECT DISTINCT e.position
FROM assignment a
JOIN work w ON w.code = a.work_code
JOIN employee e ON e.tab_no = a.tab_no
WHERE w.name = 'проект Гелиограф';

-- =====================================================
-- Билет № 9. Городской транспорт
-- =====================================================
CREATE TABLE transport_type (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    avg_speed REAL NOT NULL,
    fleet_count INTEGER,
    fare REAL NOT NULL
);

CREATE TABLE route (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    stops_count INTEGER,
    cars_on_route INTEGER,
    passengers_per_day INTEGER,
    transport_type_id INTEGER REFERENCES transport_type(id),
    start_point TEXT,
    end_point TEXT,
    distance REAL
);

-- 1) Оптимальный по времени маршрут между пунктами «Холодная Гора» и «Парк»
SELECT r.number, tt.name AS transport,
       r.distance / tt.avg_speed AS travel_time
FROM route r
JOIN transport_type tt ON tt.id = r.transport_type_id
WHERE r.start_point = 'Холодная Гора'
  AND r.end_point = 'Парк'
ORDER BY travel_time ASC
LIMIT 1;

-- 2) Среднее время ожидания на остановке троллейбуса № 54
SELECT AVG((2.0 * r.distance / tt.avg_speed) / r.cars_on_route / 2.0) AS avg_wait_hours
FROM route r
JOIN transport_type tt ON tt.id = r.transport_type_id
WHERE tt.name = 'троллейбус'
  AND r.number = '54';

-- 3) Маршруты трамваев в порядке убывания протяжённости
SELECT r.number, r.start_point, r.end_point, r.distance
FROM route r
JOIN transport_type tt ON tt.id = r.transport_type_id
WHERE tt.name = 'трамвай'
ORDER BY r.distance DESC;

-- 4) Ежедневные денежные поступления по всем видам транспорта
SELECT tt.name AS transport,
       tt.fare * SUM(COALESCE(r.passengers_per_day, 0)) AS daily_revenue
FROM transport_type tt
LEFT JOIN route r ON r.transport_type_id = tt.id
GROUP BY tt.id, tt.name;

-- =====================================================
-- Билет № 10. Аэропорт
-- =====================================================
CREATE TABLE aircraft (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    type TEXT NOT NULL,
    seats INTEGER NOT NULL,
    speed REAL NOT NULL
);

CREATE TABLE route (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    distance REAL NOT NULL,
    departure_point TEXT NOT NULL,
    destination_point TEXT NOT NULL
);

CREATE TABLE flight (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_number TEXT NOT NULL,
    aircraft_id INTEGER REFERENCES aircraft(id),
    route_id INTEGER REFERENCES route(id),
    departure_datetime DATETIME NOT NULL,
    arrival_datetime DATETIME,
    tickets_sold INTEGER NOT NULL DEFAULT 0
);

-- 1) Среднее расчётное время полёта SSJ 100-95 по маршруту Псков — Москва
SELECT AVG(r.distance / a.speed) AS avg_flight_time_hours
FROM flight f
JOIN aircraft a ON a.id = f.aircraft_id
JOIN route r ON r.id = f.route_id
WHERE a.type = 'Sukhoi Superjet 100-95'
  AND r.departure_point = 'Псков'
  AND r.destination_point = 'Москва';

-- 2) Марка самолёта, которая чаще всего летает по маршруту Москва — Сочи
SELECT a.type, COUNT(*) AS flights_count
FROM flight f
JOIN aircraft a ON a.id = f.aircraft_id
JOIN route r ON r.id = f.route_id
WHERE r.departure_point = 'Москва'
  AND r.destination_point = 'Сочи'
GROUP BY a.type
ORDER BY flights_count DESC
LIMIT 1;

-- 3) Маршрут(ы), по которым чаще всего летают рейсы, заполненные менее чем на 70%
SELECT r.number, r.departure_point || ' — ' || r.destination_point AS route_name,
       COUNT(*) AS low_load_flights
FROM flight f
JOIN route r ON r.id = f.route_id
JOIN aircraft a ON a.id = f.aircraft_id
WHERE f.tickets_sold < 0.7 * a.seats
GROUP BY r.id, r.number, r.departure_point, r.destination_point
ORDER BY low_load_flights DESC;

-- 4) Свободные места на рейс № A4 7138 31 декабря 2025 г.
SELECT f.flight_number, f.departure_datetime,
       a.seats - f.tickets_sold AS free_seats
FROM flight f
JOIN aircraft a ON a.id = f.aircraft_id
WHERE f.flight_number = 'A4 7138'
  AND date(f.departure_datetime) = '2025-12-31';

-- =====================================================
-- Билет № 11. Учебная часть
-- =====================================================
CREATE TABLE study_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    course INTEGER,
    students_count INTEGER,
    total_hours INTEGER
);

CREATE TABLE teacher (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL
);

CREATE TABLE discipline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    hours INTEGER
);

CREATE TABLE exam_event (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id INTEGER REFERENCES study_group(id),
    discipline_id INTEGER REFERENCES discipline(id),
    teacher_id INTEGER REFERENCES teacher(id),
    control_type TEXT NOT NULL,
    event_date DATE NOT NULL
);

-- 1) Продолжительность сессии для каждой группы
SELECT g.code,
       MIN(e.event_date) AS first_exam,
       MAX(e.event_date) AS last_exam,
       CAST(julianday(MAX(e.event_date)) - julianday(MIN(e.event_date)) AS INTEGER) + 1 AS days
FROM study_group g
JOIN exam_event e ON e.group_id = g.id
GROUP BY g.id, g.code;

-- 2) Преподаватель, принявший экзамены у наибольшего числа студентов
SELECT t.fio, SUM(g.students_count) AS students_on_exams
FROM exam_event e
JOIN teacher t ON t.id = e.teacher_id
JOIN study_group g ON g.id = e.group_id
WHERE e.control_type = 'экзамен'
GROUP BY t.id, t.fio
ORDER BY students_on_exams DESC
LIMIT 1;

-- 3) Доля дисциплин каждой категории от общего объёма для группы 303ИС
SELECT d.category,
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
GROUP BY d.category;

-- 4) Группы, сдающие два экзамена в один день
SELECT g.code, e.event_date, COUNT(*) AS exams_count
FROM exam_event e
JOIN study_group g ON g.id = e.group_id
WHERE e.control_type = 'экзамен'
GROUP BY g.id, g.code, e.event_date
HAVING COUNT(*) > 1;

-- =====================================================
-- Билет № 12. Операционная система
-- =====================================================
CREATE TABLE process (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    priority INTEGER,
    class TEXT NOT NULL,
    owner_id INTEGER
);

CREATE TABLE resource (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL
);

CREATE TABLE allocation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    process_id INTEGER REFERENCES process(id),
    resource_id INTEGER REFERENCES resource(id),
    requested INTEGER NOT NULL,
    allocated INTEGER NOT NULL DEFAULT 0
);

-- 1) Процессы с запросами, превышающими возможности системы
SELECT p.name AS process, p.class, r.name AS resource,
       a.requested, r.quantity
FROM allocation a
JOIN process p ON p.id = a.process_id
JOIN resource r ON r.id = a.resource_id
WHERE a.requested > r.quantity;

-- 2) Очередь к ресурсу «файл data1» в порядке убывания приоритетов
SELECT p.name AS process, p.class, p.priority, a.requested, a.allocated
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
         p.priority DESC;

-- 3) Ресурсы, в очередях к которым есть процессы с приоритетом выше владельцев ресурса
SELECT DISTINCT r.name AS resource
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
  );

-- 4) Владелец с самыми большими «аппетитами» в ценовом выражении
SELECT p.owner_id, SUM(a.requested * r.price) AS total_requested_value
FROM allocation a
JOIN process p ON p.id = a.process_id
JOIN resource r ON r.id = a.resource_id
GROUP BY p.owner_id
ORDER BY total_requested_value DESC
LIMIT 1;

-- =====================================================
-- Билет № 13. География
-- =====================================================
CREATE TABLE country (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    region TEXT,
    capital TEXT,
    area REAL,
    developed INTEGER,
    total_population INTEGER
);

CREATE TABLE nationality (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    language TEXT,
    total_population INTEGER
);

CREATE TABLE country_nationality (
    country_id INTEGER REFERENCES country(id),
    nationality_id INTEGER REFERENCES nationality(id),
    population INTEGER NOT NULL,
    PRIMARY KEY (country_id, nationality_id)
);

-- 1) Государственные языки Китая (язык, на котором говорит не менее 20% населения)
SELECT n.language,
       ROUND(SUM(cn.population) * 100.0 / c.total_population, 2) AS percent
FROM country c
JOIN country_nationality cn ON cn.country_id = c.id
JOIN nationality n ON n.id = cn.nationality_id
WHERE c.name = 'Китай'
GROUP BY n.language, c.total_population
HAVING SUM(cn.population) * 100.0 / c.total_population >= 20;

-- 2) Численность населения по всем странам
SELECT c.name, COALESCE(SUM(cn.population), 0) AS population
FROM country c
LEFT JOIN country_nationality cn ON cn.country_id = c.id
GROUP BY c.id, c.name
ORDER BY population DESC;

-- 3) Столица страны, где проживает больше всего представителей национальности «светлый эльф»
SELECT c.capital, c.name, cn.population
FROM country_nationality cn
JOIN country c ON c.id = cn.country_id
JOIN nationality n ON n.id = cn.nationality_id
WHERE n.name = 'светлый эльф'
ORDER BY cn.population DESC
LIMIT 1;

-- 4) Национальности, проживающие в регионе «Драконовы Горы»
SELECT DISTINCT n.name
FROM country c
JOIN country_nationality cn ON cn.country_id = c.id
JOIN nationality n ON n.id = cn.nationality_id
WHERE c.region = 'Драконовы Горы';

-- =====================================================
-- Билет № 14. Сельскохозяйственные работы
-- =====================================================
CREATE TABLE enterprise (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    reg_date DATE,
    ownership TEXT,
    workers INTEGER,
    main_product TEXT,
    advanced INTEGER,
    profit REAL,
    note TEXT
);

CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit TEXT,
    purchase_price REAL
);

CREATE TABLE supply (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    enterprise_id INTEGER REFERENCES enterprise(id),
    product_id INTEGER REFERENCES product(id),
    supply_date DATE,
    volume REAL,
    cost_price REAL
);

-- 1) Нерентабельные предприятия текущего года
SELECT e.name, e.profit
FROM enterprise e
WHERE e.profit < 0;

-- 2) Вид собственности предприятия, ведущего в поставке продукта «банан»
SELECT e.ownership, SUM(s.volume) AS total_volume
FROM supply s
JOIN enterprise e ON e.id = s.enterprise_id
JOIN product p ON p.id = s.product_id
WHERE p.name = 'банан'
GROUP BY e.ownership
ORDER BY total_volume DESC
LIMIT 1;

-- 3) Объём дохода на одного работника в предприятии «КАМАЗ»
SELECT e.name, e.profit / e.workers AS profit_per_worker
FROM enterprise e
WHERE e.name = 'КАМАЗ';

-- 4) Продукты, у которых закупочная цена, как правило, ниже себестоимости производителя
SELECT p.name,
       AVG(p.purchase_price) AS avg_purchase_price,
       AVG(s.cost_price) AS avg_cost_price
FROM product p
JOIN supply s ON s.product_id = p.id
GROUP BY p.id, p.name
HAVING AVG(p.purchase_price) < AVG(s.cost_price);

-- =====================================================
-- Билет № 15. Автотранспортное предприятие
-- =====================================================
CREATE TABLE car (
    plate_no TEXT PRIMARY KEY,
    brand TEXT NOT NULL,
    tech_state TEXT,
    mileage INTEGER,
    capacity REAL,
    fuel_rate REAL
);

CREATE TABLE driver (
    tab_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    birth_date DATE,
    experience INTEGER,
    salary REAL,
    category TEXT
);

CREATE TABLE trip (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    car_plate TEXT REFERENCES car(plate_no),
    driver_tab TEXT REFERENCES driver(tab_no),
    departure_date DATE,
    arrival_date DATE,
    destination TEXT,
    distance REAL,
    fuel_used REAL,
    cargo_mass REAL
);

-- 1) Автомобиль с наименьшим расходом горючего за заданный период
SELECT c.plate_no, c.brand, SUM(t.fuel_used) AS total_fuel
FROM trip t
JOIN car c ON c.plate_no = t.car_plate
WHERE t.departure_date BETWEEN '2025-01-01' AND '2025-03-31'
GROUP BY c.plate_no, c.brand
ORDER BY total_fuel ASC
LIMIT 1;

-- 2) Водители, использующие заданную марку автомобиля
SELECT DISTINCT d.fio, d.tab_no
FROM trip t
JOIN driver d ON d.tab_no = t.driver_tab
JOIN car c ON c.plate_no = t.car_plate
WHERE c.brand = 'ГАЗель';

-- 3) Количество автомобилей в плохом техническом состоянии
SELECT COUNT(*) AS bad_cars_count
FROM car
WHERE tech_state = 'плохое';

-- 4) Водители, которые чаще всего ездят по данному маршруту
SELECT d.fio, COUNT(*) AS trips_count
FROM trip t
JOIN driver d ON d.tab_no = t.driver_tab
WHERE t.destination = 'Псков'
GROUP BY d.tab_no, d.fio
ORDER BY trips_count DESC
LIMIT 1;

-- =====================================================
-- Билет № 16. Спорт
-- =====================================================
CREATE TABLE sport (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit TEXT,
    world_record REAL,
    record_date DATE,
    record_direction TEXT DEFAULT 'min'
);

CREATE TABLE athlete (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    birth_year INTEGER,
    team TEXT,
    rank TEXT
);

CREATE TABLE competition (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    date DATE,
    place TEXT
);

CREATE TABLE result (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    athlete_id INTEGER REFERENCES athlete(id),
    sport_id INTEGER REFERENCES sport(id),
    competition_id INTEGER REFERENCES competition(id),
    result_value REAL,
    place INTEGER
);

-- 1) Распределение мест на соревновании «открытый чемпионат» в Чебоксарах по шахматам в 2024 г.
SELECT a.fio, r.place, r.result_value
FROM result r
JOIN athlete a ON a.id = r.athlete_id
JOIN sport s ON s.id = r.sport_id
JOIN competition c ON c.id = r.competition_id
WHERE c.name = 'открытый чемпионат'
  AND c.place = 'Чебоксары'
  AND s.name = 'шахматы'
  AND strftime('%Y', c.date) = '2024'
ORDER BY r.place;

-- 2) Спортсмены, выступающие более чем в 3 видах спорта
SELECT a.fio, COUNT(DISTINCT r.sport_id) AS sports_count
FROM result r
JOIN athlete a ON a.id = r.athlete_id
GROUP BY a.id, a.fio
HAVING COUNT(DISTINCT r.sport_id) > 3;

-- 3) Спортсмены, превысившие мировые рекорды
SELECT DISTINCT a.fio, s.name AS sport, r.result_value, s.world_record
FROM result r
JOIN athlete a ON a.id = r.athlete_id
JOIN sport s ON s.id = r.sport_id
WHERE (s.record_direction = 'min' AND r.result_value < s.world_record)
   OR (s.record_direction = 'max' AND r.result_value > s.world_record);

-- 4) Наилучший результат спортсмена «Санаев» в виде спорта «бег»
SELECT a.fio, s.name, s.record_direction,
       CASE WHEN s.record_direction = 'min' THEN MIN(r.result_value)
            ELSE MAX(r.result_value) END AS best_result
FROM result r
JOIN athlete a ON a.id = r.athlete_id
JOIN sport s ON s.id = r.sport_id
WHERE a.fio LIKE '%Санаев%'
  AND s.name = 'бег'
GROUP BY a.id, a.fio, s.name, s.record_direction;

-- =====================================================
-- Билет № 17. Домоуправление
-- =====================================================
CREATE TABLE house (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number INTEGER NOT NULL
);

CREATE TABLE apartment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    house_id INTEGER REFERENCES house(id),
    number INTEGER NOT NULL,
    residents INTEGER NOT NULL,
    area REAL NOT NULL
);

CREATE TABLE payment_type (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit_type TEXT NOT NULL,
    price_per_unit REAL NOT NULL
);

CREATE TABLE payment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    apartment_id INTEGER REFERENCES apartment(id),
    payment_type_id INTEGER REFERENCES payment_type(id),
    month INTEGER NOT NULL,
    year INTEGER NOT NULL,
    amount REAL NOT NULL,
    payment_date DATE
);

-- 1) Сумма месячной оплаты для всех квартир дома № 5
SELECT SUM(p.amount) AS total_month_payment
FROM payment p
JOIN apartment a ON a.id = p.apartment_id
JOIN house h ON h.id = a.house_id
WHERE h.number = 5
  AND p.month = CAST(strftime('%m', 'now') AS INTEGER)
  AND p.year = CAST(strftime('%Y', 'now') AS INTEGER);

-- 2) Задолженность по «теплоснабжению» квартиры № 12 дома № 5
SELECT COALESCE(SUM(p.amount), 0) AS debt
FROM payment p
JOIN apartment a ON a.id = p.apartment_id
JOIN house h ON h.id = a.house_id
JOIN payment_type pt ON pt.id = p.payment_type_id
WHERE h.number = 5
  AND a.number = 12
  AND pt.name = 'теплоснабжение'
  AND p.payment_date IS NULL;

-- 3) Общее число жильцов дома № 5
SELECT SUM(a.residents) AS total_residents
FROM apartment a
JOIN house h ON h.id = a.house_id
WHERE h.number = 5;

-- 4) Квартиры без задолженностей на начало текущего года
SELECT a.number AS apartment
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
);

-- =====================================================
-- Билет № 18. Личные данные о студентах
-- =====================================================
CREATE TABLE faculty (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    places INTEGER
);

CREATE TABLE study_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    faculty_id INTEGER REFERENCES faculty(id)
);

CREATE TABLE student (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    birth_date DATE,
    course INTEGER,
    marital_status TEXT,
    family_info TEXT
);

CREATE TABLE student_group (
    student_id INTEGER REFERENCES student(id),
    group_id INTEGER REFERENCES study_group(id),
    scholarship REAL DEFAULT 0,
    enrollment_year INTEGER,
    PRIMARY KEY (student_id, group_id)
);

-- 1) Количество студентов на каждом курсе
SELECT s.course, COUNT(DISTINCT s.id) AS students_count
FROM student s
GROUP BY s.course
ORDER BY s.course;

-- 2) Суммарная стипендия группы
SELECT g.number, SUM(sg.scholarship) AS total_scholarship
FROM student_group sg
JOIN study_group g ON g.id = sg.group_id
WHERE g.number = 'ИС-21-01'
GROUP BY g.id, g.number;

-- 3) Список групп факультета «ИТ» с численностью студентов
SELECT g.number, COUNT(sg.student_id) AS students_count
FROM study_group g
JOIN faculty f ON f.id = g.faculty_id
LEFT JOIN student_group sg ON sg.group_id = g.id
WHERE f.name = 'ИТ'
GROUP BY g.id, g.number;

-- 4) Студенты, не достигшие 18 лет к моменту зачисления
SELECT s.fio, s.birth_date, sg.enrollment_year
FROM student_group sg
JOIN student s ON s.id = sg.student_id
WHERE date(sg.enrollment_year || '-09-01') < date(s.birth_date, '+18 years');

-- =====================================================
-- Билет № 19. Персональные ЭВМ
-- =====================================================
CREATE TABLE manufacturer (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    location TEXT
);

CREATE TABLE pc_model (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    manufacturer_id INTEGER REFERENCES manufacturer(id),
    name TEXT NOT NULL,
    processor TEXT,
    clock_freq REAL,
    ram INTEGER,
    hdd INTEGER,
    release_date DATE
);

CREATE TABLE seller (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT,
    phone TEXT
);

CREATE TABLE offer (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pc_model_id INTEGER REFERENCES pc_model(id),
    seller_id INTEGER REFERENCES seller(id),
    batch_volume INTEGER,
    batch_price REAL
);

-- 1) Фирма, представившая самую новую модель на базе процессора INTEL Xeon E5-2680 v4
SELECT m.name AS manufacturer, p.name AS model, p.release_date
FROM pc_model p
JOIN manufacturer m ON m.id = p.manufacturer_id
WHERE p.processor = 'INTEL Xeon E5-2680 v4'
ORDER BY p.release_date DESC
LIMIT 1;

-- 2) Модель с наибольшей тактовой частотой, выпускаемая на Тайване
SELECT p.name AS model, p.clock_freq, m.name AS manufacturer
FROM pc_model p
JOIN manufacturer m ON m.id = p.manufacturer_id
WHERE m.location = 'Тайвань'
ORDER BY p.clock_freq DESC
LIMIT 1;

-- 3) Фирма, представляющая на рынке товары на наибольшую сумму
SELECT m.name AS manufacturer,
       SUM(o.batch_volume * o.batch_price) AS total_value
FROM manufacturer m
JOIN pc_model p ON p.manufacturer_id = m.id
JOIN offer o ON o.pc_model_id = p.id
GROUP BY m.id, m.name
ORDER BY total_value DESC
LIMIT 1;

-- 4) Города, в которых выпускаются ПЭВМ на базе процессора INTEL Xeon E5-2680 v4
SELECT DISTINCT m.location AS city
FROM pc_model p
JOIN manufacturer m ON m.id = p.manufacturer_id
WHERE p.processor = 'INTEL Xeon E5-2680 v4';

-- =====================================================
-- Билет № 20. Судоходство
-- =====================================================
CREATE TABLE ship (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    displacement REAL,
    home_port TEXT,
    captain TEXT
);

CREATE TABLE port (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT,
    category TEXT
);

CREATE TABLE visit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ship_id INTEGER REFERENCES ship(id),
    port_id INTEGER REFERENCES port(id),
    arrival_date DATE NOT NULL,
    departure_date DATE,
    berth_no INTEGER,
    purpose TEXT
);

-- 1) Корабли, посещавшие Владивосток зимой 2024/2025 г.
SELECT DISTINCT s.name
FROM visit v
JOIN ship s ON s.id = v.ship_id
JOIN port p ON p.id = v.port_id
WHERE p.name = 'Владивосток'
  AND v.arrival_date BETWEEN '2024-12-01' AND '2025-02-28';

-- 2) Когда корабль «Кузнецов» посещал порт Астрахань с целью «починка такелажа»
SELECT v.arrival_date, v.departure_date, v.berth_no
FROM visit v
JOIN ship s ON s.id = v.ship_id
JOIN port p ON p.id = v.port_id
WHERE s.name = 'Кузнецов'
  AND p.name = 'Астрахань'
  AND v.purpose = 'починка такелажа';

-- 3) Страны, в которые никогда не заходят корабли с целью «туризм»
SELECT DISTINCT p.country
FROM port p
WHERE p.country NOT IN (
    SELECT p2.country
    FROM visit v
    JOIN port p2 ON p2.id = v.port_id
    WHERE v.purpose = 'туризм'
);

-- 4) С какой целью чаще всего заходят корабли в порт Санкт-Петербург
SELECT v.purpose, COUNT(*) AS visits_count
FROM visit v
JOIN port p ON p.id = v.port_id
WHERE p.name = 'Санкт-Петербург'
GROUP BY v.purpose
ORDER BY visits_count DESC
LIMIT 1;

-- =====================================================
-- Билет № 21. Поликлиника
-- =====================================================
CREATE TABLE patient (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    birth_date DATE,
    social_status TEXT,
    current_state TEXT
);

CREATE TABLE doctor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    position TEXT,
    qualification TEXT,
    specialization TEXT
);

CREATE TABLE disease (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE treatment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER REFERENCES patient(id),
    doctor_id INTEGER REFERENCES doctor(id),
    disease_id INTEGER REFERENCES disease(id),
    outpatient INTEGER,
    disability_days INTEGER,
    dispensary INTEGER,
    start_date DATE,
    outcome TEXT
);

-- 1) Случаи лечения «язвы желудка» врачом-невропатологом
SELECT p.fio AS patient, d.fio AS doctor, d.specialization,
       t.start_date, t.outcome
FROM treatment t
JOIN patient p ON p.id = t.patient_id
JOIN doctor d ON d.id = t.doctor_id
JOIN disease dis ON dis.id = t.disease_id
WHERE dis.name = 'язва желудка'
  AND d.specialization = 'невропатолог';

-- 2) Врачи, которые работают исключительно с пенсионерами
SELECT d.fio
FROM doctor d
WHERE EXISTS (
        SELECT 1 FROM treatment t
        WHERE t.doctor_id = d.id
      )
  AND NOT EXISTS (
        SELECT 1
        FROM treatment t
        JOIN patient p ON p.id = t.patient_id
        WHERE t.doctor_id = d.id
          AND COALESCE(p.social_status, '') <> 'пенсионер'
      );

-- 3) Процент смертности от заболевания «кариес»
SELECT ROUND(
           SUM(CASE WHEN t.outcome = 'умер' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
       ) AS mortality_percent
FROM treatment t
JOIN disease d ON d.id = t.disease_id
WHERE d.name = 'кариес';

-- 4) Пациенты, которые болели всеми болезнями из справочника
SELECT p.fio, COUNT(DISTINCT t.disease_id) AS diseases_count
FROM patient p
JOIN treatment t ON t.patient_id = p.id
GROUP BY p.id, p.fio
HAVING COUNT(DISTINCT t.disease_id) = (SELECT COUNT(*) FROM disease);

-- =====================================================
-- Билет № 22. Зоопарк
-- =====================================================
CREATE TABLE species (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    daily_food REAL,
    family TEXT,
    continent TEXT
);

CREATE TABLE enclosure (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    complex_name TEXT NOT NULL,
    room_number TEXT NOT NULL,
    has_water INTEGER NOT NULL DEFAULT 0,
    has_heating INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE settlement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    species_id INTEGER REFERENCES species(id),
    enclosure_id INTEGER REFERENCES enclosure(id),
    animals_count INTEGER NOT NULL,
    breeding INTEGER NOT NULL DEFAULT 0
);

-- 1) Суточное потребление корма обитателями комплекса «приматы»
SELECT SUM(s.daily_food * st.animals_count) AS daily_food_total
FROM settlement st
JOIN species s ON s.id = st.species_id
JOIN enclosure e ON e.id = st.enclosure_id
WHERE e.complex_name = 'приматы';

-- 2) Случаи размножения «карликового гиппопотама» в помещении без водоёма
SELECT e.complex_name, e.room_number, st.animals_count
FROM settlement st
JOIN species s ON s.id = st.species_id
JOIN enclosure e ON e.id = st.enclosure_id
WHERE s.name = 'карликовый гиппопотам'
  AND st.breeding = 1
  AND e.has_water = 0;

-- 3) Общая численность представителей семейства «псовые» в зоопарке
SELECT SUM(st.animals_count) AS total_animals
FROM settlement st
JOIN species s ON s.id = st.species_id
WHERE s.family = 'псовые';

-- 4) Все пары видов, которые содержатся в одном помещении
SELECT e.complex_name, e.room_number,
       s1.name AS species_1, s2.name AS species_2
FROM settlement a
JOIN settlement b
       ON a.enclosure_id = b.enclosure_id
      AND a.species_id < b.species_id
JOIN species s1 ON s1.id = a.species_id
JOIN species s2 ON s2.id = b.species_id
JOIN enclosure e ON e.id = a.enclosure_id;

-- =====================================================
-- Билет № 23. Шахматы
-- =====================================================
CREATE TABLE chess_player (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    surname TEXT NOT NULL,
    birth_date DATE,
    country TEXT,
    rank TEXT,
    world_champion_participant INTEGER,
    rating INTEGER,
    note TEXT
);

CREATE TABLE tournament (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT,
    city TEXT,
    date DATE,
    level TEXT
);

CREATE TABLE participation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tournament_id INTEGER REFERENCES tournament(id),
    player_id INTEGER REFERENCES chess_player(id),
    start_no INTEGER,
    place INTEGER
);

-- 1) Турнир с самым высоким средним рейтингом участников
SELECT t.name, AVG(p.rating) AS avg_rating
FROM tournament t
JOIN participation pa ON pa.tournament_id = t.id
JOIN chess_player p ON p.id = pa.player_id
GROUP BY t.id, t.name
ORDER BY avg_rating DESC
LIMIT 1;

-- 2) Турниры, где все призовые места заняли представители страны-хозяина
SELECT t.name, t.country, t.city, t.date
FROM tournament t
WHERE EXISTS (
        SELECT 1 FROM participation p
        WHERE p.tournament_id = t.id AND p.place <= 3
      )
  AND NOT EXISTS (
        SELECT 1
        FROM participation p
        JOIN chess_player cp ON cp.id = p.player_id
        WHERE p.tournament_id = t.id
          AND p.place <= 3
          AND cp.country <> t.country
      );

-- 3) Шахматисты, занявшие не менее трёх призовых мест в течение 2024 г.
SELECT cp.surname, COUNT(*) AS prizes_2024
FROM participation p
JOIN chess_player cp ON cp.id = p.player_id
JOIN tournament t ON t.id = p.tournament_id
WHERE p.place <= 3
  AND strftime('%Y', t.date) = '2024'
GROUP BY cp.id, cp.surname
HAVING COUNT(*) >= 3;

-- 4) Турниры, в которых участник с самым высоким рейтингом занял последнее место
WITH ranked AS (
    SELECT pa.tournament_id, pa.player_id, pa.place, cp.rating,
           RANK() OVER (PARTITION BY pa.tournament_id ORDER BY cp.rating DESC) AS rating_rank,
           MAX(pa.place) OVER (PARTITION BY pa.tournament_id) AS last_place
    FROM participation pa
    JOIN chess_player cp ON cp.id = pa.player_id
)
SELECT t.name
FROM tournament t
JOIN ranked r ON r.tournament_id = t.id
WHERE r.rating_rank = 1
  AND r.place = r.last_place;

-- =====================================================
-- Билет № 24. Добыча полезных ископаемых
-- =====================================================
CREATE TABLE mineral (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit TEXT,
    annual_need REAL,
    price REAL,
    type TEXT
);

CREATE TABLE export_point (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    capacity REAL
);

CREATE TABLE deposit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    reserves REAL NOT NULL,
    mining_method TEXT,
    annual_output REAL NOT NULL,
    cost_per_unit REAL
);

CREATE TABLE deposit_mineral (
    deposit_id INTEGER REFERENCES deposit(id),
    mineral_id INTEGER REFERENCES mineral(id),
    export_point_id INTEGER REFERENCES export_point(id),
    PRIMARY KEY (deposit_id, mineral_id, export_point_id)
);

-- 1) Месторождения, которые будут исчерпаны через 5 лет при росте добычи на 10% в год
SELECT d.name, d.reserves, d.annual_output,
       ROUND(d.annual_output * (POWER(1.1, 5) - 1) / 0.1, 2) AS need_5_years
FROM deposit d
WHERE d.reserves < d.annual_output * (POWER(1.1, 5) - 1) / 0.1;

-- 2) Ископаемые, потребность в которых не удовлетворяется
SELECT m.name, m.annual_need, SUM(d.annual_output) AS total_output
FROM mineral m
JOIN deposit_mineral dm ON dm.mineral_id = m.id
JOIN deposit d ON d.id = dm.deposit_id
GROUP BY m.id, m.name, m.annual_need
HAVING SUM(d.annual_output) < m.annual_need;

-- 3) Ископаемые, добываемые в «Эльдорадо», и прибыльность их добычи
SELECT DISTINCT m.name, m.type,
       CASE WHEN m.price > d.cost_per_unit THEN 'прибыльно' ELSE 'неприбыльно' END AS profitability
FROM deposit d
JOIN deposit_mineral dm ON dm.deposit_id = d.id
JOIN mineral m ON m.id = dm.mineral_id
WHERE d.name = 'Эльдорадо';

-- 4) Места, где добывается «твёрдое топливо» открытым способом
SELECT DISTINCT d.name AS deposit, ep.name AS export_point
FROM deposit d
JOIN deposit_mineral dm ON dm.deposit_id = d.id
JOIN mineral m ON m.id = dm.mineral_id
JOIN export_point ep ON ep.id = dm.export_point_id
WHERE m.type = 'твёрдое топливо'
  AND d.mining_method = 'открытый';

-- =====================================================
-- Билет № 25. Телефонная станция
-- =====================================================
CREATE TABLE pbx (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    district_code TEXT NOT NULL,
    numbers_count INTEGER
);

CREATE TABLE subscriber (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone_number TEXT NOT NULL,
    surname TEXT NOT NULL,
    address TEXT,
    blocker INTEGER DEFAULT 0,
    note TEXT,
    paired_number TEXT,
    debt REAL DEFAULT 0,
    install_date DATE,
    pbx_id INTEGER REFERENCES pbx(id)
);

-- 1) Пары сблокированных телефонов
SELECT paired_number, GROUP_CONCAT(phone_number) AS phones,
       GROUP_CONCAT(surname) AS subscribers
FROM subscriber
WHERE paired_number IS NOT NULL
GROUP BY paired_number
HAVING COUNT(*) > 1;

-- 2) АТС, районы действия которых перекрываются
SELECT a.code AS pbx_1, b.code AS pbx_2, a.district_code
FROM pbx a
JOIN pbx b ON a.district_code = b.district_code AND a.id < b.id;

-- 3) Телефоны группового пользования: номера и фамилии абонентов
SELECT s.paired_number, s.phone_number, s.surname
FROM subscriber s
WHERE s.paired_number IN (
    SELECT paired_number
    FROM subscriber
    WHERE paired_number IS NOT NULL
    GROUP BY paired_number
    HAVING COUNT(*) > 1
)
ORDER BY s.paired_number, s.phone_number;

-- 4) Абоненты АТС 47 с задолженностью более 100 руб.
SELECT s.surname, s.phone_number, s.debt
FROM subscriber s
JOIN pbx p ON p.id = s.pbx_id
WHERE p.code = '47'
  AND s.debt > 100;

-- =====================================================
-- Билет № 26. Производство
-- =====================================================
CREATE TABLE product_item (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    is_typical INTEGER,
    purpose TEXT,
    annual_output INTEGER
);

CREATE TABLE enterprise (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    phone TEXT
);

CREATE TABLE material (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT,
    unit TEXT,
    price REAL
);

CREATE TABLE specification (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES product_item(id),
    material_id INTEGER REFERENCES material(id),
    quantity REAL NOT NULL,
    spec_date DATE,
    cancel_date DATE
);

CREATE TABLE production (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES product_item(id),
    enterprise_id INTEGER REFERENCES enterprise(id),
    year INTEGER NOT NULL,
    output_volume INTEGER NOT NULL
);

-- 1) Изделие, в которое входит больше всего материалов типа «цветной металл»
SELECT p.name, COUNT(DISTINCT m.id) AS materials_count
FROM product_item p
JOIN specification sp ON sp.product_id = p.id
JOIN material m ON m.id = sp.material_id
WHERE m.type = 'цветной металл'
  AND (sp.cancel_date IS NULL OR sp.cancel_date >= date('now'))
GROUP BY p.id, p.name
ORDER BY materials_count DESC
LIMIT 1;

-- 2) Изделия, которые не производились в 2025 г.
SELECT p.code, p.name
FROM product_item p
WHERE NOT EXISTS (
    SELECT 1 FROM production pr
    WHERE pr.product_id = p.id AND pr.year = 2025
);

-- 3) Изделия, у которых затраты на материалы в 2025 г. снизились по сравнению с 2024 г.
SELECT name, cost_2024, cost_2025
FROM (
    SELECT p.name,
           (SELECT SUM(pr.output_volume * m.price * sp.quantity)
            FROM production pr
            JOIN specification sp ON sp.product_id = p.id
            JOIN material m ON m.id = sp.material_id
            WHERE pr.product_id = p.id AND pr.year = 2024) AS cost_2024,
           (SELECT SUM(pr.output_volume * m.price * sp.quantity)
            FROM production pr
            JOIN specification sp ON sp.product_id = p.id
            JOIN material m ON m.id = sp.material_id
            WHERE pr.product_id = p.id AND pr.year = 2025) AS cost_2025
    FROM product_item p
)
WHERE cost_2025 < cost_2024;

-- 4) Среднемесячный расход материала «лапша» в 2025 г.
SELECT ROUND(SUM(pr.output_volume * sp.quantity) / 12.0, 2) AS avg_month_consumption
FROM production pr
JOIN specification sp ON sp.product_id = pr.product_id
JOIN material m ON m.id = sp.material_id
WHERE m.name = 'лапша'
  AND pr.year = 2025;

-- =====================================================
-- Билет № 27. Сеть магазинов
-- =====================================================
CREATE TABLE owner (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    address TEXT,
    district TEXT,
    phone TEXT,
    birth_date DATE
);

CREATE TABLE shop (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    district TEXT,
    phone TEXT,
    charter_capital REAL NOT NULL,
    profile TEXT
);

CREATE TABLE ownership (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER REFERENCES owner(id),
    shop_id INTEGER REFERENCES shop(id),
    contribution REAL NOT NULL,
    reg_no TEXT,
    reg_date DATE
);

CREATE TABLE supplier (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT
);

CREATE TABLE supply (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER REFERENCES supplier(id),
    shop_id INTEGER REFERENCES shop(id),
    cost REAL NOT NULL
);

-- 1) Самый молодой предприниматель, владеющий магазинами в районе «Невский»
SELECT o.fio, o.birth_date, s.name AS shop
FROM owner o
JOIN ownership ow ON ow.owner_id = o.id
JOIN shop s ON s.id = ow.shop_id
WHERE s.district = 'Невский'
ORDER BY o.birth_date DESC
LIMIT 1;

-- 2) Случаи регистрации владения лицами, не достигшими 18 лет
SELECT o.fio, o.birth_date, ow.reg_date, s.name AS shop
FROM ownership ow
JOIN owner o ON o.id = ow.owner_id
JOIN shop s ON s.id = ow.shop_id
WHERE ow.reg_date < date(o.birth_date, '+18 years');

-- 3) Случаи, когда более 50% уставного капитала магазина внесено предпринимателем из другого района
SELECT s.name AS shop, s.district AS shop_district,
       o.fio AS owner, o.district AS owner_district,
       SUM(ow.contribution) AS contribution,
       s.charter_capital
FROM ownership ow
JOIN shop s ON s.id = ow.shop_id
JOIN owner o ON o.id = ow.owner_id
WHERE o.district <> s.district
GROUP BY s.id, s.name, s.district, o.id, o.fio, o.district, s.charter_capital
HAVING SUM(ow.contribution) > 0.5 * s.charter_capital;

-- 4) Профили магазинов предпринимателя «Кузнецов» по убыванию вложенного капитала
SELECT s.profile, SUM(ow.contribution) AS invested
FROM ownership ow
JOIN owner o ON o.id = ow.owner_id
JOIN shop s ON s.id = ow.shop_id
WHERE o.fio LIKE '%Кузнецов%'
GROUP BY s.profile
ORDER BY invested DESC;

-- =====================================================
-- Билет № 28. Оптовая база
-- =====================================================
CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    stock_qty INTEGER,
    unit TEXT,
    unit_price REAL,
    description TEXT
);

CREATE TABLE supplier (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT
);

CREATE TABLE supply (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER REFERENCES supplier(id),
    product_id INTEGER REFERENCES product(id),
    supply_date DATE NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    invoice_no TEXT
);

-- 1) Поставщики, которые поставляют все товары
SELECT s.fio
FROM supplier s
JOIN supply sp ON sp.supplier_id = s.id
GROUP BY s.id, s.fio
HAVING COUNT(DISTINCT sp.product_id) = (SELECT COUNT(*) FROM product);

-- 2) Поставщик «коврика для мыши» с самой низкой средней ценой
SELECT s.fio, AVG(sp.price) AS avg_price
FROM supply sp
JOIN supplier s ON s.id = sp.supplier_id
JOIN product p ON p.id = sp.product_id
WHERE p.name = 'коврик для мыши'
GROUP BY s.id, s.fio
ORDER BY avg_price ASC
LIMIT 1;

-- 3) Товары, цены на которые никогда не повышались
SELECT p.name
FROM product p
WHERE NOT EXISTS (
    SELECT 1
    FROM supply earlier
    JOIN supply later
      ON later.product_id = earlier.product_id
     AND later.supply_date > earlier.supply_date
    WHERE earlier.product_id = p.id
      AND later.price > earlier.price
);

-- 4) На сколько единиц возросли поставки «инструмента» в 2025 г. по сравнению с 2024 г.
SELECT
    COALESCE(SUM(CASE WHEN strftime('%Y', sp.supply_date) = '2025' THEN sp.quantity END), 0)
  - COALESCE(SUM(CASE WHEN strftime('%Y', sp.supply_date) = '2024' THEN sp.quantity END), 0) AS delta
FROM supply sp
JOIN product p ON p.id = sp.product_id
WHERE p.name = 'инструмент';

-- =====================================================
-- Билет № 29. Программные продукты
-- =====================================================
CREATE TABLE software_product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    version TEXT,
    type TEXT,
    firm TEXT,
    release_date DATE,
    application_area TEXT,
    license_price REAL
);

CREATE TABLE app_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    region TEXT,
    application_scope TEXT
);

CREATE TABLE installation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES software_product(id),
    user_id INTEGER REFERENCES app_user(id),
    install_cost REAL,
    install_date DATE,
    uninstall_date DATE,
    licenses_count INTEGER DEFAULT 1
);

-- 1) Прикладная область с наибольшей номенклатурой программных продуктов
SELECT application_area, COUNT(*) AS products_count
FROM software_product
GROUP BY application_area
ORDER BY products_count DESC
LIMIT 1;

-- 2) Затраты покупателя «Белый ветер» на приобретение/модификацию ПО в 2024 г.
SELECT SUM(i.install_cost + p.license_price * i.licenses_count) AS total_cost
FROM installation i
JOIN app_user u ON u.id = i.user_id
JOIN software_product p ON p.id = i.product_id
WHERE u.name = 'Белый ветер'
  AND strftime('%Y', i.install_date) = '2024';

-- 3) Продукты типа «серверные операционные системы» по убыванию популярности
SELECT p.name, p.version, COUNT(*) AS installations_count
FROM software_product p
LEFT JOIN installation i ON i.product_id = p.id
WHERE p.type = 'серверные операционные системы'
GROUP BY p.id, p.name, p.version
ORDER BY installations_count DESC;

-- =====================================================
-- Билет № 30. Университет
-- =====================================================
CREATE TABLE teacher (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    address TEXT,
    position TEXT,
    degree TEXT
);

CREATE TABLE discipline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    hours INTEGER,
    control_type TEXT,
    cycle TEXT
);

CREATE TABLE department (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    head_teacher_id INTEGER REFERENCES teacher(id)
);

CREATE TABLE schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    teacher_id INTEGER REFERENCES teacher(id),
    discipline_id INTEGER REFERENCES discipline(id),
    room TEXT NOT NULL,
    lesson_date DATE NOT NULL,
    lesson_time TEXT NOT NULL,
    group_code TEXT NOT NULL
);

-- 1) Преподаватель, который был «без работы» весной 2024 г.
SELECT t.fio
FROM teacher t
WHERE NOT EXISTS (
    SELECT 1 FROM schedule s
    WHERE s.teacher_id = t.id
      AND s.lesson_date BETWEEN '2024-03-01' AND '2024-05-31'
);

-- 2) Возможные «накладки» аудиторий в расписании
SELECT room, lesson_date, lesson_time, COUNT(*) AS lessons_count,
       GROUP_CONCAT(group_code) AS groups
FROM schedule
GROUP BY room, lesson_date, lesson_time
HAVING COUNT(*) > 1;

-- 3) Расписание занятий группы «303ИС» на март 2025 г.
SELECT s.lesson_date, s.lesson_time, s.room,
       d.name AS discipline, t.fio AS teacher
FROM schedule s
JOIN discipline d ON d.id = s.discipline_id
JOIN teacher t ON t.id = s.teacher_id
WHERE s.group_code = '303ИС'
  AND strftime('%Y-%m', s.lesson_date) = '2025-03'
ORDER BY s.lesson_date, s.lesson_time;

-- 4) Для каждой группы доля дисциплин каждого цикла в процентах
WITH group_cycles AS (
    SELECT s.group_code, d.cycle,
           COUNT(DISTINCT d.id) AS disciplines_count
    FROM schedule s
    JOIN discipline d ON d.id = s.discipline_id
    GROUP BY s.group_code, d.cycle
)
SELECT group_code, cycle, disciplines_count,
       ROUND(disciplines_count * 100.0 /
             SUM(disciplines_count) OVER (PARTITION BY group_code), 2) AS percent
FROM group_cycles;
