-- Билет № 23. Шахматы
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE chess_player (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    surname TEXT NOT NULL,
    birth_date DATE,
    country TEXT,
    rank TEXT,
    world_champion_participant INTEGER,
    rating INTEGER,
    note TEXT
);

CREATE TABLE tournament (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT,
    city TEXT,
    date DATE,
    level TEXT
);

CREATE TABLE participation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tournament_id INTEGER REFERENCES tournament(id),
    player_id INTEGER REFERENCES chess_player(id),
    start_no INTEGER,
    place INTEGER
);

-- Связи: chess_player ∞ — ∞ tournament через participation (стартовый номер, занятое место).

-- ============ ВЫБОРКИ ============
-- 1) Турнир с самым высоким средним рейтингом участников
SELECT t.name, AVG(p.rating) AS avg_rating
FROM tournament t
JOIN participation pa ON pa.tournament_id = t.id
JOIN chess_player p ON p.id = pa.player_id
GROUP BY t.id, t.name
ORDER BY avg_rating DESC
LIMIT 1;

-- 2) Турниры, где все призовые места заняли представители страны-хозяина
SELECT t.name, t.country, t.city, t.date
FROM tournament t
WHERE EXISTS (
        SELECT 1 FROM participation p
        WHERE p.tournament_id = t.id AND p.place <= 3
      )
  AND NOT EXISTS (
        SELECT 1
        FROM participation p
        JOIN chess_player cp ON cp.id = p.player_id
        WHERE p.tournament_id = t.id
          AND p.place <= 3
          AND cp.country <> t.country
      );

-- 3) Шахматисты, занявшие не менее трёх призовых мест в течение 2024 г.
SELECT cp.surname, COUNT(*) AS prizes_2024
FROM participation p
JOIN chess_player cp ON cp.id = p.player_id
JOIN tournament t ON t.id = p.tournament_id
WHERE p.place <= 3
  AND strftime('%Y', t.date) = '2024'
GROUP BY cp.id, cp.surname
HAVING COUNT(*) >= 3;

-- 4) Турниры, в которых участник с самым высоким рейтингом занял последнее место
WITH ranked AS (
    SELECT pa.tournament_id, pa.player_id, pa.place, cp.rating,
           RANK() OVER (PARTITION BY pa.tournament_id ORDER BY cp.rating DESC) AS rating_rank,
           MAX(pa.place) OVER (PARTITION BY pa.tournament_id) AS last_place
    FROM participation pa
    JOIN chess_player cp ON cp.id = pa.player_id
)
SELECT t.name
FROM tournament t
JOIN ranked r ON r.tournament_id = t.id
WHERE r.rating_rank = 1
  AND r.place = r.last_place;
