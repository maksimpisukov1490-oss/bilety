-- Билет № 20. Судоходство
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: ship ∞ — ∞ port через visit (дата прибытия/убытия, номер причала, цель посещения).

-- ============ ВЫБОРКИ ============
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
