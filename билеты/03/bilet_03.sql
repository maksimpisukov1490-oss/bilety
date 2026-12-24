-- Билет № 3. Кулинария
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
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

-- Связи: dish ∞ — ∞ product через dish_product (количество, очерёдность добавления, число порций, предварительная обработка).

-- ============ ВЫБОРКИ ============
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
