-- Билет № 19. Персональные ЭВМ
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: manufacturer 1 — ∞ pc_model ∞ — ∞ seller через offer (объём партии рыночного предложения, цена партии).

-- ============ ВЫБОРКИ ============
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
