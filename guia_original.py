# TEST 9 — Guía inicial sin resolver.
import pandas as pd

df = pd.read_csv('datos_calidad_test09.csv')
print('Filas originales:', len(df))
print('Valores faltantes por columna:')
print(df.isna().sum())
print('Filas duplicadas:', df.duplicated().sum())
# TODO 1: auditar unidades de delta_valor y preservar trazabilidad.
# TODO 2: definir política explícita para faltantes, duplicados y geometría inválida.
# TODO 3: crear `delta_mm` consistente SIN usar estadísticas de validation/test.
# TODO 4: generar CSV limpio y JSON con filas detectadas/eliminadas.
# TODO 5: particionar por beam_id, registrar IDs y verificar intersección vacía.
