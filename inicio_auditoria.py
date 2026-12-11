# TEST 9 — Auditoría y partición por viga.
# Basado en la guía inicial suministrada por el docente.
import json
import random
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent
GEOM = ['L_m', 'b_m', 'h_m']


def auditar(df):
    faltantes = df.isna().any(axis=1)
    duplicados = df.duplicated(keep='first')
    geometria = df[GEOM].le(0).any(axis=1)
    unidad_invalida = ~df['unidad_delta'].isin(['m', 'mm'])
    return {
        'faltantes': faltantes, 'duplicados': duplicados,
        'geometria_invalida': geometria, 'unidad_invalida': unidad_invalida,
    }


def filas(df, mask):
    return [{'fila_csv': int(i)+2, 'beam_id': str(df.at[i, 'beam_id']),
             'case_id': str(df.at[i, 'case_id'])} for i in df.index[mask]]


def resumen(df):
    masks = auditar(df)
    return {'filas': len(df), 'vigas': int(df.beam_id.nunique()),
            'faltantes_por_columna': {k: int(v) for k,v in df.isna().sum().items()},
            'filas_por_defecto': {k: int(v.sum()) for k,v in masks.items()},
            'unidades_delta': {str(k): int(v) for k,v in df.unidad_delta.value_counts(dropna=False).items()}}


def main():
    df = pd.read_csv(BASE/'datos_calidad_test09.csv')
    masks = auditar(df)
    rechazar = pd.DataFrame(masks).any(axis=1)
    d = df.loc[~rechazar].copy()
    convertir = d.unidad_delta.eq('m')
    conversiones = []
    for i in d.index[convertir]:
        conversiones.append({'fila_csv': int(i)+2, 'beam_id': d.at[i,'beam_id'],
                            'case_id': d.at[i,'case_id'], 'delta_original_m': float(d.at[i,'delta_valor']),
                            'delta_mm': float(d.at[i,'delta_valor']*1000)})
    d['delta_valor'] = d.delta_valor * d.unidad_delta.map({'m':1000, 'mm':1})
    d['unidad_delta'] = 'mm'
    despues = resumen(d)
    limpio = d.rename(columns={'delta_valor':'delta_mm'}).drop(columns='unidad_delta')
    limpio.insert(0,'fila_csv_original',limpio.index+2)
    assert not limpio.isna().any().any()
    assert not limpio.duplicated(subset=['beam_id','case_id']).any()
    assert limpio[GEOM].gt(0).all().all()
    assert len(limpio)+int(rechazar.sum()) == len(df)
    limpio.to_csv(BASE/'datos_limpios.csv',index=False)
    reporte = {'politica': {'faltantes':'Excluir fila sin imputar.',
                'duplicados':'Duplicado exacto en todas las columnas; conservar primera aparición.',
                'geometria_invalida':'Excluir si L_m, b_m o h_m <= 0.',
                'unidad_invalida':'Excluir si unidad_delta no es m o mm.',
                'conversion':'Multiplicar por 1000 si m; conservar valor si mm.',
                'orden':'Auditar original; excluir unión de defectos; convertir retenidas.',
                'fila_csv':'Numeración desde 1, encabezado en línea 1.'},
                'antes':resumen(df),'despues':despues,
                'filas_detectadas':{k:filas(df,v) for k,v in masks.items()},
                'filas_rechazadas':[dict(x, motivos=[k for k,v in masks.items() if v.loc[x['fila_csv']-2]]) for x in filas(df,rechazar)],
                'unidades_reconvertidas':len(conversiones),'conversiones':conversiones,
                'unidades_salida':{'L_m':'m','b_m':'m','h_m':'m','E_Pa':'Pa','P_N':'N','nu':'adimensional','delta_mm':'mm'}}
    (BASE/'reporte_calidad.json').write_text(json.dumps(reporte,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    ids=sorted(limpio.beam_id.unique().tolist())
    random.Random(42).shuffle(ids)
    # 60/20/20 aproximado por viga, no por fila.
    n=len(ids); n_train=int(n*0.6); n_val=round(n*0.2)
    if min(n_train,n_val,n-n_train-n_val)<1:
        raise ValueError('Muestra insuficiente para tres particiones no vacías.')
    grupos={'train':sorted(ids[:n_train]),'validation':sorted(ids[n_train:n_train+n_val]),'test':sorted(ids[n_train+n_val:])}
    a,b,c=map(set,grupos.values())
    cruces={'train_validation':sorted(a&b),'train_test':sorted(a&c),'validation_test':sorted(b&c)}
    assert not any(cruces.values()) and a|b|c==set(ids)
    particiones={**grupos,'semilla':42,'unidad':'beam_id','intersecciones':cruces,
        'conteos':{k:{'vigas':len(v),'filas':int(limpio.beam_id.isin(v).sum())} for k,v in grupos.items()}}
    assert sum(x['filas'] for x in particiones['conteos'].values())==len(limpio)
    (BASE/'particiones.json').write_text(json.dumps(particiones,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Filas originales:',len(df),'| Filas limpias:',len(limpio))
    print('Defectos:',reporte['antes']['filas_por_defecto'])
    print('Conversiones m a mm:',len(conversiones))
    print('Particiones:',particiones['conteos'])
    print('Intersecciones:',cruces)


if __name__=='__main__':
    main()
