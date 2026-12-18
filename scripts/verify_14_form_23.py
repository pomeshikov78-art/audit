#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Этап 23 (v23.1): независимая верификация печатных бланков единой формы (файл 14).

PDF (reportlab) и DOCX (python-docx) должны давать ровно 2 страницы A4 и содержать
канонические тексты формы. DOCX рендерится headless-LibreOffice (soffice) в PDF и
пересчитывается pymupdf — это проверяет ФАКТИЧЕСкую пагинацию, а не только явный разрыв.
Если soffice недоступен, фактическая пагинация DOCX пропускается (структурные проверки остаются).
Запуск: .venv/bin/python scripts/verify_14_form_23.py
"""
import os, io, re, json, shutil, subprocess, tempfile, zipfile, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'output')
ORG = json.load(io.open(os.path.join(HERE, 'data', 'org_form_v23.json'), encoding='utf-8'))
PDF = os.path.join(OUT, '14_Единая_форма_анкеты_Приложение_2_v23.pdf')
DOCX = os.path.join(OUT, '14_Единая_форма_анкеты_Приложение_2_v23.docx')

PASS = FAIL = 0
FAILED = []
def ck(name, cond, got=None, want=None):
    global PASS, FAIL
    if cond: PASS += 1; print('  ✔', name)
    else: FAIL += 1; FAILED.append(name); print('  ✘ %s | got=%r want=%r' % (name, got, want))

def canon_texts():
    t = [ORG['title'], 'СТОП-ФАКТОРЫ', '«КРАСНЫЕ» ВОПРОСЫ']
    t += [q['question'] for q in ORG['main']]
    t += list(ORG['sf']) + list(ORG['kv'])
    return t

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

# ---------- PDF (reportlab) ----------
import pymupdf
d = pymupdf.open(PDF)
ck('PDF: ровно 2 страницы', len(d) == 2, len(d), 2)
pt = norm(' '.join(p.get_text() for p in d))
missing = [t for t in canon_texts() if norm(t) not in pt]
ck('PDF: все канонические тексты формы', not missing, missing[:3], [])
ck('PDF: страница 1 содержит А1 и Ц6', ('Сохраняется ли потребность' in pt) and ('Обеспеченность ресурсами' in pt))
ck('PDF: страница 2 содержит Ц7 и КВ9', ('Наличие реального потребителя' in norm(d[1].get_text())) and ('Не вызвано ли продолжение' in norm(d[1].get_text())))

# ---------- DOCX структура ----------
with zipfile.ZipFile(DOCX) as z:
    dx = z.read('word/document.xml').decode('utf-8')
ck('DOCX: 1 явный разрыв страницы', len(re.findall(r'<w:br[^>]*w:type="page"', dx)) == 1)
tc_paras = [len(re.findall(r'<w:p[ >]', tc)) for tc in re.findall(r'<w:tc>.*?</w:tc>', dx, re.S)]
ck('DOCX: в каждой ячейке 1 абзац', max(tc_paras) == 1, max(tc_paras), 1)
dt = norm(re.sub(r'<[^>]+>', ' ', dx))
missing = [t for t in canon_texts() if norm(t) not in dt]
ck('DOCX: все канонические тексты формы', not missing, missing[:3], [])

# ---------- DOCX фактическая пагинация (LibreOffice) ----------
soffice = shutil.which('soffice') or shutil.which('libreoffice')
if soffice:
    tmp = tempfile.mkdtemp(prefix='form23_')
    try:
        r = subprocess.run([soffice, '--headless', '--norestore', '--convert-to', 'pdf', '--outdir', tmp, DOCX],
                           capture_output=True, timeout=180)
        produced = [os.path.join(tmp, f) for f in os.listdir(tmp) if f.endswith('.pdf')]
        ck('DOCX->PDF: конвертация выполнена', r.returncode == 0 and len(produced) == 1, r.returncode, 0)
        if produced:
            dd = pymupdf.open(produced[0])
            ck('DOCX фактическая пагинация: ровно 2 страницы', len(dd) == 2, len(dd), 2)
            p1, p2 = norm(dd[0].get_text()), norm(dd[1].get_text())
            ck('DOCX стр1: А1…Ц6, без Ц7', ('Сохраняется ли потребность' in p1) and ('Обеспеченность ресурсами' in p1) and ('Наличие реального потребителя' not in p1))
            ck('DOCX стр2: Ц7…КВ9', ('Наличие реального потребителя' in p2) and ('Не вызвано ли продолжение' in p2))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
else:
    print('  … soffice недоступен: фактическая пагинация DOCX пропущена (структурные проверки выполнены)')

print()
print('ИТОГ: %d проверок, %d ошибок' % (PASS + FAIL, FAIL))
if FAILED:
    print('ПРОВАЛЕНО:', FAILED); sys.exit(1)
print('ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ')
