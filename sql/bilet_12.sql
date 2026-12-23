-- Билет № 12. Операционная система
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE process (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    priority INTEGER,
    class TEXT NOT NULL,
    owner_id INTEGER
);

CREATE TABLE resource (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL
);

CREATE TABLE allocation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    process_id INTEGER REFERENCES process(id),
    resource_id INTEGER REFERENCES resource(id),
    requested INTEGER NOT NULL,
    allocated INTEGER NOT NULL DEFAULT 0
);

-- Связи: process ∞ — ∞ resource через allocation (запрошенное и выделенное количество). Классы процессов по убыванию приоритета: критический, серверный, нормальный, запасной.

-- ============ ВЫБОРКИ ============
-- 1) Процессы с запросами, превышающими возможности системы
SELECT p.name AS process, p.class, r.name AS resource,
       a.requested, r.quantity
FROM allocation a
JOIN process p ON p.id = a.process_id
JOIN resource r ON r.id = a.resource_id
WHERE a.requested > r.quantity;

-- 2) Очередь к ресурсу «файл data1» в порядке убывания приоритетов
SELECT p.name AS process, p.class, p.priority, a.requested, a.allocated
FROM allocation a
JOIN process p ON p.id = a.process_id
JOIN resource r ON r.id = a.resource_id
WHERE r.name = 'файл data1'
  AND a.allocated < a.requested
ORDER BY CASE p.class
            WHEN 'критический' THEN 4
            WHEN 'серверный' THEN 3
            WHEN 'нормальный' THEN 2
            ELSE 1
         END DESC,
         p.priority DESC;

-- 3) Ресурсы, в очередях к которым есть процессы с приоритетом выше владельцев ресурса
SELECT DISTINCT r.name AS resource
FROM allocation q
JOIN process pq ON pq.id = q.process_id
JOIN resource r ON r.id = q.resource_id
WHERE q.allocated < q.requested
  AND EXISTS (
      SELECT 1
      FROM allocation o
      JOIN process po ON po.id = o.process_id
      WHERE o.resource_id = q.resource_id
        AND o.allocated > 0
        AND (CASE pq.class
                WHEN 'критический' THEN 4
                WHEN 'серверный' THEN 3
                WHEN 'нормальный' THEN 2
                ELSE 1
             END) >
            (CASE po.class
                WHEN 'критический' THEN 4
                WHEN 'серверный' THEN 3
                WHEN 'нормальный' THEN 2
                ELSE 1
             END)
  );

-- 4) Владелец с самыми большими «аппетитами» в ценовом выражении
SELECT p.owner_id, SUM(a.requested * r.price) AS total_requested_value
FROM allocation a
JOIN process p ON p.id = a.process_id
JOIN resource r ON r.id = a.resource_id
GROUP BY p.owner_id
ORDER BY total_requested_value DESC
LIMIT 1;
