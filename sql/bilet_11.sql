-- Билет № 11. Учебная часть
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE study_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    course INTEGER,
    students_count INTEGER,
    total_hours INTEGER
);

CREATE TABLE teacher (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL
);

CREATE TABLE discipline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    hours INTEGER
);

CREATE TABLE exam_event (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id INTEGER REFERENCES study_group(id),
    discipline_id INTEGER REFERENCES discipline(id),
    teacher_id INTEGER REFERENCES teacher(id),
    control_type TEXT NOT NULL,
    event_date DATE NOT NULL
);

-- Связи: study_group ∞ — ∞ discipline через exam_event; teacher 1 — ∞ exam_event. Вид контроля: «зачёт» или «экзамен», дата события.

-- ============ ВЫБОРКИ ============
-- 1) Продолжительность сессии для каждой группы
SELECT g.code,
       MIN(e.event_date) AS first_exam,
       MAX(e.event_date) AS last_exam,
       CAST(julianday(MAX(e.event_date)) - julianday(MIN(e.event_date)) AS INTEGER) + 1 AS days
FROM study_group g
JOIN exam_event e ON e.group_id = g.id
GROUP BY g.id, g.code;

-- 2) Преподаватель, принявший экзамены у наибольшего числа студентов
SELECT t.fio, SUM(g.students_count) AS students_on_exams
FROM exam_event e
JOIN teacher t ON t.id = e.teacher_id
JOIN study_group g ON g.id = e.group_id
WHERE e.control_type = 'экзамен'
GROUP BY t.id, t.fio
ORDER BY students_on_exams DESC
LIMIT 1;

-- 3) Доля дисциплин каждой категории от общего объёма для группы 303ИС
SELECT d.category,
       SUM(d.hours) AS category_hours,
       ROUND(SUM(d.hours) * 100.0 / (SELECT SUM(d2.hours)
                                      FROM exam_event e2
                                      JOIN discipline d2 ON d2.id = e2.discipline_id
                                      JOIN study_group g2 ON g2.id = e2.group_id
                                      WHERE g2.code = '303ИС'), 2) AS percent
FROM exam_event e
JOIN discipline d ON d.id = e.discipline_id
JOIN study_group g ON g.id = e.group_id
WHERE g.code = '303ИС'
GROUP BY d.category;

-- 4) Группы, сдающие два экзамена в один день
SELECT g.code, e.event_date, COUNT(*) AS exams_count
FROM exam_event e
JOIN study_group g ON g.id = e.group_id
WHERE e.control_type = 'экзамен'
GROUP BY g.id, g.code, e.event_date
HAVING COUNT(*) > 1;
