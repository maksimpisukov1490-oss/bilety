-- Билет № 28. Оптовая база
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    stock_qty INTEGER,
    unit TEXT,
    unit_price REAL,
    description TEXT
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
    product_id INTEGER REFERENCES product(id),
    supply_date DATE NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    invoice_no TEXT
);

-- Связи: supplier ∞ — ∞ product через supply (срок поставки, количество, цена, номер счёта).

-- ============ ВЫБОРКИ ============
-- 1) Поставщики, которые поставляют все товары
SELECT s.fio
FROM supplier s
JOIN supply sp ON sp.supplier_id = s.id
GROUP BY s.id, s.fio
HAVING COUNT(DISTINCT sp.product_id) = (SELECT COUNT(*) FROM product);

-- 2) Поставщик «коврика для мыши» с самой низкой средней ценой
SELECT s.fio, AVG(sp.price) AS avg_price
FROM supply sp
JOIN supplier s ON s.id = sp.supplier_id
JOIN product p ON p.id = sp.product_id
WHERE p.name = 'коврик для мыши'
GROUP BY s.id, s.fio
ORDER BY avg_price ASC
LIMIT 1;

-- 3) Товары, цены на которые никогда не повышались
SELECT p.name
FROM product p
WHERE NOT EXISTS (
    SELECT 1
    FROM supply earlier
    JOIN supply later
      ON later.product_id = earlier.product_id
     AND later.supply_date > earlier.supply_date
    WHERE earlier.product_id = p.id
      AND later.price > earlier.price
);

-- 4) На сколько единиц возросли поставки «инструмента» в 2025 г. по сравнению с 2024 г.
SELECT
    COALESCE(SUM(CASE WHEN strftime('%Y', sp.supply_date) = '2025' THEN sp.quantity END), 0)
  - COALESCE(SUM(CASE WHEN strftime('%Y', sp.supply_date) = '2024' THEN sp.quantity END), 0) AS delta
FROM supply sp
JOIN product p ON p.id = sp.product_id
WHERE p.name = 'инструмент';
