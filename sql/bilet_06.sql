-- Билет № 6. Научные конференции
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE scientist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    organization TEXT,
    country TEXT,
    degree TEXT
);

CREATE TABLE conference (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    place TEXT,
    date DATE NOT NULL
);

CREATE TABLE participation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scientist_id INTEGER REFERENCES scientist(id),
    conference_id INTEGER REFERENCES conference(id),
    participation_type TEXT,
    topic TEXT,
    published INTEGER NOT NULL DEFAULT 0
);

-- Связи: scientist ∞ — ∞ conference через participation (тип участия, тема доклада, признак публикации).

-- ============ ВЫБОРКИ ============
-- 1) Учёные, имевшие публикации в 2024 г., и число публикаций
SELECT s.name, COUNT(*) AS publications
FROM participation p
JOIN scientist s ON s.id = p.scientist_id
JOIN conference c ON c.id = p.conference_id
WHERE p.published = 1
  AND strftime('%Y', c.date) = '2024'
GROUP BY s.id, s.name
ORDER BY publications DESC;

-- 2) Конференции, материалы которых не опубликованы
SELECT c.name, c.place, c.date
FROM conference c
WHERE NOT EXISTS (
        SELECT 1 FROM participation p
        WHERE p.conference_id = c.id AND p.published = 1
      );

-- 3) Конференция, в которой участвовало больше всего докторов наук
SELECT c.name, COUNT(DISTINCT s.id) AS doctors
FROM conference c
JOIN participation p ON p.conference_id = c.id
JOIN scientist s ON s.id = p.scientist_id
WHERE s.degree LIKE '%доктор%'
GROUP BY c.id, c.name
ORDER BY doctors DESC
LIMIT 1;

-- 4) Конференции с указанием числа представленных стран
SELECT c.name, COUNT(DISTINCT s.country) AS countries_count
FROM conference c
LEFT JOIN participation p ON p.conference_id = c.id
LEFT JOIN scientist s ON s.id = p.scientist_id
GROUP BY c.id, c.name
ORDER BY c.date;
