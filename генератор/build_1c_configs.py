# -*- coding: utf-8 -*-
"""Генератор 30 учебных конфигураций 1С:Предприятие 8.3 по билетам ПМ.06.

Скрипт собирает XML-выгрузку конфигурации для каждого билета, загружает её
в отдельную файловую базу через 1cv8t, обновляет конфигурацию БД и сохраняет
готовые файлы .cf и .dt в каталог билеты/<номер билета>/.
"""

import html
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "билеты"
WORK_DIR = Path("/tmp/opencode/build_1c_configs")
RUN_1C = Path("/home/MAX/1c-install/run-1c.sh")
EMPTY_DUMP = Path("/tmp/opencode/dump_empty")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_1c_1_10 import TICKETS_1C_1_10
from data_1c_11_20 import TICKETS_1C_11_20
from data_1c_21_30 import TICKETS_1C_21_30
from bsl_gen import collect_requirements, generate_demo_module, generate_queries_module
from xml_extra import (
    common_module_xml, report_xml, report_form_meta_xml, report_form_xml,
    report_form_module_bsl, subsystem_xml, managed_application_module_bsl,
)

TICKETS = TICKETS_1C_1_10 + TICKETS_1C_11_20 + TICKETS_1C_21_30

HEADER = '''\ufeff<?xml version="1.0" encoding="UTF-8"?>
<MetaDataObject xmlns="http://v8.1c.ru/8.3/MDClasses" xmlns:app="http://v8.1c.ru/8.2/managed-application/core" xmlns:cfg="http://v8.1c.ru/8.1/data/enterprise/current-config" xmlns:cmi="http://v8.1c.ru/8.2/managed-application/cmi" xmlns:ent="http://v8.1c.ru/8.1/data/enterprise" xmlns:lf="http://v8.1c.ru/8.2/managed-application/logform" xmlns:style="http://v8.1c.ru/8.1/data/ui/style" xmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system" xmlns:v8="http://v8.1c.ru/8.1/data/core" xmlns:v8ui="http://v8.1c.ru/8.1/data/ui" xmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web" xmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows" xmlns:xen="http://v8.1c.ru/8.3/xcf/enums" xmlns:xpr="http://v8.1c.ru/8.3/xcf/predef" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.20">
'''

MONEY_NAMES = {
    "Цена", "Стоимость", "Сумма", "Оклад", "Прибыль", "Задолженность",
    "Вклад", "УставныйКапитал", "ЦенаЛицензии", "ЦенаПартии",
    "СтоимостьУстановки", "СтоимостьПроезда", "ЦенаЗаЕдиницу",
    "ЗакупочнаяЦена", "СебестоимостьЕдиницы", "СебестоимостьПоставщика",
    "ЦенаЗаЕдиницу", "ЦенаПартии", "ЦенаЛицензии", "Оклад",
}

# Ссылки, в описаниях которых не указан явно справочник-владелец.
REF_GUESS = {
    ("Студент", 2): "Студенты", ("Дисциплина", 2): "Дисциплины",
    ("Актер", 5): "Актеры", ("Роль", 5): "Роли", ("Режиссер", 5): "Режиссеры",
    ("Ученый", 6): "Ученые", ("Конференция", 6): "Конференции",
    ("Автомобиль", 7): "Автомобили", ("Механик", 7): "Механики", ("Мастерская", 7): "Мастерские",
    ("Работа", 8): "Работы", ("Сотрудник", 8): "Сотрудники",
    ("ВидТранспорта", 9): "ВидыТранспорта",
    ("Самолет", 10): "Самолеты", ("Маршрут", 10): "Маршруты",
    ("Группа", 11): "Группы", ("Дисциплина", 11): "Дисциплины", ("Преподаватель", 11): "Преподаватели",
    ("Процесс", 12): "Процессы", ("Ресурс", 12): "Ресурсы",
    ("Предприятие", 14): "Предприятия", ("Продукция", 14): "Продукция",
    ("Автомобиль", 15): "Автомобили", ("Водитель", 15): "Водители",
    ("Спортсмен", 16): "Спортсмены", ("ВидСпорта", 16): "ВидыСпорта", ("Соревнование", 16): "Соревнования",
    ("Дом", 17): "Дома", ("Квартира", 17): "Квартиры", ("ВидОплаты", 17): "ВидыОплаты",
    ("Факультет", 18): "Факультеты",
    ("ФирмаИзготовитель", 19): "ФирмыИзготовители", ("Модель", 19): "МоделиПЭВМ", ("ФирмаРеализатор", 19): "ФирмыРеализаторы",
    ("Корабль", 20): "Корабли", ("Порт", 20): "Порты",
    ("Аптека", 4): "Аптеки", ("Лекарство", 4): "Лекарства", ("Болезнь", 4): "Болезни",
    ("Страна", 13): "Страны", ("Национальность", 13): "Национальности",
    ("Студент", 18): "Студенты", ("Группа", 18): "Группы",
}


def uid():
    return str(uuid.uuid4())


def esc(s):
    return html.escape(str(s), quote=True)


def syn(content):
    return (
        "\t\t\t<Synonym>\n"
        "\t\t\t\t<v8:item>\n"
        "\t\t\t\t\t<v8:lang>ru</v8:lang>\n"
        f"\t\t\t\t\t<v8:content>{esc(content)}</v8:content>\n"
        "\t\t\t\t</v8:item>\n"
        "\t\t\t</Synonym>"
    )


