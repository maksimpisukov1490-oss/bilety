-- Билет № 30. Университет
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE teacher (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    address TEXT,
    position TEXT,
    degree TEXT
);

CREATE TABLE discipline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    hours INTEGER,
    control_type TEXT,
    cycle TEXT
);

CREATE TABLE department (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    head_teacher_id INTEGER REFERENCES teacher(id)
);

CREATE TABLE schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    teacher_id INTEGER REFERENCES teacher(id),
    discipline_id INTEGER REFERENCES discipline(id),
    room TEXT NOT NULL,
    lesson_date DATE NOT NULL,
    lesson_time TEXT NOT NULL,
    group_code TEXT NOT NULL
);

-- Связи: teacher ∞ — ∞ discipline через schedule; department связана с заведующим-преподавателем; в schedule хранятся аудитория, дата, время и группа.

-- ============ ВЫБОРКИ ============
-- 1) Преподаватель, который был «без работы» весной 2024 г.
SELECT t.fio
FROM teacher t
WHERE NOT EXISTS (
    SELECT 1 FROM schedule s
    WHERE s.teacher_id = t.id
      AND s.lesson_date BETWEEN '2024-03-01' AND '2024-05-31'
);

-- 2) Возможные «накладки» аудиторий в расписании
SELECT room, lesson_date, lesson_time, COUNT(*) AS lessons_count,
       GROUP_CONCAT(group_code) AS groups
FROM schedule
GROUP BY room, lesson_date, lesson_time
HAVING COUNT(*) > 1;

-- 3) Расписание занятий группы «303ИС» на март 2025 г.
SELECT s.lesson_date, s.lesson_time, s.room,
       d.name AS discipline, t.fio AS teacher
FROM schedule s
JOIN discipline d ON d.id = s.discipline_id
JOIN teacher t ON t.id = s.teacher_id
WHERE s.group_code = '303ИС'
  AND strftime('%Y-%m', s.lesson_date) = '2025-03'
ORDER BY s.lesson_date, s.lesson_time;

-- 4) Для каждой группы доля дисциплин каждого цикла в процентах
WITH group_cycles AS (
    SELECT s.group_code, d.cycle,
           COUNT(DISTINCT d.id) AS disciplines_count
    FROM schedule s
    JOIN discipline d ON d.id = s.discipline_id
    GROUP BY s.group_code, d.cycle
)
SELECT group_code, cycle, disciplines_count,
       ROUND(disciplines_count * 100.0 /
             SUM(disciplines_count) OVER (PARTITION BY group_code), 2) AS percent
FROM group_cycles;
