# -*- coding: utf-8 -*-
"""Оформление документов по ГОСТ 7.32-2017 / ГОСТ 2.105-95.

Единый стиль для всех собираемых документов:
- лист А4, поля: левое 30 мм, правое 15 мм, верхнее/нижнее 20 мм;
- Times New Roman 14 pt, полуторный интервал, выравнивание по ширине,
  абзацный отступ 1,25 см;
- нумерация страниц внизу по центру (титульный лист не нумеруется,
  но считается первым);
- титульный лист, содержание, нумерованные разделы и подразделы;
- таблицы с подписями «Таблица N.M — ...», 12 pt, одинарный интервал;
- листинги кода — Courier New 8,5 pt, одинарный интервал.
"""
import os
import re
import subprocess

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = 'Times New Roman'
MONO = 'Courier New'
PAGE_WIDTH_CM = 21.0
PAGE_HEIGHT_CM = 29.7
LEFT_MARGIN_CM = 3.0
RIGHT_MARGIN_CM = 1.5
TOP_MARGIN_CM = 2.0
BOTTOM_MARGIN_CM = 2.0
TEXT_WIDTH_CM = PAGE_WIDTH_CM - LEFT_MARGIN_CM - RIGHT_MARGIN_CM


def _set_rfonts(rpr, name):
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(attr), name)
    for attr in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        if rfonts.get(qn(attr)) is not None:
            del rfonts.attrib[qn(attr)]


def _style_font(style, size, bold=False, italic=False):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = RGBColor(0, 0, 0)
    rpr = style.element.get_or_add_rPr()
    _set_rfonts(rpr, FONT)


def setup_section(section):
    section.page_width = Cm(PAGE_WIDTH_CM)
    section.page_height = Cm(PAGE_HEIGHT_CM)
    section.left_margin = Cm(LEFT_MARGIN_CM)
    section.right_margin = Cm(RIGHT_MARGIN_CM)
    section.top_margin = Cm(TOP_MARGIN_CM)
    section.bottom_margin = Cm(BOTTOM_MARGIN_CM)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(1.0)


def _add_page_number_footer(section):
    section.footer.is_linked_to_previous = False
    footer = section.footer
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.text = ''
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    run.font.name = FONT
    run.font.size = Pt(14)
    _set_rfonts(run._element.get_or_add_rPr(), FONT)
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = ' PAGE '
    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    txt = OxmlElement('w:t')
    txt.text = '2'
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    run._element.append(fld_begin)
    run._element.append(instr)
    run._element.append(fld_sep)
    run._element.append(txt)
    run._element.append(fld_end)


def _set_page_start(section, start):
    sect_pr = section._sectPr
    pg = sect_pr.find(qn('w:pgNumType'))
    if pg is None:
        pg = OxmlElement('w:pgNumType')
        cols = sect_pr.find(qn('w:cols'))
        if cols is not None:
            cols.addprevious(pg)
        else:
            sect_pr.append(pg)
    pg.set(qn('w:start'), str(start))


def setup_styles(doc):
    normal = doc.styles['Normal']
    _style_font(normal, 14)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(1.25)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.widow_control = True

    h1 = doc.styles['Heading 1']
    _style_font(h1, 16, bold=True)
    pf = h1.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(0)
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(12)
    pf.keep_with_next = True
    pf.page_break_before = True
    pf.widow_control = True

    h2 = doc.styles['Heading 2']
    _style_font(h2, 14, bold=True)
    pf = h2.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.first_line_indent = Cm(1.25)
    pf.left_indent = Cm(0)
    pf.line_spacing = 1.5
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    pf.page_break_before = False
    pf.widow_control = True

    h3 = doc.styles['Heading 3']
    _style_font(h3, 14, bold=True)
    pf = h3.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.first_line_indent = Cm(1.25)
    pf.line_spacing = 1.5
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.keep_with_next = True
    pf.page_break_before = False


def new_document():
    doc = Document()
    setup_styles(doc)
    setup_section(doc.sections[0])
    return doc


def title_paragraph(doc, text, size=14, bold=False, italic=False, space_after=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(0)
    pf.line_spacing = 1.15
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    r.font.name = FONT
    _set_rfonts(r._element.get_or_add_rPr(), FONT)
    return p


def blank(doc, n=1, size=14):
    for _ in range(n):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run('')
        r.font.size = Pt(size)


def start_body_section(doc):
    """Новый раздел после титульного листа: нумерация с 2, колонтитул внизу."""
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(section)
    _set_page_start(section, 2)
    _add_page_number_footer(section)
    # На титульном листе колонтитула нет
    first = doc.sections[0]
    first.footer.is_linked_to_previous = False
    if first.footer.paragraphs:
        first.footer.paragraphs[0].text = ''
    return section


def add_h1(doc, text):
    p = doc.add_paragraph(style='Heading 1')
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(16)
    r.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)
    _set_rfonts(r._element.get_or_add_rPr(), FONT)
    return p


def add_h2(doc, text):
    p = doc.add_paragraph(style='Heading 2')
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(14)
    r.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)
    _set_rfonts(r._element.get_or_add_rPr(), FONT)
    return p


def add_h3(doc, text):
    p = doc.add_paragraph(style='Heading 3')
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(14)
    r.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)
    _set_rfonts(r._element.get_or_add_rPr(), FONT)
    return p


