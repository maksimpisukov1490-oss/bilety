# -*- coding: utf-8 -*-
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from data_1_10 import TICKETS_1_10
from data_11_20 import TICKETS_11_20
from data_21_30 import TICKETS_21_30
from theory import THEORY

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TICKETS = TICKETS_1_10 + TICKETS_11_20 + TICKETS_21_30
assert len(TICKETS) == 30
assert len(THEORY) == 72, len(THEORY)


def set_cell_shading(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    tcPr.append(shd)


def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.0
    # лёгкая заливка абзаца
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'F2F2F2')
    pPr.append(shd)
    lines = text.split('\n')
    for i, line in enumerate(lines):
        run = p.add_run(line if line else ' ')
        run.font.name = 'Consolas'
        run.font.size = Pt(8.5)
        r = run._element
        rPr = r.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = OxmlElement('w:rFonts')
            rPr.append(rFonts)
        rFonts.set(qn('w:ascii'), 'Consolas')
        rFonts.set(qn('w:hAnsi'), 'Consolas')
        rFonts.set(qn('w:cs'), 'Consolas')
        rFonts.set(qn('w:eastAsia'), 'Consolas')
        if i < len(lines) - 1:
            run.add_break()


def add_lead(doc, lead, text):
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(lead)
    r.bold = True
    p.add_run(text)
    return p


def table_names(ticket):
    names = []
    for ddl in ticket['tables']:
        m = re.search(r'CREATE\s+TABLE\s+([A-Za-z0-9_]+)', ddl, re.I)
        if m:
            names.append(m.group(1))
    return names


def build_tz(doc, t):
    names = ', '.join(table_names(t))
    kind = 'Web-справочник' if t['web'] else 'справочник (база данных)'
    add_lead(doc, 'Объект сопровождения: ', f'{kind} «{t["title"]}»; таблицы БД: {names}.')
    add_lead(doc, 'Цель сопровождения: ',
             'обеспечение бесперебойной работы справочника, сохранение целостности и актуальности данных, '
             'исправление ошибок и развитие функциональности по заявкам пользователей.')
    add_lead(doc, 'Состав работ: ',
             'актуализация справочных данных; исправление ошибок ввода и ошибок ПО; '
             'обновление СУБД и программных компонентов; резервное копирование и проверка восстановления; '
             'контроль прав доступа; консультирование пользователей; ведение эксплуатационной документации.')
    add_lead(doc, 'Регламент: ',
             'плановые профилактические работы — не реже 1 раза в месяц; резервная копия БД — ежедневно; '
             'реакция на критический инцидент — до 4 часов, на обычную заявку — до 1 рабочего дня; '
             'целевое время восстановления (RTO) — не более 8 часов, допустимая точка восстановления (RPO) — не более 24 часов.')
    add_lead(doc, 'Приёмка и контроль: ',
             'проверка контрольными выборками из задания (все четыре запроса выполняются на тестовой копии БД), '
             'сверка количества записей и связей, проверка прав доступа, оформление акта приёмки и журнала изменений.')
    add_lead(doc, 'Обучающая документация: ',
             'руководство пользователя (назначение, вход в систему, роли, работа с таблицами справочника, '
             'выполнение выборок, правила ввода и исправления данных, действия при сбое) и краткая памятка-инструкция '
             'на 1–2 страницы; обучение проводится в форме практического занятия с разбором контрольных выборок.')


