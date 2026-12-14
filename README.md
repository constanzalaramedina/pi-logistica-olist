# Impacto de los Atrasos Logísticos en la Satisfacción del Cliente (Olist)

**Big Idea:** Los pedidos entregados fuera de plazo reciben, en promedio, una calificación 1,73 estrellas menor que aquellos entregados a tiempo, lo que refleja la importancia de cumplir con las fechas de entrega para la satisfacción del cliente.

🔗 **Página publicada:** https://constanzalaramedina.github.io/pi-logistica-olist/

---

## 2. Estado del Pipeline

![Pipeline](https://github.com/constanzalaramedina/pi-logistica-olist/actions/workflows/pipeline.yml/badge.svg)

---

## 3. Audiencia y Decisión

* **Audiencia:** Gerencia de Operaciones, Transporte y Servicio al Cliente de un marketplace de comercio electrónico.
* **Decisión que apoya:** Identificar las rutas interestatales y categorías de productos críticas donde renegociar contratos con operadores logísticos (3PL), ajustar promesas de entrega o implementar centros de consolidación regional (*cross-docking*) para reducir la tasa de atrasos.

---

## 4. Cómo Reproducir

El proyecto está configurado para ejecutarse tanto en **GitHub Codespaces** como en entorno local con **Python 3.12**:

1. Clonar el repositorio e instalar dependencias:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # En Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Ejecutar pipeline, linter y pruebas:
   ```bash
   PYTHONPATH=. python src/pipeline.py --salida site
   ruff check .
   pytest
   ```
   
## 5. Estructura del Proyecto

La siguiente estructura muestra la organización de los archivos y cartas utilizados para el análisis, las pruebas, la automatización y la publicación de resultados.

```text

├── .github/workflows/pipeline.yml  # Automatización CI/CD y despliegue a GitHub Pages
├── data/                           # Caché local de descarga (ignorada por Git)
├── notebooks/exploracion.ipynb     # Análisis exploratorio inicial (sin salidas)
├── src/
│   ├── datos.py                    # Descarga con caché, perfil de calidad y limpieza
│   ├── figuras.py                  # Generación de gráficos estáticos (PNG) e interactivo (HTML)
│   └── pipeline.py                 # Punto de entrada CLI y construcción de site/index.html
├── tests/
│   └── test_datos.py               # Pruebas unitarias con pytest
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## 6. Datos y Limitaciones

**Fuente:** Brazilian E-Commerce Public Dataset by Olist (órdenes históricas 2016–2018).

**Licencia:** Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0).

**Frecuencia de actualización:** Conjunto histórico cerrado; el pipeline verifica y regenera el reporte semanalmente mediante GitHub Actions.

**Limitaciones conocidas:** Los datos están anonimizados y carecen de costos operativos internos del transportista; el análisis se circunscribe a órdenes con estado delivered y fechas válidas dentro de un rango de 120 días.

## 7. Equipo, Contribuciones y Uso de IA

| Integrante | Rol | Pull Requests Principales |
| :--- | :--- | :--- |
| Constanza Lara | Arquitectura de datos, limpieza y tests | PR #1 (datos.py), PR #5 (test_datos.py) |
| Maira Carvacho | Análisis exploratorio y perfil de calidad | PR #2 (exploracion.ipynb) |
| Fernanda Nahuelpan | Visualización y diseño narrativo | PR #3 (figuras.py) |
| Carla Sanhueza | Automatización CI/CD, GitHub Pages y documentación | PR #10 (mejoras del README.md), PR #12 (optimización de GitHub Actions y actualización de pipeline.py) |


### Uso de Inteligencia Artificial

Durante el desarrollo del proyecto se utilizó Microsoft Copilot como herramienta de apoyo para la documentación técnica, revisión de código Python y configuración del pipeline de GitHub Actions.

Las modificaciones realizadas fueron revisadas y validadas mediante las comprobaciones automáticas del repositorio.


## Verificación Rápida del Entorno

Para validar calidad de código, ejecutar pruebas unitarias y regenerar el sitio HTML localmente:

```bash
ruff check .
pytest
python -m src.pipeline --salida site
```

## Checklist de Entrega y Reproducibilidad

- **Código y estilo:** `ruff check .`
- **Pruebas unitarias:** `pytest`
- **Generación de sitio HTML:** `python -m src.pipeline --salida site`
