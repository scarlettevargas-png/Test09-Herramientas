"""Contraste independiente mediante csv y Decimal, sin usar pandas."""
import csv
import json
from decimal import Decimal
from pathlib import Path

base=Path(__file__).resolve().parent
with (base/'datos_calidad_test09.csv').open(newline='',encoding='utf-8') as f:
    original=list(csv.DictReader(f))
with (base/'datos_limpios.csv').open(newline='',encoding='utf-8') as f:
    limpio=list(csv.DictReader(f))
r=json.loads((base/'reporte_calidad.json').read_text(encoding='utf-8'))
p=json.loads((base/'particiones.json').read_text(encoding='utf-8'))
vistos=set(); esperadas={}; rechazadas=set(); n_conv=0
for n,row in enumerate(original,2):
    key=tuple(row.values()); repetida=key in vistos; vistos.add(key)
    if repetida or any(not v.strip() for v in row.values()) or any(Decimal(row[k])<=0 for k in ('L_m','b_m','h_m')) or row['unidad_delta'] not in ('m','mm'):
        rechazadas.add(n); continue
    factor=1000 if row['unidad_delta']=='m' else 1
    esperadas[n]=Decimal(row['delta_valor'])*factor
    n_conv+=factor==1000
assert rechazadas=={x['fila_csv'] for x in r['filas_rechazadas']}
assert len(original)==r['antes']['filas'] and len(limpio)==len(esperadas)==r['despues']['filas']
assert n_conv==r['unidades_reconvertidas']
assert len({(x['beam_id'],x['case_id']) for x in limpio})==len(limpio)
assert {int(x['fila_csv_original']) for x in limpio}==set(esperadas)
for row in limpio:
    n=int(row['fila_csv_original']); orig=original[n-2]
    assert abs(Decimal(row['delta_mm'])-esperadas[n])<=Decimal('1e-12')
    for k in ('beam_id','case_id','origen'): assert row[k]==orig[k]
    for k in ('L_m','b_m','h_m','E_Pa','P_N','nu'): assert Decimal(row[k])==Decimal(orig[k])
    assert all(row.values())
a,b,c=(set(p[k]) for k in ('train','validation','test'))
assert not(a&b or a&c or b&c)
assert a|b|c=={x['beam_id'] for x in limpio}
for k in ('train','validation','test'):
    assert p['conteos'][k]['filas']==sum(x['beam_id'] in p[k] for x in limpio)
print('OK: filas, exclusiones, conversiones, campos conservados y particiones verificadas.')
