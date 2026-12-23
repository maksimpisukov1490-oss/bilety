-- Билет № 7. Авторемонтные мастерские
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: owner 1 — ∞ car 1 — ∞ repair_order ∞ — 1 mechanic; repair_order ∞ — 1 workshop. Наряд связывает автомобиль, механика и мастерскую.

-- ============ ВЫБОРКИ ============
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