def type_xml(t, ticket_n):
    kind = t["kind"]
    if kind == "string":
        return (
            "\t\t\t\t\t\t<Type>\n"
            "\t\t\t\t\t\t\t<v8:Type>xs:string</v8:Type>\n"
            "\t\t\t\t\t\t\t<v8:StringQualifiers>\n"
            "\t\t\t\t\t\t\t\t<v8:Length>100</v8:Length>\n"
            "\t\t\t\t\t\t\t\t<v8:AllowedLength>Variable</v8:AllowedLength>\n"
            "\t\t\t\t\t\t\t</v8:StringQualifiers>\n"
            "\t\t\t\t\t\t</Type>"
        )
    if kind == "number":
        frac = 2 if t["name"] in MONEY_NAMES else 0
        return (
            "\t\t\t\t\t\t<Type>\n"
            "\t\t\t\t\t\t\t<v8:Type>xs:decimal</v8:Type>\n"
            "\t\t\t\t\t\t\t<v8:NumberQualifiers>\n"
            "\t\t\t\t\t\t\t\t<v8:Digits>15</v8:Digits>\n"
            f"\t\t\t\t\t\t\t\t<v8:FractionDigits>{frac}</v8:FractionDigits>\n"
            "\t\t\t\t\t\t\t\t<v8:AllowedSign>Any</v8:AllowedSign>\n"
            "\t\t\t\t\t\t\t</v8:NumberQualifiers>\n"
            "\t\t\t\t\t\t</Type>"
        )
    if kind == "date":
        return (
            "\t\t\t\t\t\t<Type>\n"
            "\t\t\t\t\t\t\t<v8:Type>xs:dateTime</v8:Type>\n"
            "\t\t\t\t\t\t\t<v8:DateQualifiers>\n"
            "\t\t\t\t\t\t\t\t<v8:DateFractions>DateTime</v8:DateFractions>\n"
            "\t\t\t\t\t\t\t</v8:DateQualifiers>\n"
            "\t\t\t\t\t\t</Type>"
        )
    if kind == "bool":
        return (
            "\t\t\t\t\t\t<Type>\n"
            "\t\t\t\t\t\t\t<v8:Type>xs:boolean</v8:Type>\n"
            "\t\t\t\t\t\t</Type>"
        )
    if kind == "ref":
        target = t["target"]
        return (
            "\t\t\t\t\t\t<Type>\n"
            f"\t\t\t\t\t\t\t<v8:Type>cfg:CatalogRef.{esc(target)}</v8:Type>\n"
            "\t\t\t\t\t\t</Type>"
        )
    raise ValueError(kind)


def attr_xml(t, mode="catalog"):
    """mode: catalog | document | tabular | register."""
    indent = "\t\t\t" if mode in ("catalog", "document") else "\t\t\t\t"
    inner = indent + "\t"
    name = t["name"]
    typ = type_xml(t, t.get("ticket_n", 0))
    # type_xml уже с отступами под уровень <Properties> вложенного объекта
    # (6 табов). Для вложенных объектов это совпадает, для регистров — нет.
    if mode == "register":
        typ = "\n".join(("\t" + line) if line else line for line in typ.split("\n"))
    fill_value = '<FillValue xsi:type="xs:string"/>' if t["kind"] == "string" else '<FillValue xsi:nil="true"/>'
    lines = [
        f'{indent}<Attribute uuid="{uid()}">',
        f"{inner}<Properties>",
        f"{inner}\t<Name>{esc(name)}</Name>",
        f"{inner}\t<Synonym>",
        f"{inner}\t\t<v8:item>",
        f"{inner}\t\t\t<v8:lang>ru</v8:lang>",
        f"{inner}\t\t\t<v8:content>{esc(name)}</v8:content>",
        f"{inner}\t\t</v8:item>",
        f"{inner}\t</Synonym>",
        f"{inner}\t<Comment/>",
        typ,
        f"{inner}\t<PasswordMode>false</PasswordMode>",
        f"{inner}\t<Format/>",
        f"{inner}\t<EditFormat/>",
        f"{inner}\t<ToolTip/>",
        f"{inner}\t<MarkNegatives>false</MarkNegatives>",
        f"{inner}\t<Mask/>",
        f"{inner}\t<MultiLine>false</MultiLine>",
        f"{inner}\t<ExtendedEdit>false</ExtendedEdit>",
        f'{inner}\t<MinValue xsi:nil="true"/>',
        f'{inner}\t<MaxValue xsi:nil="true"/>',
    ]
    if mode in ("catalog", "document"):
        lines.append(f"{inner}\t<FillFromFillingValue>false</FillFromFillingValue>")
        lines.append(f"{inner}\t{fill_value}")
    lines.append(f"{inner}\t<FillChecking>DontCheck</FillChecking>")
    if mode == "register":
        lines += [
            f"{inner}\t<FillValue xsi:nil=\"true\"/>",
        ]
    lines += [
        f"{inner}\t<ChoiceFoldersAndItems>Items</ChoiceFoldersAndItems>",
        f"{inner}\t<ChoiceParameterLinks/>",
        f"{inner}\t<ChoiceParameters/>",
        f"{inner}\t<QuickChoice>Auto</QuickChoice>",
        f"{inner}\t<CreateOnInput>Auto</CreateOnInput>",
        f"{inner}\t<ChoiceForm/>",
        f"{inner}\t<LinkByType/>",
        f"{inner}\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>",
    ]
    if mode == "catalog":
        lines.append(f"{inner}\t<Use>ForItem</Use>")
    lines += [
        f"{inner}\t<Indexing>DontIndex</Indexing>",
        f"{inner}\t<FullTextSearch>Use</FullTextSearch>",
        f"{inner}\t<DataHistory>Use</DataHistory>",
        f"{inner}</Properties>",
        f"{indent}</Attribute>",
    ]
    return "\n".join(lines)


