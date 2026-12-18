#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Этап 24 (v24.0): перекрёстная верификация HTML ↔ Excel по числовым СФ/КВ и оверрайду.

Для набора сценариев независимо computes:
  * Excel — библиотека formulas (независимый пересчёт формул книги v23);
  * HTML  — jsdom-модель v23.0 (scripts/_cross24_html.js).
Сверяются I_A/I_C, базовая рекомендация (матрица), итоговая рекомендация (с оверрайдом СФ),
флаг выявленного СФ и перечень групповых «красных» сигналов.
Запуск: .venv/bin/python scripts/verify_cross_24.py
"""
import os, io, json, shutil, subprocess, sys
import openpyxl, formulas

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'output', '10_Чек-лист_ЭО_НИОКР_22_вопроса_v23.xlsx')
TMP = '/tmp/cross24_case.xlsx'
ROWS_A = list(range(9, 19)); ROWS_C = list(range(21, 33))
ROWS_SF = list(range(45, 50)); ROWS_KV = list(range(53, 62))
GRP, SIG = 15, 16
SF0, SFF = 48, 54
KV0, KVL = 58, 68
REC, OVR = 79, 80

PASS = FAIL = 0; FAILED = []
def ck(name, cond, got=None, want=None):
    global PASS, FAIL
    if cond: PASS += 1; print('  ✔', name)
    else: FAIL += 1; FAILED.append(name); print('  ✘ %s | got=%r want=%r' % (name, got, want))
def close(name, g, w, tol=0.01):
    ck(name, isinstance(g, (int, float)) and abs(g - w) <= tol, g, w)
def eq(name, g, w): ck(name, g == w, g, w)

def exp(a_all=None, c_all=None, sf=None, kv=None):
    return {'A': [a_all] * 10, 'C': [c_all] * 12, 'SF': sf or [5] * 5, 'KV': kv or [5] * 9}

def run(fill):
    shutil.copy(SRC, TMP)
    wb = openpyxl.load_workbook(TMP)
    for e, d in fill.items():
        ws = wb['Э%d' % e]
        for i, v in enumerate(d['A']):
            if v is not None: ws.cell(row=ROWS_A[i], column=4, value=v)
        for i, v in enumerate(d['C']):
            if v is not None: ws.cell(row=ROWS_C[i], column=4, value=v)
        for i, v in enumerate(d['SF']):
            if v is not None: ws.cell(row=ROWS_SF[i], column=3, value=v)
        for i, v in enumerate(d['KV']):
            if v is not None: ws.cell(row=ROWS_KV[i], column=3, value=v)
    wb.save(TMP)
    sol = formulas.ExcelModel().loads(TMP).finish().calculate()
    pref = "'[cross24_case.xlsx]%s'!%s"
    def get(sheet, cell):
        v = sol[pref % (sheet.upper(), cell)].value
        try: v = v[0, 0]
        except Exception: pass
        return v
    return get

SCEN = [
    ('X1 все 5, СФ/КВ=5', {1: exp(5, 5), 2: exp(5, 5), 3: exp(5, 5)}),
    ('X2 СФ1=1 у одного → оверрайд', {1: exp(5, 5, sf=[1, 5, 5, 5, 5]), 2: exp(5, 5), 3: exp(5, 5)}),
    ('X3 СФ1=2 у одного → оверрайд', {1: exp(5, 5, sf=[2, 5, 5, 5, 5]), 2: exp(5, 5), 3: exp(5, 5)}),
    ('X4 СФ1=3 у всех → не выявлен, уточнить', {1: exp(5, 5, sf=[3, 5, 5, 5, 5]), 2: exp(5, 5, sf=[3, 5, 5, 5, 5]), 3: exp(5, 5, sf=[3, 5, 5, 5, 5])}),
    ('X5 СФ1=4 у одного → не выявлен', {1: exp(5, 5, sf=[4, 5, 5, 5, 5]), 2: exp(5, 5), 3: exp(5, 5)}),
    ('X6 КВ7=1/2 у двоих → групповой; КВ8=4/5 нет', {1: exp(5, 5, kv=[5, 5, 5, 5, 5, 5, 1, 4, 5]), 2: exp(5, 5, kv=[5, 5, 5, 5, 5, 5, 2, 5, 5]), 3: exp(5, 5)}),
    ('X7 КВ7=3 у всех → уточнить, не сигнал', {1: exp(5, 5, kv=[5, 5, 5, 5, 5, 5, 3, 5, 5]), 2: exp(5, 5, kv=[5, 5, 5, 5, 5, 5, 3, 5, 5]), 3: exp(5, 5, kv=[5, 5, 5, 5, 5, 5, 3, 5, 5])}),
    ('X8 В/С + СФ → оверрайд не применяется к «с корректировкой»', {1: exp(5, 4, sf=[1, 5, 5, 5, 5]), 2: exp(5, 4), 3: exp(5, 4)}),
    ('X9 КВ1=1 единичный → не групповой', {1: exp(4, 4, kv=[1, 5, 5, 5, 5, 5, 5, 5, 5]), 2: exp(4, 4), 3: exp(4, 4)}),
    ('X10 СФ пусто → не выявлен', {1: exp(5, 5, sf=[None, 5, 5, 5, 5]), 2: exp(5, 5), 3: exp(5, 5)}),
]

def main():
    scen_json = [{'id': i + 1, 'name': name, 'fill': {str(e): d for e, d in fill.items()}} for i, (name, fill) in enumerate(SCEN)]
    io.open('/tmp/cross24_scen.json', 'w', encoding='utf-8').write(json.dumps(scen_json, ensure_ascii=False))
    excel = []
    for i, (name, fill) in enumerate(SCEN):
        # каждый сценарий — отдельный процесс: formulas накапливает память при повторных загрузках
        r = subprocess.run([sys.executable, os.path.abspath(__file__), '--worker', str(i)],
                           capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            print('worker %d failed:\n%s' % (i, r.stderr[-2000:])); sys.exit(1)
        excel.append(json.loads(r.stdout.strip().splitlines()[-1]))
        print('  … Excel сценарий %d: %s' % (i + 1, name))
    r = subprocess.run(['node', os.path.join(HERE, '_cross24_html.js')], capture_output=True, text=True, timeout=300)
    print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr[-2000:]); sys.exit(1)
    html = json.load(io.open('/tmp/cross24_html.json', encoding='utf-8'))['out']
    ck('HTML: ошибок окна нет', json.load(io.open('/tmp/cross24_html.json', encoding='utf-8'))['windowErrors'] == 0)
    for i, (name, fill) in enumerate(SCEN):
        e, h = excel[i], html[i]
        close('%s: I_A HTML==Excel' % name, h['IA'], e['IA'])
        close('%s: I_C HTML==Excel' % name, h['IC'], e['IC'])
        eq('%s: базовая рекомендация HTML==Excel' % name, h['rec0'], e['rec0'])
        eq('%s: итоговая рекомендация (оверрайд) HTML==Excel' % name, h['rec'], e['rec'])
        eq('%s: флаг СФ HTML==Excel' % name, h['sfDet'], e['sfDet'])
        eq('%s: групповые КВ HTML==Excel' % name, sorted(h['kvGroup']), sorted(e['kvGroup']))
    print()
    print('ИТОГ: %d проверок, %d ошибок' % (PASS + FAIL, FAIL))
    if FAILED:
        print('ПРОВАЛЕНО:', FAILED); sys.exit(1)
    print('ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ')

def worker(i):
    name, fill = SCEN[i]
    g = run(fill)
    kvgroup = [n for n in range(1, 10) if g('Свод', 'D%d' % (KV0 + n - 1)) == 'ГРУППОВОЙ СИГНАЛ']
    print(json.dumps({'id': i + 1, 'IA': g('Свод', 'B%d' % GRP), 'IC': g('Свод', 'C%d' % GRP),
                      'rec0': g('Свод', 'B%d' % REC), 'rec': g('Свод', 'B%d' % OVR),
                      'sfDet': g('Свод', 'B%d' % SFF) == 'СТОП-ФАКТОР ВЫЯВЛЕН', 'kvGroup': kvgroup}, ensure_ascii=False))

if __name__ == '__main__':
    if '--worker' in sys.argv:
        worker(int(sys.argv[sys.argv.index('--worker') + 1]))
    else:
        main()
