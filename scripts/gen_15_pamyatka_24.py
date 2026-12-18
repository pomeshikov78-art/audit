#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Этап 24 (v24.0): памятка эксперта по единой форме анкеты «Приложение №2».
MD + PDF (2 страницы A4). Тексты шкал и интерпретации — scripts/data/org_form_v23.json."""
import os, io, json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape

H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, '..', 'output')
D = json.load(io.open(os.path.join(H, 'data', 'org_form_v23.json'), encoding='utf-8'))
MD = os.path.join(O, '15_Памятка_эксперта_единая_форма_v24.md')
PDF = os.path.join(O, '15_Памятка_эксперта_единая_форма_v24.pdf')
import matplotlib
fd = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data', 'fonts', 'ttf')
pdfmetrics.registerFont(TTFont('S', os.path.join(fd, 'DejaVuSerif.ttf')))
pdfmetrics.registerFont(TTFont('SB', os.path.join(fd, 'DejaVuSerif-Bold.ttf')))
pdfmetrics.registerFontFamily('S', normal='S', bold='SB')

L = []
def w(s=''): L.append(s)

w('# ПАМЯТКА ЭКСПЕРТА — единая форма анкеты «Приложение №2»')
w()
w('**ЭО-НИОКР v2.2 · пакет v24.0 · приложение к методике (разделы 4–11, 22).** Форма воспроизведена по организационному скану; используется в HTML-модели, Excel-чек-листе и печатных бланках Word/PDF (файл 14).')
w()
w('## 1. Состав анкеты')
w('- **22 основных вопроса** = 10 «Актуальность» (А1–А10) + 12 «Целесообразность» (Ц1–Ц12).')
w('- **5 стоп-факторов** (СФ1–СФ5) и **9 «красных» вопросов** (КВ1–КВ9) — отдельными блоками; в индексы I_A/I_C не входят.')
w()
w('## 2. Шкала основных вопросов (1–5)')
w('- **1** — неактуально / нецелесообразно; **5** — актуально / целесообразно; 2–4 — промежуточные градации.')
w('- В электронной процедуре допускается отметка **Н/О** («не оцениваю»): это **не балл**, не приравнивается к 3 и исключается из расчёта. В печатной форме организации поля Н/О нет.')
w('- **При сомнении выбирайте меньший балл.** Комментарий к баллу приветствуется (электронные блоки).')
w('- Полнота: минимум **8 из 10** по А и **10 из 12** по Ц; Н/О не более 2 на направление, иначе индекс эксперта не рассчитывается.')
w()
w('## 3. Стоп-факторы: числовая шкала 1–5')
w('**1 — да; 2 — возможно да; 3 — неопределённо; 4 — возможно нет; 5 — нет.**')
w('- **1–2** у любого эксперта = стоп-фактор **выявлен**: авто-рекомендация «Продолжить НИОКР» понижается до «Пересмотреть»; вопрос обязательно рассматривает комиссия.')
w('- **3** = неопределённость: выносится на уточнение комиссии (не сигнал и не «нет»).')
w('- **4–5** = не выявлен. **Пустой ответ не означает «нет».**')
w()
w('## 4. «Красные» вопросы: единая шкала 1–5')
w('**1 — да; 2 — возможно да; 3 — неопределённо; 4 — возможно нет; 5 — нет.** Сигнал риска — **1–2 по всем девяти вопросам**, включая КВ7 («Есть ли реальные перспективы запуска…») и КВ8 («Будет ли результат востребован…»): отсутствие перспективы является риском.')
w('- **Групповой сигнал** — не менее **2** экспертов с ответами 1–2; единичный сигнал фиксируется как особое мнение.')
w('- **3** — уточнить на заседании; **4–5** — сигнала нет.')
w()
w('## 5. Что делает эксперт')
w('- Заполняет анкету **независимо** (раунд 1), без обсуждения с другими экспертами.')
w('- Оценивает суждением компетентного специалиста; процедура **не требует документарного подтверждения баллов** (исходные документарные формулировки скана сохранены в тексте формы, но не являются требованием к эксперту).')
w('- При сомнении — меньший балл и комментарий; разногласия обсуждаются на заседании (раунд 2), исходные оценки сохраняются.')
w()
w('## 6. Чего эксперт НЕ делает')
w('- Не выводит общий балл и не принимает решение о судьбе НИОКР — решение принимает **комиссия**.')
w('- Не меняет чужие оценки и не «подгоняет» баллы под желаемую рекомендацию.')
w('- Не трактует Н/О как 3 и пустой ответ СФ/КВ как «нет».')
w()
w('## 7. Как читаются результаты')
w('- Индексы **I_A** и **I_C** (1,00–5,00); зоны **В ≥ 4,00 · С ≥ 3,00 · Н < 3,00**; матрица 3×3 + оверрайд выявленного СФ.')
w('- Согласованность **σ**: > 1,00 — обязательное обсуждение; групповой КВ ≥ 2 — в повестку.')
w('- Слой обоснованности (ДИ, W Кендалла, jackknife, ворота G1–G5) — диагностический: показывает надёжность оценки, но не меняет рекомендацию.')
w()
w('## 8. Файлы пакета')
w('- Бланк: `14_Единая_форма_анкеты_Приложение_2_v23.pdf` / `.docx` (2 страницы A4).')
w('- Программа: `Аудит_НИОКР_интерактивная_модель.html` (v23.0); Excel: `10_Чек-лист_ЭО_НИОКР_22_вопроса_v23.xlsx`.')
w('- Методика: `11_Методика_ЭО_НИОКР_22_вопроса_v23.md` / `.docx` (v2.2, §22 — единая форма).')
w()
w('*Памятка эксперта, пакет v24.0 (этап 24). Основание: методика ЭО-НИОКР v2.2 и единая форма организации «Приложение №2».*')

io.open(MD, 'w', encoding='utf-8').write('\n'.join(L))

# PDF
st = ParagraphStyle('b', fontName='S', fontSize=9.3, leading=12.2, spaceAfter=3)
sth = ParagraphStyle('h', fontName='SB', fontSize=11, leading=13.5, spaceBefore=7, spaceAfter=4)
stt = ParagraphStyle('t', fontName='SB', fontSize=14, leading=17, spaceAfter=6, alignment=1)
stf = ParagraphStyle('f', fontName='S', fontSize=8, leading=10, textColor=colors.HexColor('#444444'))
doc = SimpleDocTemplate(PDF, pagesize=A4, leftMargin=16*mm, rightMargin=16*mm, topMargin=14*mm, bottomMargin=14*mm,
                        title='Памятка эксперта — единая форма анкеты Приложение №2')
flow = []
for line in L:
    if line.startswith('# '): flow.append(Paragraph(escape(line[2:]), stt))
    elif line.startswith('## '): flow.append(Paragraph(escape(line[3:]), sth))
    elif line.startswith('*') and line.endswith('*') and not line.startswith('**'): flow.append(Paragraph(escape(line.strip('*')), stf))
    elif line == '': flow.append(Spacer(1, 2))
    else:
        import re as _re
        txt = _re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', escape(line))
        flow.append(Paragraph(txt, st))
doc.build(flow)
print('MD:', os.path.abspath(MD), os.path.getsize(MD), 'bytes')
print('PDF:', os.path.abspath(PDF), os.path.getsize(PDF), 'bytes')
