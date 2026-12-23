-- Билет № 2. Изучение студентами дисциплин по выбору
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE deanery (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT NOT NULL
);

CREATE TABLE study_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    specialty TEXT NOT NULL,
    deanery_id INTEGER REFERENCES deanery(id)
);

CREATE TABLE student (
    gradebook_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT,
    group_id INTEGER REFERENCES study_group(id)
);

CREATE TABLE discipline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    lecture_hours INTEGER DEFAULT 0,
    seminar_hours INTEGER DEFAULT 0,
    lab_hours INTEGER DEFAULT 0
);

CREATE TABLE enrollment (
    student_no TEXT REFERENCES student(gradebook_no),
    discipline_id INTEGER REFERENCES discipline(id),
    mark INTEGER,
    passed INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (student_no, discipline_id)
);

-- Связи: deanery 1 — ∞ study_group 1 — ∞ student; student ∞ — ∞ discipline через enrollment (отметка о сдаче: passed, mark).

-- ============ ВЫБОРКИ ============
-- 1) Студенты, изучающие заданную дисциплину и сдавшие её
SELECT s.fio, s.gradebook_no, g.number AS group_number, e.mark
FROM enrollment e
JOIN student s ON s.gradebook_no = e.student_no
JOIN study_group g ON g.id = s.group_id
JOIN discipline d ON d.id = e.discipline_id
WHERE d.name = 'Базы данных'
  AND e.passed = 1;

-- 2) Дисциплины заданного студента и их объём
SELECT d.name,
       d.lecture_hours + d.seminar_hours + d.lab_hours AS total_hours,
       e.mark, e.passed
FROM enrollment e
JOIN discipline d ON d.id = e.discipline_id
WHERE e.student_no = 'ИС-21-01';

-- 3) Список адресов деканатов
SELECT DISTINCT name AS deanery, address
FROM deanery
ORDER BY name;

-- 4) Дополнительно: студенты, сдавшие дисциплину на «отлично» (пример параметризованного запроса)
SELECT s.fio, e.mark
FROM enrollment e
JOIN student s ON s.gradebook_no = e.student_no
WHERE e.discipline_id = 1
  AND e.passed = 1
  AND e.mark = 5;
