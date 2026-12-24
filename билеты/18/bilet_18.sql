-- Билет № 18. Личные данные о студентах
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE faculty (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    places INTEGER
);

CREATE TABLE study_group (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    faculty_id INTEGER REFERENCES faculty(id)
);

CREATE TABLE student (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    birth_date DATE,
    course INTEGER,
    marital_status TEXT,
    family_info TEXT
);

CREATE TABLE student_group (
    student_id INTEGER REFERENCES student(id),
    group_id INTEGER REFERENCES study_group(id),
    scholarship REAL DEFAULT 0,
    enrollment_year INTEGER,
    PRIMARY KEY (student_id, group_id)
);

-- Связи: faculty 1 — ∞ study_group; student ∞ — ∞ study_group через student_group (стипендия, год зачисления); один студент может обучаться на разных факультетах.

-- ============ ВЫБОРКИ ============
-- 1) Количество студентов на каждом курсе
SELECT s.course, COUNT(DISTINCT s.id) AS students_count
FROM student s
GROUP BY s.course
ORDER BY s.course;

-- 2) Суммарная стипендия группы
SELECT g.number, SUM(sg.scholarship) AS total_scholarship
FROM student_group sg
JOIN study_group g ON g.id = sg.group_id
WHERE g.number = 'ИС-21-01'
GROUP BY g.id, g.number;

-- 3) Список групп факультета «ИТ» с численностью студентов
SELECT g.number, COUNT(sg.student_id) AS students_count
FROM study_group g
JOIN faculty f ON f.id = g.faculty_id
LEFT JOIN student_group sg ON sg.group_id = g.id
WHERE f.name = 'ИТ'
GROUP BY g.id, g.number;

-- 4) Студенты, не достигшие 18 лет к моменту зачисления
SELECT s.fio, s.birth_date, sg.enrollment_year
FROM student_group sg
JOIN student s ON s.id = sg.student_id
WHERE date(sg.enrollment_year || '-09-01') < date(s.birth_date, '+18 years');
