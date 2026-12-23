-- Билет № 26. Производство
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE product_item (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    is_typical INTEGER,
    purpose TEXT,
    annual_output INTEGER
);

CREATE TABLE enterprise (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    phone TEXT
);

CREATE TABLE material (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT,
    unit TEXT,
    price REAL
);

CREATE TABLE specification (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES product_item(id),
    material_id INTEGER REFERENCES material(id),
    quantity REAL NOT NULL,
    spec_date DATE,
    cancel_date DATE
);

CREATE TABLE production (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES product_item(id),
    enterprise_id INTEGER REFERENCES enterprise(id),
    year INTEGER NOT NULL,
    output_volume INTEGER NOT NULL
);

-- Связи: product_item ∞ — ∞ material через specification; product_item ∞ — ∞ enterprise через production (год и объём выпуска).

-- ============ ВЫБОРКИ ============
-- 1) Изделие, в которое входит больше всего материалов типа «цветной металл»
SELECT p.name, COUNT(DISTINCT m.id) AS materials_count
FROM product_item p
JOIN specification sp ON sp.product_id = p.id
JOIN material m ON m.id = sp.material_id
WHERE m.type = 'цветной металл'
  AND (sp.cancel_date IS NULL OR sp.cancel_date >= date('now'))
GROUP BY p.id, p.name
ORDER BY materials_count DESC
LIMIT 1;

-- 2) Изделия, которые не производились в 2025 г.
SELECT p.code, p.name
FROM product_item p
WHERE NOT EXISTS (
    SELECT 1 FROM production pr
    WHERE pr.product_id = p.id AND pr.year = 2025
);

-- 3) Изделия, у которых затраты на материалы в 2025 г. снизились по сравнению с 2024 г.
SELECT name, cost_2024, cost_2025
FROM (
    SELECT p.name,
           (SELECT SUM(pr.output_volume * m.price * sp.quantity)
            FROM production pr
            JOIN specification sp ON sp.product_id = p.id
            JOIN material m ON m.id = sp.material_id
            WHERE pr.product_id = p.id AND pr.year = 2024) AS cost_2024,
           (SELECT SUM(pr.output_volume * m.price * sp.quantity)
            FROM production pr
            JOIN specification sp ON sp.product_id = p.id
            JOIN material m ON m.id = sp.material_id
            WHERE pr.product_id = p.id AND pr.year = 2025) AS cost_2025
    FROM product_item p
)
WHERE cost_2025 < cost_2024;

-- 4) Среднемесячный расход материала «лапша» в 2025 г.
SELECT ROUND(SUM(pr.output_volume * sp.quantity) / 12.0, 2) AS avg_month_consumption
FROM production pr
JOIN specification sp ON sp.product_id = pr.product_id
JOIN material m ON m.id = sp.material_id
WHERE m.name = 'лапша'
  AND pr.year = 2025;
