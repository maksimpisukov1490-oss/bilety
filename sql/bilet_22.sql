-- Билет № 22. Зоопарк
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE species (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    daily_food REAL,
    family TEXT,
    continent TEXT
);

CREATE TABLE enclosure (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    complex_name TEXT NOT NULL,
    room_number TEXT NOT NULL,
    has_water INTEGER NOT NULL DEFAULT 0,
    has_heating INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE settlement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    species_id INTEGER REFERENCES species(id),
    enclosure_id INTEGER REFERENCES enclosure(id),
    animals_count INTEGER NOT NULL,
    breeding INTEGER NOT NULL DEFAULT 0
);

-- Связи: species ∞ — ∞ enclosure через settlement (количество животных в помещении, факт размножения).

-- ============ ВЫБОРКИ ============
-- 1) Суточное потребление корма обитателями комплекса «приматы»
SELECT SUM(s.daily_food * st.animals_count) AS daily_food_total
FROM settlement st
JOIN species s ON s.id = st.species_id
JOIN enclosure e ON e.id = st.enclosure_id
WHERE e.complex_name = 'приматы';

-- 2) Случаи размножения «карликового гиппопотама» в помещении без водоёма
SELECT e.complex_name, e.room_number, st.animals_count
FROM settlement st
JOIN species s ON s.id = st.species_id
JOIN enclosure e ON e.id = st.enclosure_id
WHERE s.name = 'карликовый гиппопотам'
  AND st.breeding = 1
  AND e.has_water = 0;

-- 3) Общая численность представителей семейства «псовые» в зоопарке
SELECT SUM(st.animals_count) AS total_animals
FROM settlement st
JOIN species s ON s.id = st.species_id
WHERE s.family = 'псовые';

-- 4) Все пары видов, которые содержатся в одном помещении
SELECT e.complex_name, e.room_number,
       s1.name AS species_1, s2.name AS species_2
FROM settlement a
JOIN settlement b
       ON a.enclosure_id = b.enclosure_id
      AND a.species_id < b.species_id
JOIN species s1 ON s1.id = a.species_id
JOIN species s2 ON s2.id = b.species_id
JOIN enclosure e ON e.id = a.enclosure_id;
