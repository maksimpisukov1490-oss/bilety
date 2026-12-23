# -*- coding: utf-8 -*-
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from data_1c_1_10 import TICKETS_1C_1_10
from data_1c_11_20 import TICKETS_1C_11_20
from data_1c_21_30 import TICKETS_1C_21_30
from theory import THEORY

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TICKETS = TICKETS_1C_1_10 + TICKETS_1C_11_20 + TICKETS_1C_21_30
assert len(TICKETS) == 30, len(TICKETS)
assert len(THEORY) == 72, len(THEORY)

OUT_DOCX = os.path.join(BASE, 'Ответы_на_билеты_ПМ06_1С.docx')
OUT_PDF = os.path.join(BASE, 'Ответы_на_билеты_ПМ06_1С.pdf')


def set_cell_shading(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    tcPr.append(shd)


def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.45)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_together = True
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
        run.font.size = Pt(8.2)
        rPr = run._element.get_or_add_rPr()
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


def object_names(t):
    names = []
    for obj in t['objects']:
        names.append(obj.split(':', 1)[0].strip())
    return ', '.join(names)


def build_tz(doc, t):
    kind = 'Web-приложение на платформе 1С:Предприятие 8.3 (управляемое приложение + публикация Web-клиента)' if t['web'] else 'информационная система на платформе 1С:Предприятие 8.3 (управляемое приложение)'
    add_lead(doc, 'Объект сопровождения: ',
             f'{kind}; учебная конфигурация «{t["title"]}». Основные объекты метаданных: {object_names(t)}.')
    add_lead(doc, 'Цель сопровождения: ',
             'обеспечение бесперебойной работы информационной системы, сохранение целостности и актуальности данных, '
             'исправление ошибок, обновление платформы и конфигурации, консультирование пользователей и развитие '
             'функциональности по заявкам.')
    add_lead(doc, 'Состав работ: ',
             'актуализация справочных данных; исправление ошибок ввода и ошибок конфигурации; обновление платформы '
             '1С:Предприятие 8.3, конфигурации и расширений; регламентные операции и обслуживание информационной базы; '
             'резервное копирование и проверка восстановления; администрирование пользователей и ролей; консультирование '
             'и обучение пользователей; доработка форм, отчётов и запросов; ведение эксплуатационной документации.')
    add_lead(doc, 'Регламент: ',
             'плановые профилактические работы — не реже 1 раза в месяц; резервная копия информационной базы — ежедневно; '
             'реакция на критический инцидент — до 4 часов, на обычную заявку — до 1 рабочего дня; целевое время '
             'восстановления (RTO) — не более 8 часов, допустимая точка восстановления (RPO) — не более 24 часов. '
             'Обновления платформы и конфигурации устанавливаются после проверки на тестовой копии.')
    add_lead(doc, 'Приёмка и контроль: ',
             'проверка контрольными выборками из задания (все запросы выполняются в консоли запросов 1С на тестовой копии), '
             'сверка количества записей и связей, проверка форм и отчёта, проверка ролей и прав доступа, оформление акта '
             'приёмки и журнала изменений.')
    learn = ('руководство пользователя 1С: вход в систему, интерфейс и разделы, работа со справочниками и документами, '
             'поиск и отбор, формирование отчёта «Выборки», правила ввода и исправления данных, действия при сбое; '
             'краткая памятка на 1–2 страницы; практическое занятие с разбором контрольных выборок.')
    if t['web']:
        learn += (' Отдельный раздел — работа через браузер (Web-клиент): адрес публикации, вход, открытие форм '
                  'списков и элементов, формирование отчёта, завершение сеанса.')
    add_lead(doc, 'Обучающая документация: ', learn)


