-- Билет № 14. Сельскохозяйственные работы
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE enterprise (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    reg_date DATE,
    ownership TEXT,
    workers INTEGER,
    main_product TEXT,
    advanced INTEGER,
    profit REAL,
    note TEXT
);

CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit TEXT,
    purchase_price REAL
);

CREATE TABLE supply (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    enterprise_id INTEGER REFERENCES enterprise(id),
    product_id INTEGER REFERENCES product(id),
    supply_date DATE,
    volume REAL,
    cost_price REAL
);

-- Связи: enterprise ∞ — ∞ product через supply (дата поставки, объём, себестоимость поставщика).

-- ============ ВЫБОРКИ ============
-- 1) Нерентабельные предприятия текущего года
SELECT e.name, e.profit
FROM enterprise e
WHERE e.profit < 0;

-- 2) Вид собственности предприятия, ведущего в поставке продукта «банан»
SELECT e.ownership, SUM(s.volume) AS total_volume
FROM supply s
JOIN enterprise e ON e.id = s.enterprise_id
JOIN product p ON p.id = s.product_id
WHERE p.name = 'банан'
GROUP BY e.ownership
ORDER BY total_volume DESC
LIMIT 1;

-- 3) Объём дохода на одного работника в предприятии «КАМАЗ»
SELECT e.name, e.profit / e.workers AS profit_per_worker
FROM enterprise e
WHERE e.name = 'КАМАЗ';

-- 4) Продукты, у которых закупочная цена, как правило, ниже себестоимости производителя
SELECT p.name,
       AVG(p.purchase_price) AS avg_purchase_price,
       AVG(s.cost_price) AS avg_cost_price
FROM product p
JOIN supply s ON s.product_id = p.id
GROUP BY p.id, p.name
HAVING AVG(p.purchase_price) < AVG(s.cost_price);