def catalog_xml(name, attrs, ticket_n):
    u = uid()
    gens = []
    for kind, cat in [
        ("CatalogObject", "Object"),
        ("CatalogRef", "Ref"),
        ("CatalogSelection", "Selection"),
        ("CatalogList", "List"),
        ("CatalogManager", "Manager"),
    ]:
        gens.append(
            f'\t\t\t<xr:GeneratedType name="{kind}.{esc(name)}" category="{cat}">\n'
            f"\t\t\t\t<xr:TypeId>{uid()}</xr:TypeId>\n"
            f"\t\t\t\t<xr:ValueId>{uid()}</xr:ValueId>\n"
            "\t\t\t</xr:GeneratedType>"
        )
    children = []
    for a in attrs:
        if a["name"] in ("Наименование", "Код", "Ссылка", "ПометкаУдаления", "ЭтоГруппа", "Родитель"):
            # Стандартные реквизиты уже есть у справочника.
            continue
        a["ticket_n"] = ticket_n
        children.append(attr_xml(a, "catalog"))
    child_xml = "\n".join(children)
    if child_xml:
        child_block = f"\t\t<ChildObjects>\n{child_xml}\n\t\t</ChildObjects>"
    else:
        child_block = "\t\t<ChildObjects/>"
    return HEADER + f'''\t<Catalog uuid="{u}">
\t\t<InternalInfo>
{chr(10).join(gens)}
\t\t</InternalInfo>
\t\t<Properties>
\t\t\t<Name>{esc(name)}</Name>
\t\t\t<Synonym>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>{esc(name)}</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Synonym>
\t\t\t<Comment/>
\t\t\t<Hierarchical>false</Hierarchical>
\t\t\t<HierarchyType>HierarchyFoldersAndItems</HierarchyType>
\t\t\t<LimitLevelCount>false</LimitLevelCount>
\t\t\t<LevelCount>2</LevelCount>
\t\t\t<FoldersOnTop>true</FoldersOnTop>
\t\t\t<UseStandardCommands>true</UseStandardCommands>
\t\t\t<Owners/>
\t\t\t<SubordinationUse>ToItems</SubordinationUse>
\t\t\t<CodeLength>9</CodeLength>
\t\t\t<DescriptionLength>100</DescriptionLength>
\t\t\t<CodeType>String</CodeType>
\t\t\t<CodeAllowedLength>Variable</CodeAllowedLength>
\t\t\t<CodeSeries>WholeCatalog</CodeSeries>
\t\t\t<CheckUnique>true</CheckUnique>
\t\t\t<Autonumbering>true</Autonumbering>
\t\t\t<DefaultPresentation>AsDescription</DefaultPresentation>
\t\t\t<Characteristics/>
\t\t\t<PredefinedDataUpdate>Auto</PredefinedDataUpdate>
\t\t\t<EditType>InDialog</EditType>
\t\t\t<QuickChoice>false</QuickChoice>
\t\t\t<ChoiceMode>BothWays</ChoiceMode>
\t\t\t<InputByString>
\t\t\t\t<xr:Field>Catalog.{esc(name)}.StandardAttribute.Description</xr:Field>
\t\t\t\t<xr:Field>Catalog.{esc(name)}.StandardAttribute.Code</xr:Field>
\t\t\t</InputByString>
\t\t\t<SearchStringModeOnInputByString>Begin</SearchStringModeOnInputByString>
\t\t\t<FullTextSearchOnInputByString>DontUse</FullTextSearchOnInputByString>
\t\t\t<ChoiceDataGetModeOnInputByString>Directly</ChoiceDataGetModeOnInputByString>
\t\t\t<DefaultObjectForm/>
\t\t\t<DefaultFolderForm/>
\t\t\t<DefaultListForm/>
\t\t\t<DefaultChoiceForm/>
\t\t\t<DefaultFolderChoiceForm/>
\t\t\t<AuxiliaryObjectForm/>
\t\t\t<AuxiliaryFolderForm/>
\t\t\t<AuxiliaryListForm/>
\t\t\t<AuxiliaryChoiceForm/>
\t\t\t<AuxiliaryFolderChoiceForm/>
\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>
\t\t\t<BasedOn/>
\t\t\t<DataLockFields/>
\t\t\t<DataLockControlMode>Managed</DataLockControlMode>
\t\t\t<FullTextSearch>Use</FullTextSearch>
\t\t\t<ObjectPresentation/>
\t\t\t<ExtendedObjectPresentation/>
\t\t\t<ListPresentation/>
\t\t\t<ExtendedListPresentation/>
\t\t\t<Explanation/>
\t\t\t<CreateOnInput>Use</CreateOnInput>
\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>
\t\t\t<DataHistory>DontUse</DataHistory>
\t\t\t<UpdateDataHistoryImmediatelyAfterWrite>false</UpdateDataHistoryImmediatelyAfterWrite>
\t\t\t<ExecuteAfterWriteDataHistoryVersionProcessing>false</ExecuteAfterWriteDataHistoryVersionProcessing>
\t\t</Properties>
{child_block}
\t</Catalog>
</MetaDataObject>
'''


def tabular_xml(doc_name, ts):
    name = ts["name"]
    attrs = []
    for a in ts["attrs"]:
        t = dict(a)
        t["ticket_n"] = 0
        attrs.append(attr_xml(t, "tabular"))
    child_xml = "\n".join(attrs)
    return f'''\t\t\t<TabularSection uuid="{uid()}">
\t\t\t\t<InternalInfo>
\t\t\t\t\t<xr:GeneratedType name="DocumentTabularSection.{esc(doc_name)}.{esc(name)}" category="TabularSection">
\t\t\t\t\t\t<xr:TypeId>{uid()}</xr:TypeId>
\t\t\t\t\t\t<xr:ValueId>{uid()}</xr:ValueId>
\t\t\t\t\t</xr:GeneratedType>
\t\t\t\t\t<xr:GeneratedType name="DocumentTabularSectionRow.{esc(doc_name)}.{esc(name)}" category="TabularSectionRow">
\t\t\t\t\t\t<xr:TypeId>{uid()}</xr:TypeId>
\t\t\t\t\t\t<xr:ValueId>{uid()}</xr:ValueId>
\t\t\t\t\t</xr:GeneratedType>
\t\t\t\t</InternalInfo>
\t\t\t\t<Properties>
\t\t\t\t\t<Name>{esc(name)}</Name>
\t\t\t\t\t<Synonym>
\t\t\t\t\t\t<v8:item>
\t\t\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t\t\t<v8:content>{esc(name)}</v8:content>
\t\t\t\t\t\t</v8:item>
\t\t\t\t\t</Synonym>
\t\t\t\t\t<Comment/>
\t\t\t\t\t<ToolTip/>
\t\t\t\t\t<FillChecking>DontCheck</FillChecking>
\t\t\t\t\t<StandardAttributes>
\t\t\t\t\t\t<xr:StandardAttribute name="LineNumber">
\t\t\t\t\t\t\t<xr:LinkByType/>
\t\t\t\t\t\t\t<xr:FillChecking>DontCheck</xr:FillChecking>
\t\t\t\t\t\t\t<xr:MultiLine>false</xr:MultiLine>
\t\t\t\t\t\t\t<xr:FillFromFillingValue>false</xr:FillFromFillingValue>
\t\t\t\t\t\t\t<xr:CreateOnInput>Auto</xr:CreateOnInput>
\t\t\t\t\t\t\t<xr:TypeReductionMode>TransformValues</xr:TypeReductionMode>
\t\t\t\t\t\t\t<xr:MaxValue xsi:nil="true"/>
\t\t\t\t\t\t\t<xr:ToolTip/>
\t\t\t\t\t\t\t<xr:ExtendedEdit>false</xr:ExtendedEdit>
\t\t\t\t\t\t\t<xr:Format/>
\t\t\t\t\t\t\t<xr:ChoiceForm/>
\t\t\t\t\t\t\t<xr:QuickChoice>Auto</xr:QuickChoice>
\t\t\t\t\t\t\t<xr:ChoiceHistoryOnInput>Auto</xr:ChoiceHistoryOnInput>
\t\t\t\t\t\t\t<xr:EditFormat/>
\t\t\t\t\t\t\t<xr:PasswordMode>false</xr:PasswordMode>
\t\t\t\t\t\t\t<xr:DataHistory>Use</xr:DataHistory>
\t\t\t\t\t\t\t<xr:MarkNegatives>false</xr:MarkNegatives>
\t\t\t\t\t\t\t<xr:MinValue xsi:nil="true"/>
\t\t\t\t\t\t\t<xr:Synonym/>
\t\t\t\t\t\t\t<xr:Comment/>
\t\t\t\t\t\t\t<xr:FullTextSearch>Use</xr:FullTextSearch>
\t\t\t\t\t\t\t<xr:ChoiceParameterLinks/>
\t\t\t\t\t\t\t<xr:FillValue xsi:nil="true"/>
\t\t\t\t\t\t\t<xr:Mask/>
\t\t\t\t\t\t\t<xr:ChoiceParameters/>
\t\t\t\t\t\t</xr:StandardAttribute>
\t\t\t\t\t</StandardAttributes>
\t\t\t\t\t<LineNumberLength>5</LineNumberLength>
\t\t\t\t</Properties>
\t\t\t\t<ChildObjects>
{child_xml}
\t\t\t\t</ChildObjects>
\t\t\t</TabularSection>'''


