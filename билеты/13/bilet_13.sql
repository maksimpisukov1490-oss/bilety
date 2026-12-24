-- Билет № 13. География
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE country (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    region TEXT,
    capital TEXT,
    area REAL,
    developed INTEGER,
    total_population INTEGER
);

CREATE TABLE nationality (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    language TEXT,
    total_population INTEGER
);

CREATE TABLE country_nationality (
    country_id INTEGER REFERENCES country(id),
    nationality_id INTEGER REFERENCES nationality(id),
    population INTEGER NOT NULL,
    PRIMARY KEY (country_id, nationality_id)
);

-- Связи: country ∞ — ∞ nationality через country_nationality (численность национальности в стране).

-- ============ ВЫБОРКИ ============
-- 1) Государственные языки Китая (язык, на котором говорит не менее 20% населения)
SELECT n.language,
       ROUND(SUM(cn.population) * 100.0 / c.total_population, 2) AS percent
FROM country c
JOIN country_nationality cn ON cn.country_id = c.id
JOIN nationality n ON n.id = cn.nationality_id
WHERE c.name = 'Китай'
GROUP BY n.language, c.total_population
HAVING SUM(cn.population) * 100.0 / c.total_population >= 20;

-- 2) Численность населения по всем странам
SELECT c.name, COALESCE(SUM(cn.population), 0) AS population
FROM country c
LEFT JOIN country_nationality cn ON cn.country_id = c.id
GROUP BY c.id, c.name
ORDER BY population DESC;

-- 3) Столица страны, где проживает больше всего представителей национальности «светлый эльф»
SELECT c.capital, c.name, cn.population
FROM country_nationality cn
JOIN country c ON c.id = cn.country_id
JOIN nationality n ON n.id = cn.nationality_id
WHERE n.name = 'светлый эльф'
ORDER BY cn.population DESC
LIMIT 1;

-- 4) Национальности, проживающие в регионе «Драконовы Горы»
SELECT DISTINCT n.name
FROM country c
JOIN country_nationality cn ON cn.country_id = c.id
JOIN nationality n ON n.id = cn.nationality_id
WHERE c.region = 'Драконовы Горы';
