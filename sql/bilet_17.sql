-- Билет № 17. Домоуправление
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: house 1 — ∞ apartment ∞ — ∞ payment_type через payment (сумма, месяц/год, дата оплаты; payment_date IS NULL — задолженность). unit_type: «площадь» или «жилец».

-- ============ ВЫБОРКИ ============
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
