-- Билет № 9. Городской транспорт
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: transport_type 1 — ∞ route: один вид транспорта имеет несколько маршрутов с разными пунктами и расстоянием.

-- ============ ВЫБОРКИ ============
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
