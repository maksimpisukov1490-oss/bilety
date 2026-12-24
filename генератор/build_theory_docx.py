# -*- coding: utf-8 -*-
"""Отдельный документ: 72 ответа на теоретические вопросы (DOCX + PDF)."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from docx.shared import Pt

import gost_doc as gost
from theory import THEORY

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT_DOCX = os.path.join(BASE, 'Ответы_на_теоретические_вопросы_ПМ06_1С.docx')

TITLES = [f'{i}. {q}' for i, (q, _) in enumerate(THEORY, 1)]
ENTRIES = [(1, 'Ответы на теоретические вопросы')] + [(2, x) for x in TITLES]


def make_doc(pages=None):
    pages = pages or {}
    doc = gost.new_document()

    gost.blank(doc, 4)
    gost.title_paragraph(doc, 'ПМ.06 «Сопровождение информационных систем»', size=16, bold=True, space_after=6)
    gost.blank(doc, 2)
    gost.title_paragraph(doc, 'ОТВЕТЫ НА ТЕОРЕТИЧЕСКИЕ ВОПРОСЫ', size=20, bold=True, space_after=6)
    gost.title_paragraph(doc, 'Платформа 1С:Предприятие 8.3', size=16, bold=True, space_after=6)
    gost.blank(doc, 3)
    gost.title_paragraph(doc, 'Специальность 09.02.07 «Информационные системы и программирование»', size=14)
    gost.title_paragraph(doc, '72 вопроса и ответа в порядке экзаменационного листа', size=14)
    gost.blank(doc, 7)
    gost.title_paragraph(doc, '2026', size=14)

    gost.start_body_section(doc)
    gost.add_contents(doc, ENTRIES, pages)

    gost.add_h1(doc, 'Ответы на теоретические вопросы')
    gost.add_body(doc, 'Вопросы и ответы приведены в порядке экзаменационного листа.')
    for i, (q, a) in enumerate(THEORY, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.first_line_indent = Pt(0)
        r = p.add_run(f'{i}. {q}')
        r.bold = True
        gost.add_body(doc, a)

    doc.save(OUT_DOCX)
    return OUT_DOCX


if __name__ == '__main__':
    pdf = gost.build_with_toc(lambda path, pages: (make_doc(pages), ENTRIES)[1], OUT_DOCX)
    print('DOCX:', OUT_DOCX)
    print('PDF:', pdf)
