-- Билет № 21. Поликлиника
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE patient (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    birth_date DATE,
    social_status TEXT,
    current_state TEXT
);

CREATE TABLE doctor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    position TEXT,
    qualification TEXT,
    specialization TEXT
);

CREATE TABLE disease (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE treatment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER REFERENCES patient(id),
    doctor_id INTEGER REFERENCES doctor(id),
    disease_id INTEGER REFERENCES disease(id),
    outpatient INTEGER,
    disability_days INTEGER,
    dispensary INTEGER,
    start_date DATE,
    outcome TEXT
);

-- Связи: patient ∞ — ∞ doctor через treatment; disease 1 — ∞ treatment. outcome фиксирует исход (вылечился, направлен в стационар, умер и т.п.).

-- ============ ВЫБОРКИ ============
-- 1) Случаи лечения «язвы желудка» врачом-невропатологом
SELECT p.fio AS patient, d.fio AS doctor, d.specialization,
       t.start_date, t.outcome
FROM treatment t
JOIN patient p ON p.id = t.patient_id
JOIN doctor d ON d.id = t.doctor_id
JOIN disease dis ON dis.id = t.disease_id
WHERE dis.name = 'язва желудка'
  AND d.specialization = 'невропатолог';

-- 2) Врачи, которые работают исключительно с пенсионерами
SELECT d.fio
FROM doctor d
WHERE EXISTS (
        SELECT 1 FROM treatment t
        WHERE t.doctor_id = d.id
      )
  AND NOT EXISTS (
        SELECT 1
        FROM treatment t
        JOIN patient p ON p.id = t.patient_id
        WHERE t.doctor_id = d.id
          AND COALESCE(p.social_status, '') <> 'пенсионер'
      );

-- 3) Процент смертности от заболевания «кариес»
SELECT ROUND(
           SUM(CASE WHEN t.outcome = 'умер' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
       ) AS mortality_percent
FROM treatment t
JOIN disease d ON d.id = t.disease_id
WHERE d.name = 'кариес';

-- 4) Пациенты, которые болели всеми болезнями из справочника
SELECT p.fio, COUNT(DISTINCT t.disease_id) AS diseases_count
FROM patient p
JOIN treatment t ON t.patient_id = p.id
GROUP BY p.id, p.fio
HAVING COUNT(DISTINCT t.disease_id) = (SELECT COUNT(*) FROM disease);
