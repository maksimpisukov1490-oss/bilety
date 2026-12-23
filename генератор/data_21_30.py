# -*- coding: utf-8 -*-
# Билеты 21-30

TICKETS_21_30 = [
{
    "n": 21,
    "title": "Поликлиника",
    "web": False,
    "tables": [
        """CREATE TABLE patient (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    birth_date DATE,
    social_status TEXT,
    current_state TEXT
);""",
        """CREATE TABLE doctor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    position TEXT,
    qualification TEXT,
    specialization TEXT
);""",
        """CREATE TABLE disease (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);""",
        """CREATE TABLE treatment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER REFERENCES patient(id),
    doctor_id INTEGER REFERENCES doctor(id),
    disease_id INTEGER REFERENCES disease(id),
    outpatient INTEGER,
    disability_days INTEGER,
    dispensary INTEGER,
    start_date DATE,
    outcome TEXT
);"""
    ],
    "relations": "patient ∞ — ∞ doctor через treatment; disease 1 — ∞ treatment. outcome фиксирует исход (вылечился, направлен в стационар, умер и т.п.).",
    "queries": [
        ("Случаи лечения «язвы желудка» врачом-невропатологом",
         """SELECT p.fio AS patient, d.fio AS doctor, d.specialization,
       t.start_date, t.outcome
FROM treatment t
JOIN patient p ON p.id = t.patient_id
JOIN doctor d ON d.id = t.doctor_id
JOIN disease dis ON dis.id = t.disease_id
WHERE dis.name = 'язва желудка'
  AND d.specialization = 'невропатолог';"""),
        ("Врачи, которые работают исключительно с пенсионерами",
         """SELECT d.fio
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
      );"""),
        ("Процент смертности от заболевания «кариес»",
         """SELECT ROUND(
           SUM(CASE WHEN t.outcome = 'умер' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
       ) AS mortality_percent
FROM treatment t
JOIN disease d ON d.id = t.disease_id
WHERE d.name = 'кариес';"""),
        ("Пациенты, которые болели всеми болезнями из справочника",
         """SELECT p.fio, COUNT(DISTINCT t.disease_id) AS diseases_count
FROM patient p
JOIN treatment t ON t.patient_id = p.id
GROUP BY p.id, p.fio
HAVING COUNT(DISTINCT t.disease_id) = (SELECT COUNT(*) FROM disease);""")
    ],
},
{
    "n": 22,
    "title": "Зоопарк",
    "web": True,
    "tables": [
        """CREATE TABLE species (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    daily_food REAL,
    family TEXT,
    continent TEXT
);""",
        """CREATE TABLE enclosure (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    complex_name TEXT NOT NULL,
    room_number TEXT NOT NULL,
    has_water INTEGER NOT NULL DEFAULT 0,
    has_heating INTEGER NOT NULL DEFAULT 0
);""",
        """CREATE TABLE settlement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    species_id INTEGER REFERENCES species(id),
    enclosure_id INTEGER REFERENCES enclosure(id),
    animals_count INTEGER NOT NULL,
    breeding INTEGER NOT NULL DEFAULT 0
);"""
    ],
    "relations": "species ∞ — ∞ enclosure через settlement (количество животных в помещении, факт размножения).",
    "web_pages": [
        ("index.html", "Главное меню: виды животных, помещения, размещение, выборки."),
        ("species.php", "Виды: название, суточное потребление корма, семейство, континент."),
        ("enclosures.php", "Помещения: комплекс, номер, водоём, отопление."),
        ("settlement.php", "Размещение: вид — помещение — количество — размножение."),
        ("query.php", "Выборки: корм «приматов», размножение без водоёма, «псовые», пары в помещении.")
    ],
    "queries": [
        ("Суточное потребление корма обитателями комплекса «приматы»",
         """SELECT SUM(s.daily_food * st.animals_count) AS daily_food_total
FROM settlement st
JOIN species s ON s.id = st.species_id
JOIN enclosure e ON e.id = st.enclosure_id
WHERE e.complex_name = 'приматы';"""),
        ("Случаи размножения «карликового гиппопотама» в помещении без водоёма",
         """SELECT e.complex_name, e.room_number, st.animals_count
FROM settlement st
JOIN species s ON s.id = st.species_id
JOIN enclosure e ON e.id = st.enclosure_id
WHERE s.name = 'карликовый гиппопотам'
  AND st.breeding = 1
  AND e.has_water = 0;"""),
        ("Общая численность представителей семейства «псовые» в зоопарке",
         """SELECT SUM(st.animals_count) AS total_animals
FROM settlement st
JOIN species s ON s.id = st.species_id
WHERE s.family = 'псовые';"""),
        ("Все пары видов, которые содержатся в одном помещении",
         """SELECT e.complex_name, e.room_number,
       s1.name AS species_1, s2.name AS species_2
FROM settlement a
JOIN settlement b
       ON a.enclosure_id = b.enclosure_id
      AND a.species_id < b.species_id
JOIN species s1 ON s1.id = a.species_id
JOIN species s2 ON s2.id = b.species_id
JOIN enclosure e ON e.id = a.enclosure_id;""")
    ],
},
{
    "n": 23,
    "title": "Шахматы",
    "web": False,
    "tables": [
        """CREATE TABLE chess_player (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    surname TEXT NOT NULL,
    birth_date DATE,
    country TEXT,
    rank TEXT,
    world_champion_participant INTEGER,
    rating INTEGER,
    note TEXT
);""",
        """CREATE TABLE tournament (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT,
    city TEXT,
    date DATE,
    level TEXT
);""",
        """CREATE TABLE participation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tournament_id INTEGER REFERENCES tournament(id),
    player_id INTEGER REFERENCES chess_player(id),
    start_no INTEGER,
    place INTEGER
);"""
    ],
    "relations": "chess_player ∞ — ∞ tournament через participation (стартовый номер, занятое место).",
    "queries": [
        ("Турнир с самым высоким средним рейтингом участников",
         """SELECT t.name, AVG(p.rating) AS avg_rating
FROM tournament t
JOIN participation pa ON pa.tournament_id = t.id
JOIN chess_player p ON p.id = pa.player_id
GROUP BY t.id, t.name
ORDER BY avg_rating DESC
LIMIT 1;"""),
        ("Турниры, где все призовые места заняли представители страны-хозяина",
         """SELECT t.name, t.country, t.city, t.date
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
      );"""),
        ("Шахматисты, занявшие не менее трёх призовых мест в течение 2024 г.",
         """SELECT cp.surname, COUNT(*) AS prizes_2024
FROM participation p
JOIN chess_player cp ON cp.id = p.player_id
JOIN tournament t ON t.id = p.tournament_id
WHERE p.place <= 3
  AND strftime('%Y', t.date) = '2024'
GROUP BY cp.id, cp.surname
HAVING COUNT(*) >= 3;"""),
        ("Турниры, в которых участник с самым высоким рейтингом занял последнее место",
         """WITH ranked AS (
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
  AND r.place = r.last_place;""")
    ],
},
{
    "n": 24,
    "title": "Добыча полезных ископаемых",
    "web": True,
    "tables": [
        """CREATE TABLE mineral (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    unit TEXT,
    annual_need REAL,
    price REAL,
    type TEXT
);""",
        """CREATE TABLE export_point (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    capacity REAL
);""",
        """CREATE TABLE deposit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    reserves REAL NOT NULL,
    mining_method TEXT,
    annual_output REAL NOT NULL,
    cost_per_unit REAL
);""",
        """CREATE TABLE deposit_mineral (
    deposit_id INTEGER REFERENCES deposit(id),
    mineral_id INTEGER REFERENCES mineral(id),
    export_point_id INTEGER REFERENCES export_point(id),
    PRIMARY KEY (deposit_id, mineral_id, export_point_id)
);"""
    ],
    "relations": "deposit ∞ — ∞ mineral через deposit_mineral; пункт вывоза (export_point) связан с парой «месторождение — ископаемое», поэтому одно ископаемое может вывозиться с разных пунктов.",
    "web_pages": [
        ("index.html", "Главное меню: ископаемые, месторождения, пункты вывоза, выборки."),
        ("minerals.php", "Ископаемые: единица измерения, годовая потребность, цена, тип."),
        ("deposits.php", "Месторождения: запасы, способ разработки, годовая добыча, себестоимость."),
        ("points.php", "Пункты вывоза: название, пропускная способность."),
        ("query.php", "Выборки: исчерпание через 5 лет, дефицит, «Эльдорадо», открытая добыча топлива.")
    ],
    "queries": [
        ("Месторождения, которые будут исчерпаны через 5 лет при росте добычи на 10% в год",
         """SELECT d.name, d.reserves, d.annual_output,
       ROUND(d.annual_output * (POWER(1.1, 5) - 1) / 0.1, 2) AS need_5_years
FROM deposit d
WHERE d.reserves < d.annual_output * (POWER(1.1, 5) - 1) / 0.1;"""),
        ("Ископаемые, потребность в которых не удовлетворяется",
         """SELECT m.name, m.annual_need, SUM(d.annual_output) AS total_output
FROM mineral m
JOIN deposit_mineral dm ON dm.mineral_id = m.id
JOIN deposit d ON d.id = dm.deposit_id
GROUP BY m.id, m.name, m.annual_need
HAVING SUM(d.annual_output) < m.annual_need;"""),
        ("Ископаемые, добываемые в «Эльдорадо», и прибыльность их добычи",
         """SELECT DISTINCT m.name, m.type,
       CASE WHEN m.price > d.cost_per_unit THEN 'прибыльно' ELSE 'неприбыльно' END AS profitability
FROM deposit d
JOIN deposit_mineral dm ON dm.deposit_id = d.id
JOIN mineral m ON m.id = dm.mineral_id
WHERE d.name = 'Эльдорадо';"""),
        ("Места, где добывается «твёрдое топливо» открытым способом",
         """SELECT DISTINCT d.name AS deposit, ep.name AS export_point
FROM deposit d
JOIN deposit_mineral dm ON dm.deposit_id = d.id
JOIN mineral m ON m.id = dm.mineral_id
JOIN export_point ep ON ep.id = dm.export_point_id
WHERE m.type = 'твёрдое топливо'
  AND d.mining_method = 'открытый';""")
    ],
},
{
    "n": 25,
    "title": "Телефонная станция",
    "web": False,
    "tables": [
        """CREATE TABLE pbx (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    district_code TEXT NOT NULL,
    numbers_count INTEGER
);""",
        """CREATE TABLE subscriber (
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
);"""
    ],
    "relations": "pbx 1 — ∞ subscriber. Поле paired_number хранит номер спаренного телефона: одна запись paired_number может встречаться у нескольких абонентов одной АТС.",
    "queries": [
        ("Пары сблокированных телефонов",
         """SELECT paired_number, GROUP_CONCAT(phone_number) AS phones,
       GROUP_CONCAT(surname) AS subscribers
FROM subscriber
WHERE paired_number IS NOT NULL
GROUP BY paired_number
HAVING COUNT(*) > 1;"""),
        ("АТС, районы действия которых перекрываются",
         """SELECT a.code AS pbx_1, b.code AS pbx_2, a.district_code
FROM pbx a
JOIN pbx b ON a.district_code = b.district_code AND a.id < b.id;"""),
        ("Телефоны группового пользования: номера и фамилии абонентов",
         """SELECT s.paired_number, s.phone_number, s.surname
FROM subscriber s
WHERE s.paired_number IN (
    SELECT paired_number
    FROM subscriber
    WHERE paired_number IS NOT NULL
    GROUP BY paired_number
    HAVING COUNT(*) > 1
)
ORDER BY s.paired_number, s.phone_number;"""),
        ("Абоненты АТС 47 с задолженностью более 100 руб.",
         """SELECT s.surname, s.phone_number, s.debt
FROM subscriber s
JOIN pbx p ON p.id = s.pbx_id
WHERE p.code = '47'
  AND s.debt > 100;""")
    ],
},
{
    "n": 26,
    "title": "Производство",
    "web": True,
    "tables": [
        """CREATE TABLE product_item (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    is_typical INTEGER,
    purpose TEXT,
    annual_output INTEGER
);""",
        """CREATE TABLE enterprise (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    phone TEXT
);""",
        """CREATE TABLE material (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT,
    unit TEXT,
    price REAL
);""",
        """CREATE TABLE specification (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES product_item(id),
    material_id INTEGER REFERENCES material(id),
    quantity REAL NOT NULL,
    spec_date DATE,
    cancel_date DATE
);""",
        """CREATE TABLE production (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES product_item(id),
    enterprise_id INTEGER REFERENCES enterprise(id),
    year INTEGER NOT NULL,
    output_volume INTEGER NOT NULL
);"""
    ],
    "relations": "product_item ∞ — ∞ material через specification; product_item ∞ — ∞ enterprise через production (год и объём выпуска).",
    "web_pages": [
        ("index.html", "Главное меню: изделия, материалы, предприятия, производство, выборки."),
        ("products.php", "Изделия: код, название, типовое ли, назначение, годовой объём."),
        ("materials.php", "Материалы: название, тип, единица измерения, цена."),
        ("specifications.php", "Спецификации: изделие — материал — количество — даты."),
        ("production.php", "Выпуск: изделие — предприятие — год — объём."),
        ("query.php", "Выборки: цветной металл, не выпускались в 2025, снижение затрат, «лапша».")
    ],
    "queries": [
        ("Изделие, в которое входит больше всего материалов типа «цветной металл»",
         """SELECT p.name, COUNT(DISTINCT m.id) AS materials_count
FROM product_item p
JOIN specification sp ON sp.product_id = p.id
JOIN material m ON m.id = sp.material_id
WHERE m.type = 'цветной металл'
  AND (sp.cancel_date IS NULL OR sp.cancel_date >= date('now'))
GROUP BY p.id, p.name
ORDER BY materials_count DESC
LIMIT 1;"""),
        ("Изделия, которые не производились в 2025 г.",
         """SELECT p.code, p.name
FROM product_item p
WHERE NOT EXISTS (
    SELECT 1 FROM production pr
    WHERE pr.product_id = p.id AND pr.year = 2025
);"""),
        ("Изделия, у которых затраты на материалы в 2025 г. снизились по сравнению с 2024 г.",
         """SELECT name, cost_2024, cost_2025
FROM (
    SELECT p.name,
           (SELECT SUM(pr.output_volume * m.price * sp.quantity)
            FROM production pr
            JOIN specification sp ON sp.product_id = p.id
            JOIN material m ON m.id = sp.material_id
            WHERE pr.product_id = p.id AND pr.year = 2024) AS cost_2024,
           (SELECT SUM(pr.output_volume * m.price * sp.quantity)
            FROM production pr
            JOIN specification sp ON sp.product_id = p.id
            JOIN material m ON m.id = sp.material_id
            WHERE pr.product_id = p.id AND pr.year = 2025) AS cost_2025
    FROM product_item p
)
WHERE cost_2025 < cost_2024;"""),
        ("Среднемесячный расход материала «лапша» в 2025 г.",
         """SELECT ROUND(SUM(pr.output_volume * sp.quantity) / 12.0, 2) AS avg_month_consumption
FROM production pr
JOIN specification sp ON sp.product_id = pr.product_id
JOIN material m ON m.id = sp.material_id
WHERE m.name = 'лапша'
  AND pr.year = 2025;""")
    ],
},
{
    "n": 27,
    "title": "Сеть магазинов",
    "web": False,
    "tables": [
        """CREATE TABLE owner (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    address TEXT,
    district TEXT,
    phone TEXT,
    birth_date DATE
);""",
        """CREATE TABLE shop (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    district TEXT,
    phone TEXT,
    charter_capital REAL NOT NULL,
    profile TEXT
);""",
        """CREATE TABLE ownership (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER REFERENCES owner(id),
    shop_id INTEGER REFERENCES shop(id),
    contribution REAL NOT NULL,
    reg_no TEXT,
    reg_date DATE
);""",
        """CREATE TABLE supplier (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT
);""",
        """CREATE TABLE supply (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER REFERENCES supplier(id),
    shop_id INTEGER REFERENCES shop(id),
    cost REAL NOT NULL
);"""
    ],
    "relations": "owner ∞ — ∞ shop через ownership (размер вклада, регистрационный номер и дата); supplier ∞ — ∞ shop через supply (стоимость поставки).",
    "queries": [
        ("Самый молодой предприниматель, владеющий магазинами в районе «Невский»",
         """SELECT o.fio, o.birth_date, s.name AS shop
FROM owner o
JOIN ownership ow ON ow.owner_id = o.id
JOIN shop s ON s.id = ow.shop_id
WHERE s.district = 'Невский'
ORDER BY o.birth_date DESC
LIMIT 1;"""),
        ("Случаи регистрации владения лицами, не достигшими 18 лет",
         """SELECT o.fio, o.birth_date, ow.reg_date, s.name AS shop
FROM ownership ow
JOIN owner o ON o.id = ow.owner_id
JOIN shop s ON s.id = ow.shop_id
WHERE ow.reg_date < date(o.birth_date, '+18 years');"""),
        ("Случаи, когда более 50% уставного капитала магазина внесено предпринимателем из другого района",
         """SELECT s.name AS shop, s.district AS shop_district,
       o.fio AS owner, o.district AS owner_district,
       SUM(ow.contribution) AS contribution,
       s.charter_capital
FROM ownership ow
JOIN shop s ON s.id = ow.shop_id
JOIN owner o ON o.id = ow.owner_id
WHERE o.district <> s.district
GROUP BY s.id, s.name, s.district, o.id, o.fio, o.district, s.charter_capital
HAVING SUM(ow.contribution) > 0.5 * s.charter_capital;"""),
        ("Профили магазинов предпринимателя «Кузнецов» по убыванию вложенного капитала",
         """SELECT s.profile, SUM(ow.contribution) AS invested
FROM ownership ow
JOIN owner o ON o.id = ow.owner_id
JOIN shop s ON s.id = ow.shop_id
WHERE o.fio LIKE '%Кузнецов%'
GROUP BY s.profile
ORDER BY invested DESC;""")
    ],
},
{
    "n": 28,
    "title": "Оптовая база",
    "web": True,
    "tables": [
        """CREATE TABLE product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    stock_qty INTEGER,
    unit TEXT,
    unit_price REAL,
    description TEXT
);""",
        """CREATE TABLE supplier (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number TEXT NOT NULL,
    fio TEXT NOT NULL,
    address TEXT,
    phone TEXT
);""",
        """CREATE TABLE supply (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER REFERENCES supplier(id),
    product_id INTEGER REFERENCES product(id),
    supply_date DATE NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    invoice_no TEXT
);"""
    ],
    "relations": "supplier ∞ — ∞ product через supply (срок поставки, количество, цена, номер счёта).",
    "web_pages": [
        ("index.html", "Главное меню: товары, поставщики, поставки, выборки."),
        ("products.php", "Товары: код, название, остаток, единица измерения, цена."),
        ("suppliers.php", "Поставщики: номер, ФИО, адрес, телефон."),
        ("supplies.php", "Поставки: поставщик — товар — дата — количество — цена."),
        ("query.php", "Выборки: поставщики всех товаров, минимальная цена, рост цен, «инструмент».")
    ],
    "queries": [
        ("Поставщики, которые поставляют все товары",
         """SELECT s.fio
FROM supplier s
JOIN supply sp ON sp.supplier_id = s.id
GROUP BY s.id, s.fio
HAVING COUNT(DISTINCT sp.product_id) = (SELECT COUNT(*) FROM product);"""),
        ("Поставщик «коврика для мыши» с самой низкой средней ценой",
         """SELECT s.fio, AVG(sp.price) AS avg_price
FROM supply sp
JOIN supplier s ON s.id = sp.supplier_id
JOIN product p ON p.id = sp.product_id
WHERE p.name = 'коврик для мыши'
GROUP BY s.id, s.fio
ORDER BY avg_price ASC
LIMIT 1;"""),
        ("Товары, цены на которые никогда не повышались",
         """SELECT p.name
FROM product p
WHERE NOT EXISTS (
    SELECT 1
    FROM supply earlier
    JOIN supply later
      ON later.product_id = earlier.product_id
     AND later.supply_date > earlier.supply_date
    WHERE earlier.product_id = p.id
      AND later.price > earlier.price
);"""),
        ("На сколько единиц возросли поставки «инструмента» в 2025 г. по сравнению с 2024 г.",
         """SELECT
    COALESCE(SUM(CASE WHEN strftime('%Y', sp.supply_date) = '2025' THEN sp.quantity END), 0)
  - COALESCE(SUM(CASE WHEN strftime('%Y', sp.supply_date) = '2024' THEN sp.quantity END), 0) AS delta
FROM supply sp
JOIN product p ON p.id = sp.product_id
WHERE p.name = 'инструмент';""")
    ],
},
{
    "n": 29,
    "title": "Программные продукты",
    "web": False,
    "tables": [
        """CREATE TABLE software_product (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    version TEXT,
    type TEXT,
    firm TEXT,
    release_date DATE,
    application_area TEXT,
    license_price REAL
);""",
        """CREATE TABLE app_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    region TEXT,
    application_scope TEXT
);""",
        """CREATE TABLE installation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER REFERENCES software_product(id),
    user_id INTEGER REFERENCES app_user(id),
    install_cost REAL,
    install_date DATE,
    uninstall_date DATE,
    licenses_count INTEGER DEFAULT 1
);"""
    ],
    "relations": "software_product ∞ — ∞ app_user через installation (стоимость и дата инсталляции/деинсталляции, количество лицензий).",
    "queries": [
        ("Прикладная область с наибольшей номенклатурой программных продуктов",
         """SELECT application_area, COUNT(*) AS products_count
FROM software_product
GROUP BY application_area
ORDER BY products_count DESC
LIMIT 1;"""),
        ("Затраты покупателя «Белый ветер» на приобретение/модификацию ПО в 2024 г.",
         """SELECT SUM(i.install_cost + p.license_price * i.licenses_count) AS total_cost
FROM installation i
JOIN app_user u ON u.id = i.user_id
JOIN software_product p ON p.id = i.product_id
WHERE u.name = 'Белый ветер'
  AND strftime('%Y', i.install_date) = '2024';"""),
        ("Продукты типа «серверные операционные системы» по убыванию популярности",
         """SELECT p.name, p.version, COUNT(*) AS installations_count
FROM software_product p
LEFT JOIN installation i ON i.product_id = p.id
WHERE p.type = 'серверные операционные системы'
GROUP BY p.id, p.name, p.version
ORDER BY installations_count DESC;""")
    ],
},
{
    "n": 30,
    "title": "Университет",
    "web": True,
    "tables": [
        """CREATE TABLE teacher (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fio TEXT NOT NULL,
    address TEXT,
    position TEXT,
    degree TEXT
);""",
        """CREATE TABLE discipline (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    hours INTEGER,
    control_type TEXT,
    cycle TEXT
);""",
        """CREATE TABLE department (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    head_teacher_id INTEGER REFERENCES teacher(id)
);""",
        """CREATE TABLE schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    teacher_id INTEGER REFERENCES teacher(id),
    discipline_id INTEGER REFERENCES discipline(id),
    room TEXT NOT NULL,
    lesson_date DATE NOT NULL,
    lesson_time TEXT NOT NULL,
    group_code TEXT NOT NULL
);"""
    ],
    "relations": "teacher ∞ — ∞ discipline через schedule; department связана с заведующим-преподавателем; в schedule хранятся аудитория, дата, время и группа.",
    "web_pages": [
        ("index.html", "Главное меню: преподаватели, дисциплины, кафедры, расписание, выборки."),
        ("teachers.php", "Преподаватели: ФИО, адрес, должность, учёная степень."),
        ("disciplines.php", "Дисциплины: код, название, часы, контроль, цикл."),
        ("schedule.php", "Расписание: преподаватель — дисциплина — аудитория — дата — время — группа."),
        ("query.php", "Выборки: «без работы», накладки аудиторий, расписание 303ИС, доли циклов.")
    ],
    "queries": [
        ("Преподаватель, который был «без работы» весной 2024 г.",
         """SELECT t.fio
FROM teacher t
WHERE NOT EXISTS (
    SELECT 1 FROM schedule s
    WHERE s.teacher_id = t.id
      AND s.lesson_date BETWEEN '2024-03-01' AND '2024-05-31'
);"""),
        ("Возможные «накладки» аудиторий в расписании",
         """SELECT room, lesson_date, lesson_time, COUNT(*) AS lessons_count,
       GROUP_CONCAT(group_code) AS groups
FROM schedule
GROUP BY room, lesson_date, lesson_time
HAVING COUNT(*) > 1;"""),
        ("Расписание занятий группы «303ИС» на март 2025 г.",
         """SELECT s.lesson_date, s.lesson_time, s.room,
       d.name AS discipline, t.fio AS teacher
FROM schedule s
JOIN discipline d ON d.id = s.discipline_id
JOIN teacher t ON t.id = s.teacher_id
WHERE s.group_code = '303ИС'
  AND strftime('%Y-%m', s.lesson_date) = '2025-03'
ORDER BY s.lesson_date, s.lesson_time;"""),
        ("Для каждой группы доля дисциплин каждого цикла в процентах",
         """WITH group_cycles AS (
    SELECT s.group_code, d.cycle,
           COUNT(DISTINCT d.id) AS disciplines_count
    FROM schedule s
    JOIN discipline d ON d.id = s.discipline_id
    GROUP BY s.group_code, d.cycle
)
SELECT group_code, cycle, disciplines_count,
       ROUND(disciplines_count * 100.0 /
             SUM(disciplines_count) OVER (PARTITION BY group_code), 2) AS percent
FROM group_cycles;""")
    ],
},
]
