-- Билет № 1. Библиотека
-- Тип: база данных
-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============
CREATE TABLE book (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author TEXT NOT NULL,
    title TEXT NOT NULL,
    year INTEGER,
    price REAL,
    copies_total INTEGER NOT NULL,
    annotation TEXT
);

CREATE TABLE reader (
    card_no TEXT PRIMARY KEY,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT
);

CREATE TABLE loan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL REFERENCES book(id),
    card_no TEXT NOT NULL REFERENCES reader(card_no),
    issue_date DATE NOT NULL,
    return_date DATE,
    write_off INTEGER NOT NULL DEFAULT 0
);

-- Связи: book 1 — ∞ loan ∞ — 1 reader. Один экземпляр книги выдаётся одному читателю; запись loan фиксирует выдачу, возврат (return_date) и отметку о выбытии (write_off).

-- ============ ВЫБОРКИ ============
-- 1) Книга с наибольшим числом экземпляров «на полках»
SELECT b.id, b.title,
       b.copies_total - COUNT(l.id) AS on_shelf
FROM book b
LEFT JOIN loan l
       ON l.book_id = b.id
      AND l.return_date IS NULL
      AND l.write_off = 0
GROUP BY b.id, b.title, b.copies_total
ORDER BY on_shelf DESC
LIMIT 1;

-- 2) Читатели с задолженностью более 4 месяцев
SELECT DISTINCT r.card_no, r.fio, b.title, l.issue_date
FROM reader r
JOIN loan l ON l.card_no = r.card_no
JOIN book b ON b.id = l.book_id
WHERE l.return_date IS NULL
  AND l.write_off = 0
  AND julianday('now') - julianday(l.issue_date) > 120;

-- 3) Самая популярная книга весной 2025 года
SELECT b.title, COUNT(*) AS loans_count
FROM loan l
JOIN book b ON b.id = l.book_id
WHERE l.issue_date BETWEEN '2025-03-01' AND '2025-05-31'
GROUP BY b.id, b.title
ORDER BY loans_count DESC
LIMIT 1;

-- 4) Читатели, у которых на руках книги на сумму более 1000 руб.
SELECT r.card_no, r.fio, SUM(b.price) AS total_price
FROM reader r
JOIN loan l ON l.card_no = r.card_no
JOIN book b ON b.id = l.book_id
WHERE l.return_date IS NULL
  AND l.write_off = 0
GROUP BY r.card_no, r.fio
HAVING SUM(b.price) > 1000;
