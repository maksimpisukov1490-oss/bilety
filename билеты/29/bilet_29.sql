-- Билет № 29. Программные продукты
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE software_product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    version TEXT,
    type TEXT,
    firm TEXT,
    release_date DATE,
    application_area TEXT,
    license_price REAL
);

CREATE TABLE app_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    region TEXT,
    application_scope TEXT
);

CREATE TABLE installation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES software_product(id),
    user_id INTEGER REFERENCES app_user(id),
    install_cost REAL,
    install_date DATE,
    uninstall_date DATE,
    licenses_count INTEGER DEFAULT 1
);

-- Связи: software_product ∞ — ∞ app_user через installation (стоимость и дата инсталляции/деинсталляции, количество лицензий).

-- ============ ВЫБОРКИ ============
-- 1) Прикладная область с наибольшей номенклатурой программных продуктов
SELECT application_area, COUNT(*) AS products_count
FROM software_product
GROUP BY application_area
ORDER BY products_count DESC
LIMIT 1;

-- 2) Затраты покупателя «Белый ветер» на приобретение/модификацию ПО в 2024 г.
SELECT SUM(i.install_cost + p.license_price * i.licenses_count) AS total_cost
FROM installation i
JOIN app_user u ON u.id = i.user_id
JOIN software_product p ON p.id = i.product_id
WHERE u.name = 'Белый ветер'
  AND strftime('%Y', i.install_date) = '2024';

-- 3) Продукты типа «серверные операционные системы» по убыванию популярности
SELECT p.name, p.version, COUNT(*) AS installations_count
FROM software_product p
LEFT JOIN installation i ON i.product_id = p.id
WHERE p.type = 'серверные операционные системы'
GROUP BY p.id, p.name, p.version
ORDER BY installations_count DESC;