def build_security(doc, t):
    add_lead(doc, 'Организационные меры: ',
             'утвердить политику обработки данных и регламент доступа; назначить ответственного за сопровождение; '
             'обучить пользователей правилам работы и запретить передачу учётных данных; вести учёт изменений конфигурации.')
    add_lead(doc, 'Разграничение доступа в 1С: ',
             'роли «Полные права» (администратор: настройки, обновления, резервные копии), «Оператор» (ввод и изменение '
             'данных), «Пользователь» (только чтение, отчёты и выборки). Пользователи включаются в профили групп доступа; '
             'при необходимости применяются ограничения на уровне записей (RLS) по подразделению, району, магазину, группе '
             'или иному признаку. Уникальные учётные записи, парольная политика, при возможности — интеграция с Active Directory.')
    add_lead(doc, 'Надёжность и резервирование: ',
             'резервное копирование по правилу 3–2–1 (не менее трёх копий, два носителя, одна копия вне основной площадки): '
             'выгрузка информационной базы в файл .dt и/или резервное копирование СУБД; регулярная проверка восстановления '
             'на тестовой базе; кластер серверов 1С и СУБД с резервированием, ИБП и RAID; мониторинг доступности, журналов '
             'и свободного места; хранение резервных копий с шифрованием.')
    add_lead(doc, 'Целостность и защита данных: ',
             'контроль заполнения реквизитов и ссылочной целостности на формах и в конфигурации; проведение документов и '
             'транзакции при изменении связанных объектов; проверка дублей и корректности данных регламентными отчётами; '
             'защита персональных данных (ФИО, адреса, телефоны) по требованиям 152-ФЗ: минимально необходимый состав '
             'данных, ограничение доступа, логирование доступа.')
    if t['web']:
        add_lead(doc, 'Защита Web-клиента и публикации: ',
                 'публикация только по HTTPS, современные TLS-протоколы; обновление веб-сервера (Apache/IIS) и платформы 1С; '
                 'ограничение доступа к консоли администрирования и файлам публикации; серверная проверка данных на формах, '
                 'роли и RLS для пользователей Web-клиента; запрет анонимного доступа, таймаут сеанса, защита от '
                 'несанкционированных внешних отчётов и обработок; резервное копирование базы и файлов публикации.')
    else:
        add_lead(doc, 'Защита работы с 1С: ',
                 'клиент-серверный вариант работы; доступ к СУБД только с сервера 1С, ограничение прав учётной записи СУБД; '
                 'запрет неконтролируемых внешних отчётов и обработок; защита конфигурации от несанкционированного изменения; '
                 'контроль установленных расширений и обновлений.')
    add_lead(doc, 'Контроль и аудит: ',
             'журнал регистрации 1С (входы, изменения данных, ошибки), журнал действий пользователя и журналы веб-сервера; '
             'периодический анализ ошибок и подозрительной активности; пересмотр прав при увольнении/переводе; план действий '
             'при инциденте и тестирование сценария восстановления не реже одного раза в квартал.')


