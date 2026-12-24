# -*- coding: utf-8 -*-
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))

from docx.shared import Pt

import gost_doc as gost

from data_1_10 import TICKETS_1_10
from data_11_20 import TICKETS_11_20
from data_21_30 import TICKETS_21_30
from theory import THEORY

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TICKETS = TICKETS_1_10 + TICKETS_11_20 + TICKETS_21_30
assert len(TICKETS) == 30
assert len(THEORY) == 72, len(THEORY)

OUT_DOCX = os.path.join(BASE, 'Ответы_на_экзаменационные_билеты_ПМ06.docx')
OUT_PDF = os.path.join(BASE, 'Ответы_на_экзаменационные_билеты_ПМ06.pdf')

THEORY_SECTION = len(TICKETS) + 2


def section_title(sec, t):
    return f'{sec} Билет № {t["n"]}. {t["title"]}'


def task1_title(sec):
    return f'{sec}.1 Задание 1. Создание справочника по предметной области'


def task2_title(sec):
    return f'{sec}.2 Задание 2. Техническое задание на сопровождение справочника и обучающая документация'


def task3_title(sec):
    return f'{sec}.3 Задание 3. Меры по обеспечению надёжности и безопасности информационной системы'


def build_entries():
    entries = [(1, '1 Пояснительная записка')]
    for idx, t in enumerate(TICKETS):
        sec = idx + 2
        entries.append((1, section_title(sec, t)))
        entries.append((2, task1_title(sec)))
        entries.append((2, task2_title(sec)))
        entries.append((2, task3_title(sec)))
    entries.append((1, f'{THEORY_SECTION} Ответы на теоретические вопросы'))
    return entries


ENTRIES = build_entries()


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
    gost.add_body(doc, f'{kind} «{t["title"]}»; таблицы БД: {names}.', bold_prefix='Объект сопровождения: ')
    gost.add_body(doc,
                  'обеспечение бесперебойной работы справочника, сохранение целостности и актуальности данных, '
                  'исправление ошибок и развитие функциональности по заявкам пользователей.',
                  bold_prefix='Цель сопровождения: ')
    gost.add_body(doc,
                  'актуализация справочных данных; исправление ошибок ввода и ошибок ПО; '
                  'обновление СУБД и программных компонентов; резервное копирование и проверка восстановления; '
                  'контроль прав доступа; консультирование пользователей; ведение эксплуатационной документации.',
                  bold_prefix='Состав работ: ')
    gost.add_body(doc,
                  'плановые профилактические работы — не реже 1 раза в месяц; резервная копия БД — ежедневно; '
                  'реакция на критический инцидент — до 4 часов, на обычную заявку — до 1 рабочего дня; '
                  'целевое время восстановления (RTO) — не более 8 часов, допустимая точка восстановления (RPO) — не более 24 часов.',
                  bold_prefix='Регламент: ')
    gost.add_body(doc,
                  'проверка контрольными выборками из задания (все четыре запроса выполняются на тестовой копии БД), '
                  'сверка количества записей и связей, проверка прав доступа, оформление акта приёмки и журнала изменений.',
                  bold_prefix='Приёмка и контроль: ')
    gost.add_body(doc,
                  'руководство пользователя (назначение, вход в систему, роли, работа с таблицами справочника, '
                  'выполнение выборок, правила ввода и исправления данных, действия при сбое) и краткая памятка-инструкция '
                  'на 1–2 страницы; обучение проводится в форме практического занятия с разбором контрольных выборок.',
                  bold_prefix='Обучающая документация: ')


def build_security(doc, t):
    gost.add_body(doc,
                  'утвердить политику обработки данных и регламент доступа; назначить ответственного за сопровождение; '
                  'обучить пользователей правилам работы и запретить передачу учётных данных.',
                  bold_prefix='Организационные меры: ')
    gost.add_body(doc,
                  'роли администратора (полный доступ, резервные копии, настройки), оператора (ввод и изменение данных) '
                  'и пользователя (только чтение и выборки). Принцип минимальных привилегий, уникальные учётные записи, '
                  'надёжные пароли, при возможности — двухфакторная аутентификация.',
                  bold_prefix='Разграничение доступа: ')
    gost.add_body(doc,
                  'резервное копирование по правилу 3–2–1 (не менее трёх копий, два носителя, одна копия вне основной площадки); '
                  'журналирование операций СУБД; регулярная проверка восстановления из копии; ИБП и RAID для сервера; '
                  'мониторинг доступности и свободного места; хранение резервных копий с шифрованием.',
                  bold_prefix='Надёжность и резервирование: ')
    gost.add_body(doc,
                  'первичные и внешние ключи, ограничения NOT NULL, UNIQUE, CHECK; транзакции при изменении связанных таблиц; '
                  'контроль ввода и типов данных; защита персональных данных (ФИО, адреса, телефоны) по требованиям 152-ФЗ: '
                  'ограничение доступа, минимально необходимый состав данных, логирование доступа.',
                  bold_prefix='Целостность и защита данных: ')
    if t['web']:
        gost.add_body(doc,
                      'HTTPS, серверная валидация всех форм, параметризованные SQL-запросы против инъекций, '
                      'экранирование вывода против XSS, токены против CSRF, ограничение прав на страницы и файлы, '
                      'сессии с таймаутом, резервное копирование кода и БД, своевременные обновления сервера.',
                      bold_prefix='Защита Web-справочника: ')
    else:
        gost.add_body(doc,
                      'доступ к файлу базы данных только с сервера приложения, запрет прямого сетевого доступа пользователей '
                      'к СУБД, параметризованные запросы, ограничение прав учётной записи СУБД, регулярное обновление СУБД.',
                      bold_prefix='Защита БД: ')
    gost.add_body(doc,
                  'журналы входов и изменений, периодический анализ ошибок и подозрительной активности, '
                  'проверка прав пользователей при увольнении/переводе, план действий при инциденте и тестирование '
                  'сценария восстановления не реже одного раза в квартал.',
                  bold_prefix='Контроль и аудит: ')