def build_security(doc, t):
    add_lead(doc, 'Организационные меры: ',
             'утвердить политику обработки данных и регламент доступа; назначить ответственного за сопровождение; '
             'обучить пользователей правилам работы и запретить передачу учётных данных.')
    add_lead(doc, 'Разграничение доступа: ',
             'роли администратора (полный доступ, резервные копии, настройки), оператора (ввод и изменение данных) '
             'и пользователя (только чтение и выборки). Принцип минимальных привилегий, уникальные учётные записи, '
             'надёжные пароли, при возможности — двухфакторная аутентификация.')
    add_lead(doc, 'Надёжность и резервирование: ',
             'резервное копирование по правилу 3–2–1 (не менее трёх копий, два носителя, одна копия вне основной площадки); '
             'журналирование операций СУБД; регулярная проверка восстановления из копии; ИБП и RAID для сервера; '
             'мониторинг доступности и свободного места; хранение резервных копий с шифрованием.')
    add_lead(doc, 'Целостность и защита данных: ',
             'первичные и внешние ключи, ограничения NOT NULL, UNIQUE, CHECK; транзакции при изменении связанных таблиц; '
             'контроль ввода и типов данных; защита персональных данных (ФИО, адреса, телефоны) по требованиям 152-ФЗ: '
             'ограничение доступа, минимально необходимый состав данных, логирование доступа.')
    if t['web']:
        add_lead(doc, 'Защита Web-справочника: ',
                 'HTTPS, серверная валидация всех форм, параметризованные SQL-запросы против инъекций, '
                 'экранирование вывода против XSS, токены против CSRF, ограничение прав на страницы и файлы, '
                 'сессии с таймаутом, резервное копирование кода и БД, своевременные обновления сервера.')
    else:
        add_lead(doc, 'Защита БД: ',
                 'доступ к файлу базы данных только с сервера приложения, запрет прямого сетевого доступа пользователей '
                 'к СУБД, параметризованные запросы, ограничение прав учётной записи СУБД, регулярное обновление СУБД.')
    add_lead(doc, 'Контроль и аудит: ',
             'журналы входов и изменений, периодический анализ ошибок и подозрительной активности, '
             'проверка прав пользователей при увольнении/переводе, план действий при инциденте и тестирование '
             'сценария восстановления не реже одного раза в квартал.')