def standard_attr_block(name, fill_checking="DontCheck"):
    return f'''\t\t\t\t<xr:StandardAttribute name="{name}">
\t\t\t\t\t<xr:LinkByType/>
\t\t\t\t\t<xr:FillChecking>{fill_checking}</xr:FillChecking>
\t\t\t\t\t<xr:MultiLine>false</xr:MultiLine>
\t\t\t\t\t<xr:FillFromFillingValue>false</xr:FillFromFillingValue>
\t\t\t\t\t<xr:CreateOnInput>Auto</xr:CreateOnInput>
\t\t\t\t\t<xr:TypeReductionMode>TransformValues</xr:TypeReductionMode>
\t\t\t\t\t<xr:MaxValue xsi:nil="true"/>
\t\t\t\t\t<xr:ToolTip/>
\t\t\t\t\t<xr:ExtendedEdit>false</xr:ExtendedEdit>
\t\t\t\t\t<xr:Format/>
\t\t\t\t\t<xr:ChoiceForm/>
\t\t\t\t\t<xr:QuickChoice>Auto</xr:QuickChoice>
\t\t\t\t\t<xr:ChoiceHistoryOnInput>Auto</xr:ChoiceHistoryOnInput>
\t\t\t\t\t<xr:EditFormat/>
\t\t\t\t\t<xr:PasswordMode>false</xr:PasswordMode>
\t\t\t\t\t<xr:DataHistory>Use</xr:DataHistory>
\t\t\t\t\t<xr:MarkNegatives>false</xr:MarkNegatives>
\t\t\t\t\t<xr:MinValue xsi:nil="true"/>
\t\t\t\t\t<xr:Synonym/>
\t\t\t\t\t<xr:Comment/>
\t\t\t\t\t<xr:FullTextSearch>Use</xr:FullTextSearch>
\t\t\t\t\t<xr:ChoiceParameterLinks/>
\t\t\t\t\t<xr:FillValue xsi:nil="true"/>
\t\t\t\t\t<xr:Mask/>
\t\t\t\t\t<xr:ChoiceParameters/>
\t\t\t\t</xr:StandardAttribute>'''


