-- Билет № 5. Театр
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE actor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    title TEXT,
    amplua TEXT,
    gender TEXT
);

CREATE TABLE play (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL
);

CREATE TABLE role (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    role_type TEXT,
    play_id INTEGER REFERENCES play(id)
);

CREATE TABLE director (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL
);

CREATE TABLE cast_assignment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id INTEGER REFERENCES actor(id),
    role_id INTEGER REFERENCES role(id),
    director_id INTEGER REFERENCES director(id),
    cast_no INTEGER,
    appoint_date DATE,
    dismiss_date DATE
);

-- Связи: play 1 — ∞ role 1 — ∞ cast_assignment ∞ — 1 actor; cast_assignment ∞ — 1 director. На одну роль назначаются разные актёры; период работы задают appoint_date и dismiss_date.

-- ============ ВЫБОРКИ ============
-- 1) Любимый актёр режиссёра Михалкова
SELECT a.fio, COUNT(*) AS roles_count
FROM cast_assignment ca
JOIN actor a ON a.id = ca.actor_id
JOIN director d ON d.id = ca.director_id
WHERE d.fio LIKE '%Михалков%'
GROUP BY a.id, a.fio
ORDER BY roles_count DESC
LIMIT 1;

-- 2) Актёры, у которых более 50% ролей назывались «кушать подано»
SELECT a.fio,
       COUNT(*) AS total_roles,
       SUM(CASE WHEN r.name = 'кушать подано' THEN 1 ELSE 0 END) AS role_kpd
FROM cast_assignment ca
JOIN actor a ON a.id = ca.actor_id
JOIN role r ON r.id = ca.role_id
GROUP BY a.id, a.fio
HAVING SUM(CASE WHEN r.name = 'кушать подано' THEN 1 ELSE 0 END) * 1.0 / COUNT(*) > 0.5;

-- 3) Пьесы, в которых исполнители главных ролей менялись более 3 раз
SELECT p.title, COUNT(DISTINCT ca.actor_id) AS lead_actors
FROM play p
JOIN role r ON r.play_id = p.id
JOIN cast_assignment ca ON ca.role_id = r.id
WHERE r.role_type = 'главная'
GROUP BY p.id, p.title
HAVING COUNT(DISTINCT ca.actor_id) > 3;

-- 4) Актёры, находящиеся в «творческом простое» с начала 2023 г.
SELECT a.fio
FROM actor a
WHERE EXISTS (
        SELECT 1 FROM cast_assignment ca
        WHERE ca.actor_id = a.id
          AND (ca.dismiss_date IS NULL OR ca.dismiss_date < '2023-01-01')
      )
  AND NOT EXISTS (
        SELECT 1 FROM cast_assignment ca
        WHERE ca.actor_id = a.id
          AND (ca.dismiss_date IS NULL OR ca.dismiss_date >= '2023-01-01')
      );