def add_body(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    if text:
        p.add_run(text)
    return p


def add_list_item(doc, text, marker='\u2013'):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25)
    p.add_run(f'{marker} {text}')
    return p


def add_code(doc, text, size=8.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.5)
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(4)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.0
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.widow_control = False
    lines = text.split('\n')
    pf.keep_together = len(lines) <= 22
    for i, line in enumerate(lines):
        run = p.add_run(line if line else ' ')
        run.font.name = MONO
        run.font.size = Pt(size)
        _set_rfonts(run._element.get_or_add_rPr(), MONO)
        if i < len(lines) - 1:
            run.add_break()
    return p


def add_table_caption(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(0)
    pf.line_spacing = 1.5
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.keep_with_next = True
    p.add_run(text)
    return p


def format_table(table):
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ri, row in enumerate(table.rows):
        for cell in row.cells:
            for par in cell.paragraphs:
                pf = par.paragraph_format
                pf.first_line_indent = Cm(0)
                pf.left_indent = Cm(0)
                pf.line_spacing = 1.0
                pf.space_before = Pt(2)
                pf.space_after = Pt(2)
                pf.alignment = WD_ALIGN_PARAGRAPH.CENTER if ri == 0 else WD_ALIGN_PARAGRAPH.LEFT
                for run in par.runs:
                    run.font.name = FONT
                    run.font.size = Pt(12)
                    run.font.color.rgb = RGBColor(0, 0, 0)
                    _set_rfonts(run._element.get_or_add_rPr(), FONT)
                    if ri == 0:
                        run.bold = True
    # Повтор шапки на новой странице
    if table.rows:
        tr_pr = table.rows[0]._tr.get_or_add_trPr()
        tbl_header = OxmlElement('w:tblHeader')
        tbl_header.set(qn('w:val'), 'true')
        tr_pr.append(tbl_header)


def add_data_table(doc, caption, header, rows):
    add_table_caption(doc, caption)
    table = doc.add_table(rows=1, cols=len(header))
    table.style = 'Table Grid'
    for i, h in enumerate(header):
        table.rows[0].cells[i].text = h
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    format_table(table)
    doc.add_paragraph()
    return table


def add_contents(doc, entries, pages):
    """entries: [(level, text)], pages: {text: номер страницы}."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(0)
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(12)
    r = p.add_run('СОДЕРЖАНИЕ')
    r.bold = True
    r.font.size = Pt(16)
    r.font.name = FONT
    _set_rfonts(r._element.get_or_add_rPr(), FONT)

    for level, text in entries:
        par = doc.add_paragraph()
        ppf = par.paragraph_format
        ppf.first_line_indent = Cm(0)
        ppf.left_indent = Cm(0.75 if level > 1 else 0)
        ppf.line_spacing = 1.15
        ppf.space_before = Pt(0)
        ppf.space_after = Pt(0)
        ppf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        ppf.tab_stops.add_tab_stop(Cm(TEXT_WIDTH_CM), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        r = par.add_run(text)
        r.font.name = FONT
        r.font.size = Pt(14)
        r.bold = (level == 1)
        _set_rfonts(r._element.get_or_add_rPr(), FONT)
        page = str(pages.get(text, '000'))
        par.add_run('\t' + page)


def normalize_text(s):
    s = s.replace('\u00a0', ' ').replace('\u2011', '-')
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def _page_texts(pdf_path):
    out = subprocess.run(
        ['pdftotext', '-layout', pdf_path, '-'],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180
    ).stdout.decode('utf-8', errors='replace')
    return out.split('\f')


def find_heading_pages(pdf_path, entries):
    pages = _page_texts(pdf_path)
    norm_pages = [normalize_text(x) for x in pages]
    # Последняя страница содержания — страница с точечными отбивками
    last_toc = 0
    for i, text in enumerate(norm_pages):
        if len(re.findall(r'\.{4,}|(?:\.\s){4,}', text)) >= 3:
            last_toc = i
    cursor = last_toc + 1
    result = {}
    for level, title in entries:
        key = normalize_text(title)[:45]
        found = None
        for i in range(cursor, len(norm_pages)):
            if key in norm_pages[i]:
                found = i
                break
        if found is None:
            # Запасной поиск с начала (после титульного листа)
            for i in range(1, len(norm_pages)):
                if key in norm_pages[i]:
                    found = i
                    break
        if found is not None:
            cursor = found
            result[title] = found + 1
    return result


def convert_pdf(docx_path, out_dir=None):
    out_dir = out_dir or os.path.dirname(docx_path)
    try:
        subprocess.run(
            ['libreoffice', '--headless', '--convert-to', 'pdf', '--outdir', out_dir, docx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600
        )
    except Exception as e:
        print('PDF conversion failed:', e)
        return None
    pdf = os.path.splitext(docx_path)[0] + '.pdf'
    return pdf if os.path.exists(pdf) else None


def build_with_toc(build_fn, docx_path):
    """Двухпроходная сборка: первый проход даёт страницы для содержания."""
    entries = build_fn(docx_path, None)
    pdf = convert_pdf(docx_path)
    pages = find_heading_pages(pdf, entries) if pdf else {}
    build_fn(docx_path, pages)
    pdf = convert_pdf(docx_path)
    return pdf