def make_doc():
    doc = Document()

    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(11)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    for i in range(1, 4):
        hs = doc.styles[f'Heading {i}']
        hs.font.name = 'Times New Roman'

    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(1.7)
        section.bottom_margin = Cm(1.7)
        section.left_margin = Cm(2.0)
        section.right_margin = Cm(1.5)

    # Титульный лист
    for _ in range(4):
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
    r = p.add_run('Платформа 1С:Предприятие 8.3')
    r.bold = True
    r.font.size = Pt(15)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('Специальность 09.02.07 «Информационные системы и программирование»')
    r.font.size = Pt(12.5)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('Билеты № 1–30: объекты метаданных, запросы на языке 1С, ТЗ на сопровождение и безопасность')
    r.font.size = Pt(12)
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('В документе: 30 билетов × 3 задания (объекты метаданных и запросы 1С, ТЗ на сопровождение и обучающая документация, '
                  'меры надёжности и безопасности) и 72 ответа на теоретические вопросы.')
    r.italic = True
    r.font.size = Pt(10.5)
    doc.add_page_break()

    # Пояснение
    doc.add_heading('Как устроены ответы', level=1)
    doc.add_paragraph(
        'Ответы ориентированы на платформу 1С:Предприятие 8.3 и управляемое приложение. Для каждого билета приведены объекты '
        'метаданных конфигурации (справочники, документы, регистры сведений), описание связей между ними, запросы на языке '
        'запросов 1С для всех выборок из билета, техническое задание на сопровождение и обучающая документация, меры обеспечения '
        'надёжности и безопасности.')
    doc.add_paragraph(
        'Объекты метаданных описаны в объёме, достаточном для выполнения задания: для справочников перечислены реквизиты, для '
        'документов — реквизиты и табличные части (если они нужны), для регистров сведений — измерения и ресурсы. Связи задаются '
        'ссылками на справочники, документами и регистрами сведений. Запросы написаны на языке запросов 1С:Предприятие 8.3 '
        '(строковые константы — в двойных кавычках, даты — через ДАТАВРЕМЯ, итоги — через СУММА/КОЛИЧЕСТВО/СРЕДНЕЕ); '
        'сложные выборки используют временные таблицы и несколько инструкций, разделённых точкой с запятой.')
    doc.add_paragraph(
        'Для Web-билетов конфигурация дополняется управляемыми формами списков и элементов, отчётом «Выборки» и публикацией '
        'информационной базы на веб-сервере. Пользователи работают через браузер (Web-клиент) или тонкий клиент. В таблице '
        'указаны формы и отчёт, которые нужно создать; публикация выполняется из консоли администрирования сервера 1С или '
        'утилитой webinst, внешний доступ — по HTTPS.')
    doc.add_paragraph(
        'Запросы можно проверить в консоли запросов после создания объектов и заполнения тестовыми данными. Тексты заданий 2 и 3 '
        'представляют собой готовый шаблон, адаптированный под предметную область каждого билета. Теоретические вопросы приведены '
        'в конце документа в порядке экзаменационного листа.')
    doc.add_page_break()

    # Билеты
    for t in TICKETS:
        doc.add_heading(f'Билет № {t["n"]}. {t["title"]}', level=1)
        kind = 'Web-приложение на 1С:Предприятие 8.3' if t['web'] else 'Учебная конфигурация на 1С:Предприятие 8.3'
        p = doc.add_paragraph()
        r = p.add_run(f'Тип решения: {kind}. Оцениваемые компетенции: ОК 1–9, ПК 6.1–6.5.')
        r.italic = True

        doc.add_heading('Задание 1. Создание справочника по предметной области', level=2)
        doc.add_paragraph(
            'В конфигураторе создаются перечисленные ниже объекты метаданных. Модель построена по минимальному списку '
            'характеристик билета; при необходимости состав реквизитов можно расширить, не меняя логику запросов.')
        doc.add_paragraph('Объекты метаданных конфигурации:').runs[0].bold = True
        for obj in t['objects']:
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(obj)
        p = doc.add_paragraph()
        p.add_run('Связи объектов: ').bold = True
        p.add_run(t['links'])

        if t['web']:
            doc.add_paragraph('Формы, отчёт и публикация Web-клиента:').runs[0].bold = True
            table = doc.add_table(rows=1, cols=2)
            table.style = 'Table Grid'
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            hdr = table.rows[0].cells
            hdr[0].text = 'Форма / отчёт'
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
            doc.add_paragraph(
                'Все перечисленные формы создаются как управляемые формы. Отчёт «Выборки» реализуется на системе компоновки '
                'данных (СКД) или отдельными запросами с параметрами. Информационная база публикуется на веб-сервере (Apache/IIS) '
                'через консоль администрирования сервера 1С или утилиту webinst; пользователи открывают её в браузере по адресу '
                'вида https://<сервер>/<имя_базы>. Для внешнего доступа применяются HTTPS и обратный прокси.')
            doc.add_paragraph()

        doc.add_paragraph('Запросы на языке 1С (для консоли запросов):').runs[0].bold = True
        for i, (label, query) in enumerate(t['queries'], 1):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(f'{i}) {label}')
            r.bold = True
            add_code(doc, query)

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

    doc.save(OUT_DOCX)
    return OUT_DOCX


def convert_pdf():
    try:
        subprocess.run(
            ['libreoffice', '--headless', '--convert-to', 'pdf', '--outdir', BASE, OUT_DOCX],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180
        )
    except Exception as e:
        print('PDF conversion failed:', e)
        return None
    return OUT_PDF


if __name__ == '__main__':
    path = make_doc()
    pdf = convert_pdf()
    print('DOCX:', path)
    print('PDF:', pdf)