def document_xml(name, attrs, tabulars, ticket_n):
    u = uid()
    gens = []
    for kind, cat in [
        ("DocumentObject", "Object"),
        ("DocumentRef", "Ref"),
        ("DocumentSelection", "Selection"),
        ("DocumentList", "List"),
        ("DocumentManager", "Manager"),
    ]:
        gens.append(
            f'\t\t\t<xr:GeneratedType name="{kind}.{esc(name)}" category="{cat}">\n'
            f"\t\t\t\t<xr:TypeId>{uid()}</xr:TypeId>\n"
            f"\t\t\t\t<xr:ValueId>{uid()}</xr:ValueId>\n"
            "\t\t\t</xr:GeneratedType>"
        )
    children = []
    for a in attrs:
        t = dict(a)
        t["ticket_n"] = ticket_n
        children.append(attr_xml(t, "document"))
    for ts in tabulars:
        children.append(tabular_xml(name, ts))
    child_xml = "\n".join(children)
    std = "\n".join([
        standard_attr_block("Posted"),
        standard_attr_block("Ref"),
        standard_attr_block("DeletionMark"),
        standard_attr_block("Date", fill_checking="ShowError"),
        standard_attr_block("Number"),
    ])
    return HEADER + f'''\t<Document uuid="{u}">
\t\t<InternalInfo>
{chr(10).join(gens)}
\t\t</InternalInfo>
\t\t<Properties>
\t\t\t<Name>{esc(name)}</Name>
\t\t\t<Synonym>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>{esc(name)}</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Synonym>
\t\t\t<Comment/>
\t\t\t<UseStandardCommands>true</UseStandardCommands>
\t\t\t<Numerator/>
\t\t\t<NumberType>String</NumberType>
\t\t\t<NumberLength>11</NumberLength>
\t\t\t<NumberAllowedLength>Variable</NumberAllowedLength>
\t\t\t<NumberPeriodicity>Year</NumberPeriodicity>
\t\t\t<CheckUnique>true</CheckUnique>
\t\t\t<Autonumbering>true</Autonumbering>
\t\t\t<StandardAttributes>
{std}
\t\t\t</StandardAttributes>
\t\t\t<Characteristics/>
\t\t\t<BasedOn/>
\t\t\t<InputByString>
\t\t\t\t<xr:Field>Document.{esc(name)}.StandardAttribute.Number</xr:Field>
\t\t\t</InputByString>
\t\t\t<CreateOnInput>Use</CreateOnInput>
\t\t\t<SearchStringModeOnInputByString>Begin</SearchStringModeOnInputByString>
\t\t\t<FullTextSearchOnInputByString>DontUse</FullTextSearchOnInputByString>
\t\t\t<ChoiceDataGetModeOnInputByString>Directly</ChoiceDataGetModeOnInputByString>
\t\t\t<DefaultObjectForm/>
\t\t\t<DefaultListForm/>
\t\t\t<DefaultChoiceForm/>
\t\t\t<AuxiliaryObjectForm/>
\t\t\t<AuxiliaryListForm/>
\t\t\t<AuxiliaryChoiceForm/>
\t\t\t<Posting>Deny</Posting>
\t\t\t<RealTimePosting>Deny</RealTimePosting>
\t\t\t<RegisterRecordsDeletion>AutoDeleteOff</RegisterRecordsDeletion>
\t\t\t<RegisterRecordsWritingOnPost>WriteSelected</RegisterRecordsWritingOnPost>
\t\t\t<SequenceFilling>AutoFillOff</SequenceFilling>
\t\t\t<RegisterRecords/>
\t\t\t<PostInPrivilegedMode>true</PostInPrivilegedMode>
\t\t\t<UnpostInPrivilegedMode>true</UnpostInPrivilegedMode>
\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>
\t\t\t<DataLockFields/>
\t\t\t<DataLockControlMode>Managed</DataLockControlMode>
\t\t\t<FullTextSearch>Use</FullTextSearch>
\t\t\t<ObjectPresentation/>
\t\t\t<ExtendedObjectPresentation/>
\t\t\t<ListPresentation/>
\t\t\t<ExtendedListPresentation/>
\t\t\t<Explanation/>
\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>
\t\t\t<DataHistory>DontUse</DataHistory>
\t\t\t<UpdateDataHistoryImmediatelyAfterWrite>false</UpdateDataHistoryImmediatelyAfterWrite>
\t\t\t<ExecuteAfterWriteDataHistoryVersionProcessing>false</ExecuteAfterWriteDataHistoryVersionProcessing>
\t\t</Properties>
\t\t<ChildObjects>
{child_xml}
\t\t</ChildObjects>
\t</Document>
</MetaDataObject>
'''


def register_member_xml(kind, t):
    """kind: Resource или Dimension."""
    name = t["name"]
    # Внутри InformationRegister уровень вложенности на один больше.
    typ = type_xml(t, t.get("ticket_n", 0))
    typ = "\n".join(("\t" + line) if line else line for line in typ.split("\n"))
    if kind == "Dimension":
        extra = (
            "\t\t\t\t\t<Master>true</Master>\n"
            "\t\t\t\t\t<MainFilter>true</MainFilter>\n"
            "\t\t\t\t\t<DenyIncompleteValues>true</DenyIncompleteValues>\n"
            "\t\t\t\t\t<Indexing>DontIndex</Indexing>\n"
            "\t\t\t\t\t<FullTextSearch>Use</FullTextSearch>\n"
            "\t\t\t\t\t<DataHistory>Use</DataHistory>\n"
            "\t\t\t\t\t<TypeReductionMode>TransformValues</TypeReductionMode>"
        )
    else:
        extra = (
            "\t\t\t\t\t<Indexing>DontIndex</Indexing>\n"
            "\t\t\t\t\t<FullTextSearch>Use</FullTextSearch>\n"
            "\t\t\t\t\t<DataHistory>Use</DataHistory>"
        )
    return f'''\t\t\t<{kind} uuid="{uid()}">
\t\t\t\t<Properties>
\t\t\t\t\t<Name>{esc(name)}</Name>
\t\t\t\t\t<Synonym>
\t\t\t\t\t\t<v8:item>
\t\t\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t\t\t<v8:content>{esc(name)}</v8:content>
\t\t\t\t\t\t</v8:item>
\t\t\t\t\t</Synonym>
\t\t\t\t\t<Comment/>
{typ}
\t\t\t\t\t<PasswordMode>false</PasswordMode>
\t\t\t\t\t<Format/>
\t\t\t\t\t<EditFormat/>
\t\t\t\t\t<ToolTip/>
\t\t\t\t\t<MarkNegatives>false</MarkNegatives>
\t\t\t\t\t<Mask/>
\t\t\t\t\t<MultiLine>false</MultiLine>
\t\t\t\t\t<ExtendedEdit>false</ExtendedEdit>
\t\t\t\t\t<MinValue xsi:nil="true"/>
\t\t\t\t\t<MaxValue xsi:nil="true"/>
\t\t\t\t\t<FillFromFillingValue>false</FillFromFillingValue>
\t\t\t\t\t<FillValue xsi:nil="true"/>
\t\t\t\t\t<FillChecking>DontCheck</FillChecking>
\t\t\t\t\t<ChoiceFoldersAndItems>Items</ChoiceFoldersAndItems>
\t\t\t\t\t<ChoiceParameterLinks/>
\t\t\t\t\t<ChoiceParameters/>
\t\t\t\t\t<QuickChoice>Auto</QuickChoice>
\t\t\t\t\t<CreateOnInput>Auto</CreateOnInput>
\t\t\t\t\t<ChoiceForm/>
\t\t\t\t\t<LinkByType/>
\t\t\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>
{extra}
\t\t\t\t</Properties>
\t\t\t</{kind}>'''


