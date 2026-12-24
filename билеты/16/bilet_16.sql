-- Билет № 16. Спорт
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE sport (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit TEXT,
    world_record REAL,
    record_date DATE,
    record_direction TEXT DEFAULT 'min'
);

CREATE TABLE athlete (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    birth_year INTEGER,
    team TEXT,
    rank TEXT
);

CREATE TABLE competition (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    date DATE,
    place TEXT
);

CREATE TABLE result (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    athlete_id INTEGER REFERENCES athlete(id),
    sport_id INTEGER REFERENCES sport(id),
    competition_id INTEGER REFERENCES competition(id),
    result_value REAL,
    place INTEGER
);

-- Связи: athlete ∞ — ∞ sport ∞ — ∞ competition через result (показанный результат и занятое место). record_direction: min — меньше лучше, max — больше лучше.

-- ============ ВЫБОРКИ ============
-- 1) Распределение мест на соревновании «открытый чемпионат» в Чебоксарах по шахматам в 2024 г.
SELECT a.fio, r.place, r.result_value
FROM result r
JOIN athlete a ON a.id = r.athlete_id
JOIN sport s ON s.id = r.sport_id
JOIN competition c ON c.id = r.competition_id
WHERE c.name = 'открытый чемпионат'
  AND c.place = 'Чебоксары'
  AND s.name = 'шахматы'
  AND strftime('%Y', c.date) = '2024'
ORDER BY r.place;

-- 2) Спортсмены, выступающие более чем в 3 видах спорта
SELECT a.fio, COUNT(DISTINCT r.sport_id) AS sports_count
FROM result r
JOIN athlete a ON a.id = r.athlete_id
GROUP BY a.id, a.fio
HAVING COUNT(DISTINCT r.sport_id) > 3;

-- 3) Спортсмены, превысившие мировые рекорды
SELECT DISTINCT a.fio, s.name AS sport, r.result_value, s.world_record
FROM result r
JOIN athlete a ON a.id = r.athlete_id
JOIN sport s ON s.id = r.sport_id
WHERE (s.record_direction = 'min' AND r.result_value < s.world_record)
   OR (s.record_direction = 'max' AND r.result_value > s.world_record);

-- 4) Наилучший результат спортсмена «Санаев» в виде спорта «бег»
SELECT a.fio, s.name, s.record_direction,
       CASE WHEN s.record_direction = 'min' THEN MIN(r.result_value)
            ELSE MAX(r.result_value) END AS best_result
FROM result r
JOIN athlete a ON a.id = r.athlete_id
JOIN sport s ON s.id = r.sport_id
WHERE a.fio LIKE '%Санаев%'
  AND s.name = 'бег'
GROUP BY a.id, a.fio, s.name, s.record_direction;
