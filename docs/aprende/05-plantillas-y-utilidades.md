# 5. Plantillas y utilidades sin IA

## Por qué

En proyectos de datos e IA la arquitectura casi siempre es la misma: ingesta,
validación, entrenamiento con comparación, API, herramienta MCP, tests. Generarla
cada vez con un modelo es caro y produce variaciones que luego hay que revisar.
Una plantilla probada lo hace en segundos, sin tokens y sin sorpresas.

## Las plantillas se extraen, no se inventan

`scripts/make_template.py` toma el proyecto de churn, que ya funciona y tiene sus
tests en verde, y lo convierte en `templates/ml_tabular`:

- cambia el nombre del paquete por `{{ package }}` (sintaxis de **Jinja**);
- añade `.j2` a los ficheros de texto;
- se niega a convertir si el código ya contiene sintaxis de Jinja.

El ejecutor de plantillas (`render_template` en `src/agentic_team/executors/core.py`)
hace lo inverso y **no sobrescribe** una carpeta que ya tenga contenido.

Lo que cambia de un caso a otro está en `project.yaml`: columnas, variable
objetivo, atributos sensibles, supuestos de negocio. Lo específico (el contrato
Pydantic de la API) lo adapta después un modelo mediano: plantilla + adaptación.

## Utilidades deterministas

| Utilidad | Qué hace | Cómo |
|---|---|---|
| `utils/complexity.py` | Señala funciones largas o ramificadas | Árbol sintáctico de Python (`ast`) |
| `utils/deps.py` | Versión mínima y licencia de cada dependencia | `tomllib` + `importlib.metadata` |
| validador `conventional_commits` | Formato de los commits | expresión regular sobre `git log` |
| validador `regex_absent` | Secretos en el código | expresiones regulares |

## Pruébalo

```bash
python scripts/make_template.py
python -c "from pathlib import Path; from agentic_team.executors.core import render_template; \
print(render_template('ml_tabular', Path('/tmp/demo'), {'project':'demo','package':'demo'}, Path('.').resolve()))"
cd /tmp/demo && pip install -e . && pytest -q
```
