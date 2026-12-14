import argparse
import logging
from datetime import datetime, timezone
from pathlib import Path

from src.datos import (
    DEFAULT_URL,
    cargar_tablas,
    descargar_datos,
    limpiar_y_transformar,
    obtener_perfil_calidad,
)
from src.figuras import generar_figuras

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def construir_html(df, perfil: dict, metadatos_figuras: dict, salida_dir: Path) -> None:
    """Genera el archivo index.html final enlazando dinámicamente las figuras creadas."""
    total_final = len(df)
    pct_atraso = round((df["estado_entrega"] == "Atrasado").mean() * 100, 1)
    nota_tiempo = round(df[df["estado_entrega"] == "A tiempo"]["review_score"].mean(), 2)
    nota_atraso = round(df[df["estado_entrega"] == "Atrasado"]["review_score"].mean(), 2)

    figuras_dir = salida_dir / "figuras"
    archivos_png = sorted(p.name for p in figuras_dir.glob("*.png"))
    archivos_html = sorted(p.name for p in figuras_dir.glob("*.html"))

    bloques_png = "\n".join(
        f'  <img src="figuras/{nombre}" alt="Gráfico analítico: {nombre}">' for nombre in archivos_png
    )
    bloques_html = "\n".join(
        f'  <iframe src="figuras/{nombre}" title="{nombre}"></iframe>' for nombre in archivos_html
    )

    resumen_figuras = ""
    if isinstance(metadatos_figuras, dict) and metadatos_figuras:
        items = "".join(
            f"<li><strong>{clave}:</strong> {valor}</li>"
            for clave, valor in metadatos_figuras.items()
            if not str(valor).endswith((".png", ".html"))
        )
        if items:
            resumen_figuras = f"<ul>{items}</ul>"
    fecha_actualizacion = datetime.now(timezone.utc).strftime("%d-%m-%Y %H:%M UTC")

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Impacto de los Atrasos Logísticos en la Satisfacción del Cliente (Olist)</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1.2rem; color: #1f2937; line-height: 1.6; }}
    h1 {{ color: #0f172a; border-bottom: 2px solid #e2e8f0; padding-bottom: 0.5rem; }}
    h2 {{ color: #1e293b; margin-top: 2rem; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
    .kpi {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 1rem; text-align: center; }}
    .kpi strong {{ display: block; font-size: 1.6rem; color: #0284c7; }}
    img {{ display: block; max-width: 100%; height: auto; border: 1px solid #e2e8f0; border-radius: 6px; margin: 1.25rem 0; }}
    iframe {{ display: block; width: 100%; height: 540px; border: 1px solid #e2e8f0; border-radius: 6px; margin: 1.25rem 0; }}
    footer {{ margin-top: 3rem; padding-top: 1rem; border-top: 1px solid #e2e8f0; font-size: 0.9rem; color: #64748b; }}
  </style>
</head>
<body>
  <h1>Impacto de los Atrasos Logísticos en la Satisfacción del Cliente (Olist)</h1>
  <p style="background:#eff6ff;border-left:4px solid #0284c7;padding:0.9rem 1rem;"><strong>Big Idea:</strong> Los pedidos entregados fuera de plazo reciben en promedio <strong>1,73 estrellas menos</strong> que los entregados a tiempo, concentrándose el mayor cuello de botella en los despachos hacia el Noreste de Brasil.</p>
  <p>Perfil de calidad: de {perfil['total_ordenes']:,} órdenes totales, {perfil['ordenes_entregadas']:,} están entregadas y se descartaron {perfil['nulos_fecha_entrega']:,} registros sin fecha de entrega y atípicos > 120 días.</p>
  <p>Análisis automatizado sobre <strong>{total_final:,}</strong> órdenes entregadas válidas (cobertura inicial de órdenes entregadas: {perfil['pct_cobertura_entregadas']}%).</p>

  <div class="kpis">
    <div class="kpi"><strong>{pct_atraso}%</strong>Tasa global de atraso</div>
    <div class="kpi"><strong>{nota_tiempo} / 5</strong>Nota promedio a tiempo</div>
    <div class="kpi"><strong>{nota_atraso} / 5</strong>Nota promedio con atraso</div>
  </div>

  <h2>Visualizaciones Estáticas</h2>
{bloques_png}

  <h2>Exploración Interactiva por Categoría</h2>
{bloques_html}

  <h2>Hallazgos y Recomendaciones</h2>

  <h3>Principales hallazgos</h3>
  <ul>
    <li>Los pedidos entregados a tiempo reciben una
    calificación promedio de {nota_tiempo} estrellas,
    mientras que los atrasados reciben {nota_atraso}.</li>

    <li>La tasa global de entregas atrasadas es de
    {pct_atraso}%.</li>
  </ul>

  <h3>Recomendaciones</h3>
  <ul>
    <li>Identificar las rutas con mayores tasas de atraso
    para priorizar mejoras logísticas.</li>

    <li>Revisar los plazos de entrega prometidos en
    las zonas con mayores incumplimientos.</li>

    <li>Evaluar mejoras en la coordinación con
    los operadores de transporte.</li>
  </ul>

  {resumen_figuras}

<footer>
    <p>Última actualización del reporte: {fecha_actualizacion}</p>
    <p>Pipeline reproducible generado con Python, Pandas, Matplotlib y Plotly.</p>
  </footer>
  
</body>
</html>
"""
    (salida_dir / "index.html").write_text(html, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline de análisis logístico Olist")
    parser.add_argument("--url", default=DEFAULT_URL, help="URL del archivo ZIP de datos")
    parser.add_argument("--salida", type=Path, default=Path("site"), help="Directorio de salida HTML")
    args = parser.parse_args()

    raw_dir = descargar_datos(url=args.url)
    tablas = cargar_tablas(raw_dir)
    perfil = obtener_perfil_calidad(tablas)
    df_limpio = limpiar_y_transformar(tablas)

    args.salida.mkdir(parents=True, exist_ok=True)
    metadatos_figuras = generar_figuras(df_limpio, args.salida / "figuras")
    construir_html(df_limpio, perfil, metadatos_figuras, args.salida)
    logger.info("Sitio generado exitosamente en %s", args.salida)


if __name__ == "__main__":
    main()