def information_register_xml(name, dims, resources, ticket_n):
    u = uid()
    gens = []
    for kind, cat in [
        ("InformationRegisterRecord", "Record"),
        ("InformationRegisterManager", "Manager"),
        ("InformationRegisterSelection", "Selection"),
        ("InformationRegisterList", "List"),
        ("InformationRegisterRecordSet", "RecordSet"),
        ("InformationRegisterRecordKey", "RecordKey"),
        ("InformationRegisterRecordManager", "RecordManager"),
    ]:
        gens.append(
            f'\t\t\t<xr:GeneratedType name="{kind}.{esc(name)}" category="{cat}">\n'
            f"\t\t\t\t<xr:TypeId>{uid()}</xr:TypeId>\n"
            f"\t\t\t\t<xr:ValueId>{uid()}</xr:ValueId>\n"
            "\t\t\t</xr:GeneratedType>"
        )
    members = []
    for r in resources:
        t = dict(r)
        t["ticket_n"] = ticket_n
        members.append(register_member_xml("Resource", t))
    for d in dims:
        t = dict(d)
        t["ticket_n"] = ticket_n
        members.append(register_member_xml("Dimension", t))
    members_xml = "\n".join(members)
    return HEADER + f'''\t<InformationRegister uuid="{u}">
\t\t<InternalInfo>
{chr(10).join(gens)}
\t\t</InternalInfo>
\t\t<Properties>
\t\t\t<Name>{esc(name)}</Name>
\t\t\t<Synonym>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>{esc(name)}</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Synonym>
\t\t\t<Comment/>
\t\t\t<UseStandardCommands>true</UseStandardCommands>
\t\t\t<EditType>InDialog</EditType>
\t\t\t<DefaultRecordForm/>
\t\t\t<DefaultListForm/>
\t\t\t<AuxiliaryRecordForm/>
\t\t\t<AuxiliaryListForm/>
\t\t\t<InformationRegisterPeriodicity>Nonperiodical</InformationRegisterPeriodicity>
\t\t\t<WriteMode>Independent</WriteMode>
\t\t\t<MainFilterOnPeriod>false</MainFilterOnPeriod>
\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>
\t\t\t<DataLockControlMode>Managed</DataLockControlMode>
\t\t\t<FullTextSearch>Use</FullTextSearch>
\t\t\t<EnableTotalsSliceFirst>false</EnableTotalsSliceFirst>
\t\t\t<EnableTotalsSliceLast>false</EnableTotalsSliceLast>
\t\t\t<RecordPresentation/>
\t\t\t<ExtendedRecordPresentation/>
\t\t\t<ListPresentation/>
\t\t\t<ExtendedListPresentation/>
\t\t\t<Explanation/>
\t\t\t<DataHistory>DontUse</DataHistory>
\t\t\t<UpdateDataHistoryImmediatelyAfterWrite>false</UpdateDataHistoryImmediatelyAfterWrite>
\t\t\t<ExecuteAfterWriteDataHistoryVersionProcessing>false</ExecuteAfterWriteDataHistoryVersionProcessing>
\t\t</Properties>
\t\t<ChildObjects>
{members_xml}
\t\t</ChildObjects>
\t</InformationRegister>
</MetaDataObject>
'''


_TYPE_RE = re.compile(r"^(?P<name>[^()]+?)\s*\((?P<type>[^()]*)\)\s*$")


def split_top_level(text, sep=";"):
    """Разделяет строку по sep вне круглых скобок и кавычек-ёлочек."""
    parts = []
    buf = []
    depth = 0
    quote = False
    for ch in text:
        if ch == "«":
            quote = True
        elif ch == "»":
            quote = False
        elif not quote and ch == "(":
            depth += 1
        elif not quote and ch == ")":
            depth = max(0, depth - 1)
        if ch == sep and depth == 0 and not quote:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return parts


def parse_attr_list(text, ticket_n, ref_ctx=None):
    attrs = []
    for part in re.split(r",\s*(?![^()]*\))", text.strip().rstrip(".")):
        part = part.strip().rstrip(".")
        if not part:
            continue
        m = _TYPE_RE.match(part)
        if not m:
            # Иногда после типа идёт пояснение в скобках, например «Номер (Число)».
            continue
        name = m.group("name").strip()
        typ = m.group("type").strip()
        low = typ.lower()
        if low.startswith("строка"):
            kind, target = "string", None
        elif low.startswith("число"):
            kind, target = "number", None
        elif low.startswith("дата"):
            kind, target = "date", None
        elif low.startswith("булево"):
            kind, target = "bool", None
        elif low.startswith("ссылка"):
            mm = re.search(r"«([^»]+)»", typ)
            if mm:
                target = mm.group(1)
            elif (name, ticket_n) in REF_GUESS:
                target = REF_GUESS[(name, ticket_n)]
            else:
                target = (ref_ctx or {}).get(name)
                if not target:
                    raise ValueError(f"Не удалось определить ссылку: билет {ticket_n}, {part}")
            kind = "ref"
        else:
            raise ValueError(f"Неизвестный тип: билет {ticket_n}, {part}")
        attrs.append({"name": name, "kind": kind, "target": target})
    return attrs