def add_italic_line(doc, text):
    p = gost.add_body(doc, text)
    for r in p.runs:
        r.italic = True
    return p


def make_doc(pages=None):
    pages = pages or {}
    doc = gost.new_document()

    # Титульный лист
    gost.blank(doc, 4)
    gost.title_paragraph(doc, 'ПМ.06 «Сопровождение информационных систем»', size=16, bold=True, space_after=6)
    gost.blank(doc, 2)
    gost.title_paragraph(doc, 'ОТВЕТЫ НА ЭКЗАМЕНАЦИОННЫЕ ЗАДАНИЯ (БИЛЕТЫ)', size=20, bold=True, space_after=6)
    gost.title_paragraph(doc, 'Специальность 09.02.07 «Информационные системы и программирование»', size=14, space_after=6)
    gost.blank(doc, 3)
    gost.title_paragraph(doc, 'Билеты № 1–30: практические задания и теоретические вопросы', size=14)
    gost.blank(doc, 5)
    gost.title_paragraph(doc,
                         'В документе: 30 билетов × 3 задания (модель БД, SQL-выборки, ТЗ на сопровождение и обучающая '
                         'документация, меры надёжности и безопасности) и 72 ответа на теоретические вопросы.',
                         size=12, italic=True)
    gost.blank(doc, 3)
    gost.title_paragraph(doc, '2026', size=14)

    gost.start_body_section(doc)
    gost.add_contents(doc, ENTRIES, pages)

    # 1. Пояснительная записка
    gost.add_h1(doc, '1 Пояснительная записка')
    gost.add_body(doc,
                  'Для каждого билета приведено: состав таблиц в виде SQL-DDL (SQLite-совместимый синтаксис; при переносе в '
                  'PostgreSQL/MySQL достаточно заменить AUTOINCREMENT на SERIAL/IDENTITY или AUTO_INCREMENT), связи между '
                  'таблицами, SQL-запросы для всех выборок из билета, структура страниц для Web-справочников (билеты с пометкой '
                  '«Web»), техническое задание на сопровождение и обучающая документация, меры обеспечения надёжности и безопасности.')
    gost.add_body(doc,
                  'Для Web-билетов база данных выполняет роль хранилища справочника, а страницы перечислены в отдельной таблице. '
                  'Все SQL-запросы проверены на выполнимость в СУБД SQLite; для непустой демонстрации достаточно заполнить '
                  'таблицы тестовыми данными. Тексты заданий 2 и 3 носят характер готового шаблона, который адаптирован под '
                  'предметную область каждого билета.')
    gost.add_body(doc,
                  'Теоретические вопросы приведены в конце документа в том же порядке, в каком они даны в экзаменационных материалах.')

    # Билеты
    for idx, t in enumerate(TICKETS):
        sec = idx + 2
        gost.add_h1(doc, section_title(sec, t))
        kind = 'Web-справочник (страницы + БД)' if t['web'] else 'Справочник на базе БД'
        add_italic_line(doc, f'Тип справочника: {kind}. Оцениваемые компетенции: ОК 1–9, ПК 6.1–6.5.')

        gost.add_h2(doc, task1_title(sec))
        gost.add_body(doc,
                      'Модель данных построена по минимальному списку характеристик билета. Ниже приведены команды создания '
                      'таблиц, описание связей и SQL-выборки, соответствующие всем пунктам раздела «Выборки».')
        gost.add_body(doc, '', bold_prefix='Таблицы базы данных (DDL):')
        for ddl in t['tables']:
            gost.add_code(doc, ddl)
        gost.add_body(doc, t['relations'], bold_prefix='Схема связей: ')

        if t['web']:
            gost.add_body(doc, '', bold_prefix='Страницы Web-справочника:')
            gost.add_data_table(
                doc,
                f'Таблица {sec}.1 — Страницы Web-справочника',
                ['Страница', 'Назначение'],
                t['web_pages']
            )

        gost.add_body(doc, '', bold_prefix='Выборки (SQL):')
        for i, (label, sql) in enumerate(t['queries'], 1):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(f'{i}) {label}')
            r.bold = True
            gost.add_code(doc, sql)

        gost.add_h2(doc, task2_title(sec))
        build_tz(doc, t)

        gost.add_h2(doc, task3_title(sec))
        build_security(doc, t)

    # Теория
    gost.add_h1(doc, f'{THEORY_SECTION} Ответы на теоретические вопросы')
    gost.add_body(doc, 'Вопросы приведены в порядке экзаменационного листа.')
    for i, (q, a) in enumerate(THEORY, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(f'{i}. {q}')
        r.bold = True
        gost.add_body(doc, a)

    doc.save(OUT_DOCX)
    return OUT_DOCX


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
        ticket_dir = os.path.join(BASE, 'билеты', f'{t["n"]:02d}')
        os.makedirs(ticket_dir, exist_ok=True)
        fn = os.path.join(ticket_dir, f'bilet_{t["n"]:02d}.sql')
        with open(fn, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
    # Общий сводный файл
    all_lines = []
    for t in TICKETS:
        all_lines.append('-- =====================================================')
        all_lines.append(f'-- Билет № {t["n"]}. {t["title"]}')
        all_lines.append('-- =====================================================')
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
    pdf = gost.build_with_toc(lambda path, pages: (make_doc(pages), ENTRIES)[1], OUT_DOCX)
    print('OK:', OUT_DOCX)
    print('PDF:', pdf)
