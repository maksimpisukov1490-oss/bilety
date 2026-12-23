-- Билет № 4. Справочная аптек
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE pharmacy (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number INTEGER NOT NULL,
    specialization TEXT,
    district TEXT NOT NULL,
    phone TEXT
);

CREATE TABLE disease (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE medicine (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    manufacturer TEXT,
    type TEXT,
    dosage TEXT,
    price REAL NOT NULL
);

CREATE TABLE pharmacy_medicine (
    pharmacy_id INTEGER REFERENCES pharmacy(id),
    medicine_id INTEGER REFERENCES medicine(id),
    quantity INTEGER NOT NULL DEFAULT 0,
    expiry_date DATE,
    PRIMARY KEY (pharmacy_id, medicine_id)
);

CREATE TABLE medicine_indication (
    medicine_id INTEGER REFERENCES medicine(id),
    disease_id INTEGER REFERENCES disease(id),
    PRIMARY KEY (medicine_id, disease_id)
);

CREATE TABLE medicine_contraindication (
    medicine_id INTEGER REFERENCES medicine(id),
    disease_id INTEGER REFERENCES disease(id),
    PRIMARY KEY (medicine_id, disease_id)
);

-- Связи: pharmacy ∞ — ∞ medicine через pharmacy_medicine (наличие, срок годности); medicine ∞ — ∞ disease через medicine_indication (показания) и medicine_contraindication (противопоказания).

-- ============ ВЫБОРКИ ============
-- 1) Болезнь, которой чаще всего страдают жители района «Аврора» (по ассортименту аптек)
SELECT d.name AS disease, COUNT(DISTINCT m.id) AS medicines_count
FROM pharmacy p
JOIN pharmacy_medicine pm ON pm.pharmacy_id = p.id
JOIN medicine m ON m.id = pm.medicine_id
JOIN medicine_indication mi ON mi.medicine_id = m.id
JOIN disease d ON d.id = mi.disease_id
WHERE p.district = 'Аврора'
GROUP BY d.id, d.name
ORDER BY medicines_count DESC
LIMIT 1;

-- 2) Убытки аптеки № 7 от лекарств с истекающим в течение месяца сроком годности
SELECT p.number AS pharmacy,
       SUM(pm.quantity * m.price) AS loss
FROM pharmacy p
JOIN pharmacy_medicine pm ON pm.pharmacy_id = p.id
JOIN medicine m ON m.id = pm.medicine_id
WHERE p.number = 7
  AND pm.expiry_date BETWEEN date('now') AND date('now', '+1 month');

-- 3) Аптеки, где дешевле всего анальгин
SELECT p.number AS pharmacy, p.district, m.price
FROM pharmacy p
JOIN pharmacy_medicine pm ON pm.pharmacy_id = p.id
JOIN medicine m ON m.id = pm.medicine_id
WHERE LOWER(m.name) = 'анальгин'
ORDER BY m.price ASC, p.number;

-- 4) Лекарства, подходящие больному с болезнями «цирроз печени» и «ветрянка» одновременно
SELECT m.name, m.type, m.dosage, m.price
FROM medicine m
WHERE m.id IN (
        SELECT mi.medicine_id
        FROM medicine_indication mi
        JOIN disease d ON d.id = mi.disease_id
        WHERE d.name IN ('цирроз печени', 'ветрянка')
    )
  AND NOT EXISTS (
        SELECT 1
        FROM medicine_contraindication mc
        JOIN disease d ON d.id = mc.disease_id
        WHERE mc.medicine_id = m.id
          AND d.name IN ('цирроз печени', 'ветрянка')
    );
