# -*- coding: utf-8 -*-
"""XML-шаблоны общих модулей, отчёта, формы и подсистемы."""

import uuid

HEADER = '''\ufeff<?xml version="1.0" encoding="UTF-8"?>
<MetaDataObject xmlns="http://v8.1c.ru/8.3/MDClasses" xmlns:app="http://v8.1c.ru/8.2/managed-application/core" xmlns:cfg="http://v8.1c.ru/8.1/data/enterprise/current-config" xmlns:cmi="http://v8.1c.ru/8.2/managed-application/cmi" xmlns:ent="http://v8.1c.ru/8.1/data/enterprise" xmlns:lf="http://v8.1c.ru/8.2/managed-application/logform" xmlns:style="http://v8.1c.ru/8.1/data/ui/style" xmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system" xmlns:v8="http://v8.1c.ru/8.1/data/core" xmlns:v8ui="http://v8.1c.ru/8.1/data/ui" xmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web" xmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows" xmlns:xen="http://v8.1c.ru/8.3/xcf/enums" xmlns:xpr="http://v8.1c.ru/8.3/xcf/predef" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.20">
'''


def uid():
    return str(uuid.uuid4())


def esc(s):
    import html
    return html.escape(str(s), quote=True)


def common_module_xml(name):
    return HEADER + f'''\t<CommonModule uuid="{uid()}">
\t\t<Properties>
\t\t\t<Name>{esc(name)}</Name>
\t\t\t<Synonym>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>{esc(name)}</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Synonym>
\t\t\t<Comment/>
\t\t\t<Global>false</Global>
\t\t\t<ClientManagedApplication>false</ClientManagedApplication>
\t\t\t<Server>true</Server>
\t\t\t<ExternalConnection>false</ExternalConnection>
\t\t\t<ClientOrdinaryApplication>false</ClientOrdinaryApplication>
\t\t\t<ServerCall>true</ServerCall>
\t\t\t<Privileged>false</Privileged>
\t\t\t<ReturnValuesReuse>DontUse</ReturnValuesReuse>
\t\t</Properties>
\t</CommonModule>
</MetaDataObject>
'''


def report_xml(name, form_name):
    return HEADER + f'''\t<Report uuid="{uid()}">
\t\t<InternalInfo>
\t\t\t<xr:GeneratedType name="ReportObject.{esc(name)}" category="Object">
\t\t\t\t<xr:TypeId>{uid()}</xr:TypeId>
\t\t\t\t<xr:ValueId>{uid()}</xr:ValueId>
\t\t\t</xr:GeneratedType>
\t\t\t<xr:GeneratedType name="ReportManager.{esc(name)}" category="Manager">
\t\t\t\t<xr:TypeId>{uid()}</xr:TypeId>
\t\t\t\t<xr:ValueId>{uid()}</xr:ValueId>
\t\t\t</xr:GeneratedType>
\t\t</InternalInfo>
\t\t<Properties>
\t\t\t<Name>{esc(name)}</Name>
\t\t\t<Synonym>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>Выборки по билету</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Synonym>
\t\t\t<Comment/>
\t\t\t<UseStandardCommands>true</UseStandardCommands>
\t\t\t<DefaultForm>Report.{esc(name)}.Form.{esc(form_name)}</DefaultForm>
\t\t\t<AuxiliaryForm/>
\t\t\t<MainDataCompositionSchema/>
\t\t\t<DefaultSettingsForm/>
\t\t\t<AuxiliarySettingsForm/>
\t\t\t<DefaultVariantForm/>
\t\t\t<VariantsStorage/>
\t\t\t<SettingsStorage/>
\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>
\t\t\t<ExtendedPresentation/>
\t\t\t<Explanation/>
\t\t</Properties>
\t\t<ChildObjects>
\t\t\t<Form>{esc(form_name)}</Form>
\t\t</ChildObjects>
\t</Report>
</MetaDataObject>
'''


