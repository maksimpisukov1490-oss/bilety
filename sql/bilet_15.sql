-- Билет № 15. Автотранспортное предприятие
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: car ∞ — ∞ driver через trip (дата выезда/прибытия, место назначения, расстояние, расход топлива, масса груза).

-- ============ ВЫБОРКИ ============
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