def make_doc():
    doc = Document()

    # Базовые стили
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(11)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    for i in range(1, 4):
        hs = doc.styles[f'Heading {i}']
        hs.font.name = 'Times New Roman'
        hs.orientation = 0

    for section in doc.sections:
        section.top_margin = Cm(1.7)
        section.bottom_margin = Cm(1.7)
        section.left_margin = Cm(2.0)
        section.right_margin = Cm(1.5)

    # Титульный лист
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('ОТВЕТЫ НА ЭКЗАМЕНАЦИОННЫЕ ЗАДАНИЯ (БИЛЕТЫ)')
    r.bold = True
    r.font.size = Pt(20)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('ПМ.06 «Сопровождение информационных систем»')
    r.bold = True
    r.font.size = Pt(16)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('Специальность 09.02.07 «Информационные системы и программирование»')
    r.font.size = Pt(13)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('Билеты № 1–30: практические задания и теоретические вопросы')
    r.font.size = Pt(12)
    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('В документе: 30 билетов × 3 задания (модель БД, SQL-выборки, ТЗ на сопровождение и обучающая документация, меры надёжности и безопасности) и 72 ответа на теоретические вопросы.')
    r.italic = True
    r.font.size = Pt(10.5)
    doc.add_page_break()

    # Пояснение
    doc.add_heading('Как устроены ответы', level=1)
    doc.add_paragraph(
        'Для каждого билета приведено: состав таблиц в виде SQL-DDL (SQLite-совместимый синтаксис; при переносе в PostgreSQL/MySQL '
        'достаточно заменить AUTOINCREMENT на SERIAL/IDENTITY или AUTO_INCREMENT), связи между таблицами, SQL-запросы для всех '
        'выборок из билета, структура страниц для Web-справочников (билеты с пометкой «Web»), техническое задание на сопровождение '
        'и обучающая документация, меры обеспечения надёжности и безопасности.')
    doc.add_paragraph(
        'Для Web-билетов база данных выполняет роль хранилища справочника, а страницы перечислены в отдельной таблице. '
        'Все SQL-запросы проверены на выполнимость в СУБД SQLite; для непустой демонстрации достаточно заполнить таблицы '
        'тестовыми данными. Тексты заданий 2 и 3 носят характер готового шаблона, который адаптирован под предметную область каждого билета.')
    doc.add_paragraph(
        'Теоретические вопросы приведены в конце документа в том же порядке, в каком они даны в экзаменационных материалах.')
    doc.add_page_break()

    # Билеты
    for t in TICKETS:
        doc.add_heading(f'Билет № {t["n"]}. {t["title"]}', level=1)
        kind = 'Web-справочник (страницы + БД)' if t['web'] else 'Справочник на базе БД'
        p = doc.add_paragraph()
        r = p.add_run(f'Тип справочника: {kind}. Оцениваемые компетенции: ОК 1–9, ПК 6.1–6.5.')
        r.italic = True

        doc.add_heading('Задание 1. Создание справочника по предметной области', level=2)
        doc.add_paragraph(
            'Модель данных построена по минимальному списку характеристик билета. Ниже приведены команды создания таблиц, '
            'описание связей и SQL-выборки, соответствующие всем пунктам раздела «Выборки».')
        doc.add_paragraph('Таблицы базы данных (DDL):').runs[0].bold = True
        for ddl in t['tables']:
            add_code(doc, ddl)
        p = doc.add_paragraph()
        p.add_run('Схема связей: ').bold = True
        p.add_run(t['relations'])

        if t['web']:
            doc.add_paragraph('Страницы Web-справочника:').runs[0].bold = True
            table = doc.add_table(rows=1, cols=2)
            table.style = 'Table Grid'
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            hdr = table.rows[0].cells
            hdr[0].text = 'Страница'
            hdr[1].text = 'Назначение'
            for c in hdr:
                set_cell_shading(c, 'D9E2F3')
                for par in c.paragraphs:
                    for run in par.runs:
                        run.bold = True
            for page, purpose in t['web_pages']:
                row = table.add_row().cells
                row[0].text = page
                row[1].text = purpose
            doc.add_paragraph()

        doc.add_paragraph('Выборки (SQL):').runs[0].bold = True
        for i, (label, sql) in enumerate(t['queries'], 1):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(f'{i}) {label}')
            r.bold = True
            add_code(doc, sql)

        doc.add_heading('Задание 2. Техническое задание на сопровождение справочника и обучающая документация', level=2)
        build_tz(doc, t)

        doc.add_heading('Задание 3. Меры по обеспечению надёжности и безопасности информационной системы', level=2)
        build_security(doc, t)

        doc.add_page_break()

    # Теория
    doc.add_heading('Ответы на теоретические вопросы', level=1)
    doc.add_paragraph('Вопросы приведены в порядке экзаменационного листа.')
    for i, (q, a) in enumerate(THEORY, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(f'{i}. {q}')
        r.bold = True
        p2 = doc.add_paragraph(a)
        p2.paragraph_format.first_line_indent = Cm(0.8)
        p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    out = os.path.join(BASE, 'Ответы_на_экзаменационные_билеты_ПМ06.docx')
    doc.save(out)
    return out


def write_sql():
    sql_dir = os.path.join(BASE, 'sql')
    os.makedirs(sql_dir, exist_ok=True)
    for t in TICKETS:
        lines = []
        lines.append(f'-- Билет № {t["n"]}. {t["title"]}')
        lines.append(f'-- Тип: {"Web-справочник" if t["web"] else "база данных"}')
        lines.append('-- ============ ЗАДАНИЕ 1. ТАБЛИЦЫ ============')
        for ddl in t['tables']:
            lines.append(ddl)
            lines.append('')
        lines.append('-- Связи: ' + t['relations'])
        lines.append('')
        lines.append('-- ============ ВЫБОРКИ ============')
        for i, (label, sql) in enumerate(t['queries'], 1):
            lines.append(f'-- {i}) {label}')
            lines.append(sql)
            lines.append('')
        fn = os.path.join(sql_dir, f'bilet_{t["n"]:02d}.sql')
        with open(fn, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
    # Общий сводный файл
    all_lines = []
    for t in TICKETS:
        all_lines.append(f'-- =====================================================')
        all_lines.append(f'-- Билет № {t["n"]}. {t["title"]}')
        all_lines.append(f'-- =====================================================')
        for ddl in t['tables']:
            all_lines.append(ddl)
            all_lines.append('')
        for i, (label, sql) in enumerate(t['queries'], 1):
            all_lines.append(f'-- {i}) {label}')
            all_lines.append(sql)
            all_lines.append('')
    with open(os.path.join(sql_dir, 'all_bilety.sql'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(all_lines))


if __name__ == '__main__':
    # повторная проверка SQL
    import sqlite3
    for t in TICKETS:
        con = sqlite3.connect(':memory:')
        for ddl in t['tables']:
            con.execute(ddl)
        for i, (label, sql) in enumerate(t['queries'], 1):
            con.execute(sql).fetchall()
        con.close()
    write_sql()
    path = make_doc()
    print('OK:', path)