def report_form_meta_xml(form_name):
    return HEADER + f'''\t<Form uuid="{uid()}">
\t\t<Properties>
\t\t\t<Name>{esc(form_name)}</Name>
\t\t\t<Synonym>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>Форма отчёта</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Synonym>
\t\t\t<Comment/>
\t\t\t<FormType>Managed</FormType>
\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>
\t\t\t<UsePurposes>
\t\t\t\t<v8:Value xsi:type="app:ApplicationUsePurpose">PlatformApplication</v8:Value>
\t\t\t</UsePurposes>
\t\t\t<ExtendedPresentation/>
\t\t</Properties>
\t</Form>
</MetaDataObject>
'''


def report_form_xml():
    return '''<?xml version="1.0" encoding="UTF-8"?>
<Form xmlns="http://v8.1c.ru/8.3/xcf/logform" xmlns:app="http://v8.1c.ru/8.2/managed-application/core" xmlns:cfg="http://v8.1c.ru/8.1/data/enterprise/current-config" xmlns:dcscor="http://v8.1c.ru/8.1/data-composition-system/core" xmlns:dcssch="http://v8.1c.ru/8.1/data-composition-system/schema" xmlns:dcsset="http://v8.1c.ru/8.1/data-composition-system/settings" xmlns:ent="http://v8.1c.ru/8.1/data/enterprise" xmlns:lf="http://v8.1c.ru/8.2/managed-application/logform" xmlns:style="http://v8.1c.ru/8.1/data/ui/style" xmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system" xmlns:v8="http://v8.1c.ru/8.1/data/core" xmlns:v8ui="http://v8.1c.ru/8.1/data/ui" xmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web" xmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.20">
\t<ReportFormType>Main</ReportFormType>
\t<AutoShowState>Auto</AutoShowState>
\t<ReportResultViewMode>Auto</ReportResultViewMode>
\t<ViewModeApplicationOnSetReportResult>Auto</ViewModeApplicationOnSetReportResult>
\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1"/>
\t<Events>
\t\t<Event name="OnCreateAtServer">ПриСозданииНаСервере</Event>
\t</Events>
\t<ChildItems>
\t\t<UsualGroup name="ГруппаПараметры" id="10">
\t\t\t<Group>Horizontal</Group>
\t\t\t<Representation>None</Representation>
\t\t\t<ShowTitle>false</ShowTitle>
\t\t\t<ExtendedTooltip name="ГруппаПараметрыРасширеннаяПодсказка" id="24"/>
\t\t\t<ChildItems>
\t\t\t\t<InputField name="НомерЗапроса" id="11">
\t\t\t\t\t<DataPath>НомерЗапроса</DataPath>
\t\t\t\t\t<Width>12</Width>
\t\t\t\t\t<ContextMenu name="НомерЗапросаКонтекстноеМеню" id="12"/>
\t\t\t\t\t<ExtendedTooltip name="НомерЗапросаРасширеннаяПодсказка" id="13"/>
\t\t\t\t</InputField>
\t\t\t\t<Button name="ВыполнитьЗапрос" id="14">
\t\t\t\t\t<Type>UsualButton</Type>
\t\t\t\t\t<DefaultButton>true</DefaultButton>
\t\t\t\t\t<CommandName>Form.Command.ВыполнитьЗапрос</CommandName>
\t\t\t\t\t<Title>
\t\t\t\t\t\t<v8:item>
\t\t\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t\t\t<v8:content>Выполнить</v8:content>
\t\t\t\t\t\t</v8:item>
\t\t\t\t\t</Title>
\t\t\t\t\t<ExtendedTooltip name="ВыполнитьЗапросРасширеннаяПодсказка" id="15"/>
\t\t\t\t</Button>
\t\t\t\t<Button name="ЗаполнитьДемо" id="16">
\t\t\t\t\t<Type>UsualButton</Type>
\t\t\t\t\t<CommandName>Form.Command.ЗаполнитьДемо</CommandName>
\t\t\t\t\t<Title>
\t\t\t\t\t\t<v8:item>
\t\t\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t\t\t<v8:content>Заполнить демо-данными</v8:content>
\t\t\t\t\t\t</v8:item>
\t\t\t\t\t</Title>
\t\t\t\t\t<ExtendedTooltip name="ЗаполнитьДемоРасширеннаяПодсказка" id="17"/>
\t\t\t\t</Button>
\t\t\t</ChildItems>
\t\t</UsualGroup>
\t\t<InputField name="ОписаниеВыборки" id="18">
\t\t\t<DataPath>ОписаниеВыборки</DataPath>
\t\t\t<Height>5</Height>
\t\t\t<HorizontalStretch>true</HorizontalStretch>
\t\t\t<MultiLine>true</MultiLine>
\t\t\t<ContextMenu name="ОписаниеВыборкиКонтекстноеМеню" id="19"/>
\t\t\t<ExtendedTooltip name="ОписаниеВыборкиРасширеннаяПодсказка" id="20"/>
\t\t</InputField>
\t\t<SpreadSheetDocumentField name="РезультатОтчета" id="21">
\t\t\t<DataPath>Результат</DataPath>
\t\t\t<TitleLocation>None</TitleLocation>
\t\t\t<ContextMenu name="РезультатОтчетаКонтекстноеМеню" id="22"/>
\t\t\t<ExtendedTooltip name="РезультатОтчетаРасширеннаяПодсказка" id="23"/>
\t\t</SpreadSheetDocumentField>
\t</ChildItems>
\t<Attributes>
\t\t<Attribute name="Отчет" id="1">
\t\t\t<Type>
\t\t\t\t<v8:Type>cfg:ReportObject.Выборки</v8:Type>
\t\t\t</Type>
\t\t\t<MainAttribute>true</MainAttribute>
\t\t</Attribute>
\t\t<Attribute name="НомерЗапроса" id="2">
\t\t\t<Title>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>Номер выборки</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Title>
\t\t\t<Type>
\t\t\t\t<v8:Type>xs:decimal</v8:Type>
\t\t\t\t<v8:NumberQualifiers>
\t\t\t\t\t<v8:Digits>3</v8:Digits>
\t\t\t\t\t<v8:FractionDigits>0</v8:FractionDigits>
\t\t\t\t\t<v8:AllowedSign>Nonnegative</v8:AllowedSign>
\t\t\t\t</v8:NumberQualifiers>
\t\t\t</Type>
\t\t</Attribute>
\t\t<Attribute name="ОписаниеВыборки" id="3">
\t\t\t<Title>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>Список выборок</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Title>
\t\t\t<Type>
\t\t\t\t<v8:Type>xs:string</v8:Type>
\t\t\t\t<v8:StringQualifiers>
\t\t\t\t\t<v8:Length>0</v8:Length>
\t\t\t\t\t<v8:AllowedLength>Variable</v8:AllowedLength>
\t\t\t\t</v8:StringQualifiers>
\t\t\t</Type>
\t\t</Attribute>
\t\t<Attribute name="Результат" id="4">
\t\t\t<Type>
\t\t\t\t<v8:Type xmlns:mxl="http://v8.1c.ru/8.2/data/spreadsheet">mxl:SpreadsheetDocument</v8:Type>
\t\t\t</Type>
\t\t</Attribute>
\t</Attributes>
\t<Commands>
\t\t<Command name="ВыполнитьЗапрос" id="30">
\t\t\t<Title>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>Выполнить</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Title>
\t\t\t<ToolTip>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>Выполнить выбранный запрос</v8:content>
\t\t\t\t</v8:item>
\t\t\t</ToolTip>
\t\t\t<Action>ВыполнитьЗапрос</Action>
\t\t</Command>
\t\t<Command name="ЗаполнитьДемо" id="31">
\t\t\t<Title>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>Заполнить демо-данными</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Title>
\t\t\t<ToolTip>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>Создать тестовые данные для выборок</v8:content>
\t\t\t\t</v8:item>
\t\t\t</ToolTip>
\t\t\t<Action>ЗаполнитьДемо</Action>
\t\t</Command>
\t</Commands>
</Form>
'''


