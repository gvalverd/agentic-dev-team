# Publicación en Kaggle (HU-06)

Notebook: **Predicting is not deciding: Telco churn**. Se genera desde el código del
repositorio y se comprueba que reproduce sus métricas antes de subirlo.

| Tarea | Rol | Nivel | Validación |
|---|---|---|---|
| T31 Narrativa (`narrative.md`) | Producto | medium | secciones, juez LLM (`rubrics/publicacion.yaml`), aprobación |
| T32 Notebook (`build_notebook.py`) | Desarrollo | none | se ejecuta sin errores y las métricas coinciden (diferencia ≤ 0,001) |
| T33 Licencia y atribución (este fichero) | Cumplimiento | none | sección obligatoria y aprobación |
| T34 Subida privada (`kernel-metadata.json`) | DevOps | none | ficheros presentes, sin claves, aprobación antes de hacerlo público |

## Pasos

```bash
# 1. Generar y comprobar (desde la raíz del repositorio, con el CSV descargado)
python examples/churn/kaggle/build_notebook.py
python examples/churn/kaggle/check_notebook.py

# 2. Credenciales de Kaggle: las pones tú, nunca en el repositorio
#    Kaggle > Settings > API > Create New Token  ->  ~/.kaggle/kaggle.json  (chmod 600)
pip install kaggle

# 3. Poner tu usuario en kernel-metadata.json (sustituye KAGGLE_USERNAME)

# 4. Subir en PRIVADO y revisar en kaggle.com que se ejecuta
kaggle kernels push -p examples/churn/kaggle
kaggle kernels status KAGGLE_USERNAME/predicting-is-not-deciding-telco-churn

# 5. Cuando lo apruebes, hazlo público desde la web de Kaggle (Settings > Sharing)
#    y registra la aprobación de T34 en examples/churn/approvals.yaml
```

El notebook no necesita internet: lee el dataset adjunto
`blastchar/telco-customer-churn` desde `/kaggle/input/` y el código va copiado en
celdas.

## Licencia y atribución

- **Datos.** *Telco Customer Churn*, datos de ejemplo de IBM. En Kaggle, dataset
  `blastchar/telco-customer-churn`; también en el repositorio
  `IBM/telco-customer-churn-on-icp4d` (Apache 2.0). El notebook no redistribuye el
  fichero: usa el dataset adjunto en Kaggle. Antes de publicar, comprueba en la
  página del dataset la licencia que muestra Kaggle.
- **Código.** MIT, como el resto del repositorio.
- **Atribución en el notebook.** Se cita la fuente de los datos (IBM) y el enlace al
  repositorio.
- Pendiente de aprobación humana (T33).
