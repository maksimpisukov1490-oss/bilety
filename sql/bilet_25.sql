-- Билет № 25. Телефонная станция
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE pbx (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    district_code TEXT NOT NULL,
    numbers_count INTEGER
);

CREATE TABLE subscriber (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone_number TEXT NOT NULL,
    surname TEXT NOT NULL,
    address TEXT,
    blocker INTEGER DEFAULT 0,
    note TEXT,
    paired_number TEXT,
    debt REAL DEFAULT 0,
    install_date DATE,
    pbx_id INTEGER REFERENCES pbx(id)
);

-- Связи: pbx 1 — ∞ subscriber. Поле paired_number хранит номер спаренного телефона: одна запись paired_number может встречаться у нескольких абонентов одной АТС.

-- ============ ВЫБОРКИ ============
-- 1) Пары сблокированных телефонов
SELECT paired_number, GROUP_CONCAT(phone_number) AS phones,
       GROUP_CONCAT(surname) AS subscribers
FROM subscriber
WHERE paired_number IS NOT NULL
GROUP BY paired_number
HAVING COUNT(*) > 1;

-- 2) АТС, районы действия которых перекрываются
SELECT a.code AS pbx_1, b.code AS pbx_2, a.district_code
FROM pbx a
JOIN pbx b ON a.district_code = b.district_code AND a.id < b.id;

-- 3) Телефоны группового пользования: номера и фамилии абонентов
SELECT s.paired_number, s.phone_number, s.surname
FROM subscriber s
WHERE s.paired_number IN (
    SELECT paired_number
    FROM subscriber
    WHERE paired_number IS NOT NULL
    GROUP BY paired_number
    HAVING COUNT(*) > 1
)
ORDER BY s.paired_number, s.phone_number;

-- 4) Абоненты АТС 47 с задолженностью более 100 руб.
SELECT s.surname, s.phone_number, s.debt
FROM subscriber s
JOIN pbx p ON p.id = s.pbx_id
WHERE p.code = '47'
  AND s.debt > 100;