def report_form_module_bsl():
    return '''&НаСервере
Процедура ПриСозданииНаСервере(Отказ, СтандартнаяОбработка)

\tНомерЗапроса = 1;
\tВыполнитьНаСервере();

КонецПроцедуры

&НаКлиенте
Процедура ВыполнитьЗапрос(Команда)

\tВыполнитьНаСервере();

КонецПроцедуры

&НаСервере
Процедура ВыполнитьНаСервере()

\tРезультатВызова = ВыборкиСервер.Сформировать(НомерЗапроса);
\tРезультат = РезультатВызова.ТабличныйДокумент;
\tОписаниеВыборки = РезультатВызова.Описание;
\tНомерЗапроса = РезультатВызова.Номер;

КонецПроцедуры

&НаКлиенте
Процедура ЗаполнитьДемо(Команда)

\tЗаполнитьДемоНаСервере();

КонецПроцедуры

&НаСервере
Процедура ЗаполнитьДемоНаСервере()

\tДемоДанныеСервер.ЗаполнитьДемоДанные();
\tВыполнитьНаСервере();

КонецПроцедуры
'''


def subsystem_xml(name, objects):
    content = []
    for c in objects["catalog"]:
        content.append(f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">Catalog.{esc(c["name"])}</xr:Item>')
    for d in objects["document"]:
        content.append(f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">Document.{esc(d["name"])}</xr:Item>')
    for r in objects["register"]:
        content.append(f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">InformationRegister.{esc(r["name"])}</xr:Item>')
    content.append('\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">Report.Выборки</xr:Item>')
    return HEADER + f'''\t<Subsystem uuid="{uid()}">
\t\t<Properties>
\t\t\t<Name>{esc(name)}</Name>
\t\t\t<Synonym>
\t\t\t\t<v8:item>
\t\t\t\t\t<v8:lang>ru</v8:lang>
\t\t\t\t\t<v8:content>Билет</v8:content>
\t\t\t\t</v8:item>
\t\t\t</Synonym>
\t\t\t<Comment/>
\t\t\t<IncludeHelpInContents>true</IncludeHelpInContents>
\t\t\t<IncludeInCommandInterface>true</IncludeInCommandInterface>
\t\t\t<UseOneCommand>false</UseOneCommand>
\t\t\t<Explanation/>
\t\t\t<Content>
{chr(10).join(content)}
\t\t\t</Content>
\t\t</Properties>
\t\t<ChildObjects/>
\t</Subsystem>
</MetaDataObject>
'''


def managed_application_module_bsl():
    return '''Процедура ПриНачалеРаботыСистемы()

\t// Служебные команды: /C"FillDemo;<путь к логу>" и /C"RunQueries;<путь к логу>".
\tЧасти = СтрРазделить(ПараметрЗапуска, ";");
\tЕсли Части.Количество() < 2 Тогда
\t\tВозврат;
\tКонецЕсли;

\tКоманда = Части[0];
\tПуть = Части[1];
\tЕсли Команда = "FillDemo" Тогда
\t\tПопытка
\t\t\tТекст = ДемоДанныеСервер.ЗаполнитьДемоДанные();
\t\tИсключение
\t\t\tТекст = "ОШИБКА: " + ПодробноеПредставлениеОшибки(ИнформацияОбОшибке());
\t\tКонецПопытки;
\tИначеЕсли Команда = "RunQueries" Тогда
\t\tПопытка
\t\t\tТекст = ВыборкиСервер.ПроверитьВсеЗапросы();
\t\tИсключение
\t\t\tТекст = "ОШИБКА: " + ПодробноеПредставлениеОшибки(ИнформацияОбОшибке());
\t\tКонецПопытки;
\tИначе
\t\tВозврат;
\tКонецЕсли;

\tТекстовыйДокумент = Новый ТекстовыйДокумент;
\tТекстовыйДокумент.УстановитьТекст(Текст);
\tТекстовыйДокумент.Записать(Путь, КодировкаТекста.UTF8);
\tЗавершитьРаботуСистемы(Ложь);

КонецПроцедуры
'''