def parse_ticket(ticket):
    n = ticket["n"]
    objects = {"catalog": [], "document": [], "register": []}
    for line in ticket["objects"]:
        line = line.strip().rstrip(".")
        if line.startswith("Справочник «"):
            name = re.search(r"«([^»]+)»", line).group(1)
            rest = line.split("»:", 1)[1].strip() if "»:" in line else ""
            attr_part = ""
            if "реквизиты:" in rest:
                attr_part = rest.split("реквизиты:", 1)[1].strip()
            elif "реквизит " in rest:
                attr_part = rest.split("реквизит ", 1)[1].strip()
            attrs = parse_attr_list(attr_part, n) if attr_part else []
            objects["catalog"].append({"name": name, "attrs": attrs})
        elif line.startswith("Документ «"):
            name = re.search(r"«([^»]+)»", line).group(1)
            rest = line.split("»:", 1)[1].strip() if "»:" in line else ""
            tabulars = []
            # Отделяем табличную часть, если она есть.
            if "табличная часть «" in rest:
                head, tail = rest.split("табличная часть «", 1)
                ts_name, tail = tail.split("»", 1)
                ts_body = tail.lstrip(": ").strip()
                # После описания табличной части может идти хвост через ;.
                ts_body = split_top_level(ts_body, ";")[0].strip()
                rest = head.rstrip("; ,").strip()
                tabulars.append({"name": ts_name, "attrs": parse_attr_list(ts_body, n)})
            # Убираем хвост после ; (например, «дата документа — ...»).
            rest = split_top_level(rest, ";")[0].strip().rstrip(".")
            m = re.search(r"реквизиты\s*:?\s+(.*)$", rest)
            if m:
                attr_part = m.group(1).strip()
            else:
                m = re.search(r"реквизит\s+(.*)$", rest)
                attr_part = m.group(1).strip() if m else ""
            attr_part = attr_part.strip().rstrip(".")
            attrs = parse_attr_list(attr_part, n) if attr_part else []
            objects["document"].append({"name": name, "attrs": attrs, "tabulars": tabulars})
        elif line.startswith("Регистр сведений «"):
            name = re.search(r"«([^»]+)»", line).group(1)
            rest = line.split("»:", 1)[1].strip() if "»:" in line else ""
            dims_part = ""
            res_part = ""
            if rest.startswith("измерения"):
                body = rest[len("измерения"):].strip()
                # Ресурсы начинаются после «; ресурс...»
                if "; ресурс" in body:
                    dims_part, tail = body.split(";", 1)
                    res_part = tail.strip()
                    res_part = re.sub(r"^ресурсы?\s*", "", res_part)
                elif re.search(r";\s*ресурс", body):
                    dims_part, res_part = re.split(r";\s*ресурс[^:]*:?", body, maxsplit=1)
                else:
                    dims_part = body
            if "не нужен" in res_part or "нет" == res_part.strip():
                res_part = ""
            # Измерения могут быть без типов: «Аптека, Лекарство».
            dims = []
            for part in re.split(r",\s*(?![^()]*\))", dims_part.strip().rstrip(".")):
                part = part.strip().rstrip(".")
                if not part:
                    continue
                m = _TYPE_RE.match(part)
                if m:
                    dname, dtype = m.group("name").strip(), m.group("type").strip()
                    if dtype.lower().startswith("ссылка"):
                        mm = re.search(r"«([^»]+)»", dtype)
                        target = mm.group(1) if mm else REF_GUESS.get((dname, n))
                        dims.append({"name": dname, "kind": "ref", "target": target})
                    elif dtype.lower().startswith("строка"):
                        dims.append({"name": dname, "kind": "string", "target": None})
                    else:
                        dims.append({"name": dname, "kind": "ref", "target": REF_GUESS.get((dname, n))})
                else:
                    target = REF_GUESS.get((part, n))
                    dims.append({"name": part, "kind": "ref", "target": target})
            resources = parse_attr_list(res_part, n) if res_part else []
            objects["register"].append({"name": name, "dims": dims, "resources": resources})
        else:
            raise ValueError(f"Не распознана строка объекта: {line}")
    return objects


def make_config(ticket, ticket_dir):
    cfg = ticket_dir / "cfg"
    if cfg.exists():
        shutil.rmtree(cfg)
    (cfg / "Catalogs").mkdir(parents=True)
    (cfg / "Documents").mkdir(parents=True)
    (cfg / "InformationRegisters").mkdir(parents=True)
    (cfg / "Languages").mkdir(parents=True)
    empty = EMPTY_DUMP
    (cfg / "Languages" / "Русский.xml").write_text(
        (empty / "Languages" / "Русский.xml").read_text(encoding="utf-8-sig"), encoding="utf-8"
    )
    (cfg / "ConfigDumpInfo.xml").write_text(
        (empty / "ConfigDumpInfo.xml").read_text(encoding="utf-8-sig"), encoding="utf-8"
    )
    objects = parse_ticket(ticket)
    for c in objects["catalog"]:
        (cfg / "Catalogs" / f"{c['name']}.xml").write_text(
            catalog_xml(c["name"], c["attrs"], ticket["n"]), encoding="utf-8"
        )
    for d in objects["document"]:
        (cfg / "Documents" / f"{d['name']}.xml").write_text(
            document_xml(d["name"], d["attrs"], d["tabulars"], ticket["n"]), encoding="utf-8"
        )
    for r in objects["register"]:
        (cfg / "InformationRegisters" / f"{r['name']}.xml").write_text(
            information_register_xml(r["name"], r["dims"], r["resources"], ticket["n"]), encoding="utf-8"
        )

    # Общие модули с демо-данными и запросами.
    req = collect_requirements(ticket, objects)
    for mod_name, mod_bsl in [
        ("ВыборкиСервер", generate_queries_module(ticket, objects)),
        ("ДемоДанныеСервер", generate_demo_module(ticket, objects, req)),
    ]:
        mod_dir = cfg / "CommonModules" / mod_name / "Ext"
        mod_dir.mkdir(parents=True, exist_ok=True)
        (cfg / "CommonModules" / f"{mod_name}.xml").write_text(common_module_xml(mod_name), encoding="utf-8")
        (mod_dir / "Module.bsl").write_text(mod_bsl, encoding="utf-8")

    # Отчёт «Выборки» с управляемой формой.
    report_dir = cfg / "Reports" / "Выборки"
    form_meta_dir = report_dir / "Forms" / "ФормаОтчета" / "Ext"
    form_meta_dir.mkdir(parents=True, exist_ok=True)
    (report_dir.parent / "Выборки.xml").write_text(report_xml("Выборки", "ФормаОтчета"), encoding="utf-8")
    (report_dir / "Forms" / "ФормаОтчета.xml").write_text(report_form_meta_xml("ФормаОтчета"), encoding="utf-8")
    (form_meta_dir / "Form.xml").write_text(report_form_xml(), encoding="utf-8")
    (form_meta_dir / "Form").mkdir(exist_ok=True)
    (form_meta_dir / "Form" / "Module.bsl").write_text(report_form_module_bsl(), encoding="utf-8")

    # Подсистема и модуль приложения.
    (cfg / "Subsystems").mkdir(parents=True, exist_ok=True)
    (cfg / "Subsystems" / "Билет.xml").write_text(subsystem_xml("Билет", objects), encoding="utf-8")
    (cfg / "Ext").mkdir(parents=True, exist_ok=True)
    (cfg / "Ext" / "ManagedApplicationModule.bsl").write_text(managed_application_module_bsl(), encoding="utf-8")

    conf = (empty / "Configuration.xml").read_text(encoding="utf-8-sig")
    # Новый uuid конфигурации, чтобы конфигурации не конфликтовали при сравнении/объединении.
    conf = re.sub(
        r'(<Configuration uuid=")[0-9a-f-]{36}(")',
        lambda m: m.group(1) + uid() + m.group(2),
        conf,
        count=1,
    )
    title = f"Билет {ticket['n']:02d}. {ticket['title']}"
    conf = conf.replace("<Name>Конфигурация</Name>", "<Name>Конфигурация</Name>", 1)
    child_lines = ["\t\t\t<Language>Русский</Language>"]
    for c in objects["catalog"]:
        child_lines.append(f"\t\t\t<Catalog>{esc(c['name'])}</Catalog>")
    for d in objects["document"]:
        child_lines.append(f"\t\t\t<Document>{esc(d['name'])}</Document>")
    for r in objects["register"]:
        child_lines.append(f"\t\t\t<InformationRegister>{esc(r['name'])}</InformationRegister>")
    child_lines += [
        "\t\t\t<CommonModule>ВыборкиСервер</CommonModule>",
        "\t\t\t<CommonModule>ДемоДанныеСервер</CommonModule>",
        "\t\t\t<Report>Выборки</Report>",
        "\t\t\t<Subsystem>Билет</Subsystem>",
    ]
    new_children = "\t\t<ChildObjects>\n" + "\n".join(child_lines) + "\n\t\t</ChildObjects>"
    conf = re.sub(r"\t\t<ChildObjects>.*?</ChildObjects>", new_children, conf, count=1, flags=re.S)
    (cfg / "Configuration.xml").write_text(conf, encoding="utf-8")
    return objects


