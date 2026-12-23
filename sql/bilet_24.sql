-- Билет № 24. Добыча полезных ископаемых
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: deposit ∞ — ∞ mineral через deposit_mineral; пункт вывоза (export_point) связан с парой «месторождение — ископаемое», поэтому одно ископаемое может вывозиться с разных пунктов.

-- ============ ВЫБОРКИ ============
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
