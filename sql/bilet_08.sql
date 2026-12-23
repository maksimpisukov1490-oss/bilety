-- Билет № 8. Договорная деятельность организации
-- Тип: Web-справочник
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE employee (
    tab_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    position TEXT
);

CREATE TABLE work (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    labor_intensity REAL,
    completion_date DATE
);

CREATE TABLE assignment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    work_code TEXT REFERENCES work(code),
    tab_no TEXT REFERENCES employee(tab_no),
    issue_date DATE,
    labor_intensity REAL,
    plan_end DATE,
    fact_end DATE
);

-- Связи: work ∞ — ∞ employee через assignment (дата выдачи поручения, трудоёмкость, плановая и реальная даты окончания).

-- ============ ВЫБОРКИ ============
-- 1) Работы 2024 г., по которым плановые сроки превышают дату завершения работы
SELECT DISTINCT w.code, w.name, w.completion_date, a.plan_end
FROM work w
JOIN assignment a ON a.work_code = w.code
WHERE strftime('%Y', w.completion_date) = '2024'
  AND a.plan_end > w.completion_date;

-- 2) Общее количество работ на сотруднике весной 2024 г.
SELECT COUNT(DISTINCT a.work_code) AS works_count
FROM assignment a
WHERE a.tab_no = 'Т-001'
  AND a.issue_date BETWEEN '2024-03-01' AND '2024-05-31';

-- 3) Работы, выполненные к дате завершения не более чем наполовину
SELECT w.code, w.name,
       SUM(CASE WHEN a.fact_end IS NOT NULL AND a.fact_end <= w.completion_date
                THEN a.labor_intensity ELSE 0 END) * 1.0 / SUM(a.labor_intensity) AS done_share
FROM work w
JOIN assignment a ON a.work_code = w.code
GROUP BY w.code, w.name
HAVING SUM(CASE WHEN a.fact_end IS NOT NULL AND a.fact_end <= w.completion_date
                THEN a.labor_intensity ELSE 0 END) * 1.0 / SUM(a.labor_intensity) <= 0.5;

-- 4) Должностной состав сотрудников, выполняющих работу «проект Гелиограф»
SELECT DISTINCT e.position
FROM assignment a
JOIN work w ON w.code = a.work_code
JOIN employee e ON e.tab_no = a.tab_no
WHERE w.name = 'проект Гелиограф';
