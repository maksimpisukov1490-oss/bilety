-- Билет № 27. Сеть магазинов
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: owner ∞ — ∞ shop через ownership (размер вклада, регистрационный номер и дата); supplier ∞ — ∞ shop через supply (стоимость поставки).

-- ============ ВЫБОРКИ ============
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
