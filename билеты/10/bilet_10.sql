-- Билет № 10. Аэропорт
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: aircraft ∞ — ∞ route через flight (рейс: борт, маршрут, дата/время вылета и прилёта, проданные билеты).

-- ============ ВЫБОРКИ ============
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