def run_1c(args, log_path, timeout=120):
    with open(log_path, "w", encoding="utf-8") as log:
        proc = subprocess.run(
            [str(RUN_1C), *args, "/DisableStartupMessages"],
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=timeout,
        )
    return proc.returncode


def build_ticket(ticket, skip_existing=False):
    n = ticket["n"]
    slug = re.sub(r"[^\wА-Яа-яЁё]+", "_", ticket["title"]).strip("_")
    stem = f"Билет_{n:02d}_{slug}"
    ticket_out = OUT_DIR / f"{n:02d}"
    ticket_out.mkdir(parents=True, exist_ok=True)
    out_cf = ticket_out / f"{stem}.cf"
    out_dt = ticket_out / f"{stem}.dt"
    if skip_existing and out_cf.exists() and out_dt.exists():
        print(f"[{n:02d}] уже готово: {out_cf.name}")
        return True
    ticket_dir = WORK_DIR / f"ticket_{n:02d}"
    ticket_dir.mkdir(parents=True, exist_ok=True)
    objects = make_config(ticket, ticket_dir)
    base = ticket_dir / "base"
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)

    fill_report = ticket_dir / "fill_demo.txt"
    query_report = ticket_dir / "queries_result.txt"
    for p in (fill_report, query_report):
        if p.exists():
            p.unlink()
    steps = [
        ("create", ["CREATEINFOBASE", f"File={base}", f"/Out", str(ticket_dir / "create.out")], 60),
        ("load", ["DESIGNER", "/F", str(base), "/LoadConfigFromFiles", str(ticket_dir / "cfg"), f"/Out", str(ticket_dir / "load.out")], 120),
        ("update", ["DESIGNER", "/F", str(base), "/UpdateDBCfg", f"/Out", str(ticket_dir / "update.out")], 120),
        ("fill", ["ENTERPRISE", "/F", str(base), f"/CFillDemo;{fill_report}"], 180),
        ("queries", ["ENTERPRISE", "/F", str(base), f"/CRunQueries;{query_report}"], 180),
        ("dumpcf", ["DESIGNER", "/F", str(base), "/DumpCfg", str(out_cf), f"/Out", str(ticket_dir / "dumpcf.out")], 120),
        ("dumpib", ["DESIGNER", "/F", str(base), "/DumpIB", str(out_dt), f"/Out", str(ticket_dir / "dumpib.out")], 120),
    ]
    for label, args, timeout in steps:
        log_path = ticket_dir / f"{label}.log"
        try:
            rc = run_1c(args, log_path, timeout)
        except subprocess.TimeoutExpired:
            print(f"[{n:02d}] ОШИБКА на шаге {label}: таймаут")
            if log_path.exists():
                print(log_path.read_text(encoding="utf-8", errors="replace")[-2000:])
            return False
        if rc != 0:
            print(f"[{n:02d}] ОШИБКА на шаге {label}, код {rc}")
            for p in [log_path, ticket_dir / f"{label}.out"]:
                if p.exists():
                    text = p.read_text(encoding="utf-8-sig", errors="replace").strip()
                    if text:
                        print(f"--- {p.name} ---\n{text[-4000:]}")
            return False
        if label in ("fill", "queries"):
            report_path = fill_report if label == "fill" else query_report
            report_text = report_path.read_text(encoding="utf-8-sig", errors="replace").strip() if report_path.exists() else ""
            if label == "fill" and (not report_text or "ОШИБКА" in report_text):
                print(f"[{n:02d}] ОШИБКА заполнения демо-данных:\n{report_text[-3000:]}")
                if log_path.exists():
                    print(f"--- {log_path.name} ---\n{log_path.read_text(encoding='utf-8', errors='replace')[-2000:]}")
                return False
            if label == "queries" and (not report_text or "ERROR" in report_text):
                print(f"[{n:02d}] ОШИБКА выполнения запросов:\n{report_text[-4000:]}")
                if log_path.exists():
                    print(f"--- {log_path.name} ---\n{log_path.read_text(encoding='utf-8', errors='replace')[-2000:]}")
                return False
    print(
        f"[{n:02d}] {ticket['title']}: справочников {len(objects['catalog'])}, "
        f"документов {len(objects['document'])}, регистров {len(objects['register'])}; "
        f".cf {out_cf.stat().st_size} б, .dt {out_dt.stat().st_size} б"
    )
    return True


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    only = None
    start = 1
    skip_existing = False
    args = sys.argv[1:]
    if args and args[0] == "--only":
        only = {int(x) for x in args[1].split(",")}
    if "--from" in args:
        start = int(args[args.index("--from") + 1])
    if "--skip-existing" in args:
        skip_existing = True
    ok = True
    failed = []
    for ticket in TICKETS:
        if ticket["n"] < start:
            continue
        if only is not None and ticket["n"] not in only:
            continue
        if not build_ticket(ticket, skip_existing=skip_existing):
            ok = False
            failed.append(ticket["n"])
    if failed:
        print("Не собраны билеты: " + ", ".join(f"{n:02d}" for n in failed))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
