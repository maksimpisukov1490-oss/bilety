# -*- coding: utf-8 -*-
"""Сборка отдельного документа (DOCX + PDF) по каждому билету в папку билеты/NN/."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))

from docx.shared import Pt

import gost_doc as gost
from build_1c_docx import TICKETS, build_tz, build_security, add_italic_line, THEORY

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TICKETS_DIR = os.path.join(BASE, 'билеты')

TASK_TITLES = [
    '1 Задание 1. Создание справочника по предметной области',
    '2 Задание 2. Техническое задание на сопровождение справочника и обучающая документация',
    '3 Задание 3. Меры по обеспечению надёжности и безопасности информационной системы',
    '4 Ответы на теоретические вопросы',
]
ENTRIES = [(1, x) for x in TASK_TITLES]


def ticket_stem(t):
    slug = re.sub(r'[^\wА-Яа-яЁё]+', '_', t['title']).strip('_')
    return f'Билет_{t["n"]:02d}_{slug}'


def add_table1(doc, t):
    gost.add_body(doc, '', bold_prefix='Объекты метаданных конфигурации:')
    for obj in t['objects']:
        gost.add_list_item(doc, obj)
    gost.add_body(doc, t['links'], bold_prefix='Связи объектов: ')

    if t['web']:
        gost.add_body(doc, '', bold_prefix='Формы, отчёт и публикация Web-клиента:')
        gost.add_data_table(
            doc,
            'Таблица 1 — Формы, отчёт и публикация Web-клиента',
            ['Форма / отчёт', 'Назначение'],
            t['web_pages']
        )
        gost.add_body(doc,
                      'Все перечисленные формы создаются как управляемые формы. Отчёт «Выборки» реализуется на системе '
                      'компоновки данных (СКД) или отдельными запросами с параметрами. Информационная база публикуется на '
                      'веб-сервере (Apache/IIS) через консоль администрирования сервера 1С или утилиту webinst; пользователи '
                      'открывают её в браузере по адресу вида https://<сервер>/<имя_базы>. Для внешнего доступа применяются '
                      'HTTPS и обратный прокси.')

    gost.add_body(doc, '', bold_prefix='Запросы на языке 1С (для консоли запросов):')
    for i, (label, query) in enumerate(t['queries'], 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(f'{i}) {label}')
        r.bold = True
        gost.add_code(doc, query)


def make_ticket_doc(t, out_path, pages=None):
    pages = pages or {}
    doc = gost.new_document()

    gost.blank(doc, 4)
    gost.title_paragraph(doc, 'ПМ.06 «Сопровождение информационных систем»', size=16, bold=True, space_after=6)
    gost.blank(doc, 2)
    gost.title_paragraph(doc, f'БИЛЕТ № {t["n"]}', size=20, bold=True, space_after=6)
    gost.title_paragraph(doc, t['title'], size=18, bold=True, space_after=6)
    gost.blank(doc, 2)
    gost.title_paragraph(doc, 'Платформа 1С:Предприятие 8.3', size=14)
    gost.title_paragraph(doc, 'Специальность 09.02.07 «Информационные системы и программирование»', size=14)
    gost.blank(doc, 6)
    gost.title_paragraph(doc, '2026', size=14)

    gost.start_body_section(doc)
    gost.add_contents(doc, ENTRIES, pages)

    # Задание 1
    gost.add_h1(doc, TASK_TITLES[0])
    kind = 'Web-приложение на 1С:Предприятие 8.3' if t['web'] else 'Учебная конфигурация на 1С:Предприятие 8.3'
    add_italic_line(doc, f'Тип решения: {kind}. Оцениваемые компетенции: ОК 1–9, ПК 6.1–6.5.')
    gost.add_body(doc,
                  'В конфигураторе создаются перечисленные ниже объекты метаданных. Модель построена по минимальному списку '
                  'характеристик билета; при необходимости состав реквизитов можно расширить, не меняя логику запросов.')
    add_table1(doc, t)

    gost.add_h1(doc, TASK_TITLES[1])
    build_tz(doc, t)

    gost.add_h1(doc, TASK_TITLES[2])
    build_security(doc, t)

    # Ответы на теоретические вопросы (все 72 — в конце документа)
    gost.add_h1(doc, TASK_TITLES[3])
    gost.add_body(doc, 'Вопросы приведены в порядке экзаменационного листа.')
    for i, (q, a) in enumerate(THEORY, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(f'{i}. {q}')
        r.bold = True
        gost.add_body(doc, a)

    doc.save(out_path)
    return out_path


def build_ticket(t):
    folder = os.path.join(TICKETS_DIR, f'{t["n"]:02d}')
    os.makedirs(folder, exist_ok=True)
    out_docx = os.path.join(folder, ticket_stem(t) + '.docx')

    def fn(path, pages):
        make_ticket_doc(t, path, pages)
        return ENTRIES

    pdf = gost.build_with_toc(fn, out_docx)
    print(f'[{t["n"]:02d}] {os.path.basename(out_docx)} | PDF: {bool(pdf)}')
    return out_docx, pdf


if __name__ == '__main__':
    only = None
    args = sys.argv[1:]
    if args and args[0] == '--only':
        only = {int(x) for x in args[1].split(',')}
    for t in TICKETS:
        if only is not None and t['n'] not in only:
            continue
        build_ticket(t)
