# Test 09 — Auditoría y limpieza de datos
Scarlette Vargas Guerrero

## Reproducción
Desde la carpeta del proyecto, con Python 3 y pandas:

```bash
python -m pip install -r requirements.txt
python inicio_auditoria.py
python verificar_auditoria.py
```

Entorno de comprobación: Python 3.13.5, pandas 2.2.3. El script se basa en la guía del docente (conservada en `guia_original.py`); `README_ESTUDIANTES.md` es el original. No requiere ANSYS, scikit-learn ni PyTorch.

## Política y resultados
El CSV original no se modifica. Se excluyen filas con faltantes, geometría no positiva, unidades no reconocidas y repeticiones exactas posteriores a la primera. Los registros retenidos en metros se multiplican por 1000. `delta_mm` es la única columna de deflexión; las otras unidades se indican en los encabezados (m, Pa, N; nu adimensional). `fila_csv_original` corresponde al número de línea, con encabezado en línea 1. El JSON registra los motivos y valores convertidos.

Se obtienen 67 de 71 registros, con 7 conversiones y 14 vigas. La partición por ID, con semilla 42, reserva 8/3/3 vigas. No se escala ni entrena un modelo; si se escala, estimar parámetros exclusivamente en train. Los datos son sintéticos de origen analítico con cortante, no mediciones ni resultados de MAPDL.

## Informe
Compilar `main.tex` con pdfLaTeX, BibTeX y dos pasadas adicionales de pdfLaTeX; también puede cargarse con `referencias.bib` en Overleaf. La declaración de IA está en el informe. El PDF entregado se generó desde estas fuentes. No se ha creado un repositorio remoto; si Moodle habilita el campo, publicar el proyecto y registrar la URL y el hash reales.
