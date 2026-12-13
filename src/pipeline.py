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
    """Genera el archivo index.html final con Big Idea, perfil de calidad, figuras, hallazgos y fecha."""
    total_final = len(df)
    descartadas_atipicas = perfil["ordenes_entregadas"] - perfil["nulos_fecha_entrega"] - total_final
    pct_atraso = round((df["estado_entrega"] == "Atrasado").mean() * 100, 1)
    nota_tiempo = round(df[df["estado_entrega"] == "A tiempo"]["review_score"].mean(), 2)
    nota_atraso = round(df[df["estado_entrega"] == "Atrasado"]["review_score"].mean(), 2)
    fecha_actualizacion = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    t1 = metadatos_figuras.get("titulo_1", "Comparación de satisfacción según cumplimiento de entrega")
    t2 = metadatos_figuras.get("titulo_2", "Evolución mensual de la tasa de atraso")
    t3 = metadatos_figuras.get("titulo_3", "Estados de Brasil con mayor tasa de atraso")
    caida = metadatos_figuras.get("caida_estrellas", "0")
    peor_est = metadatos_figuras.get("peor_estado", "N/A")
    peor_pct = metadatos_figuras.get("peor_estado_pct", "0%")

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Impacto de los Atrasos Logísticos en la Satisfacción del Cliente (Olist)</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1.2rem; color: #1f2937; line-height: 1.6; }}
    h1 {{ color: #0f172a; border-bottom: 2px solid #e2e8f0; padding-bottom: 0.5rem; }}
    h2 {{ color: #1e293b; margin-top: 2.2rem; }}
    .big-idea {{ background: #eff6ff; border-left: 4px solid #0284c7; padding: 1rem 1.2rem; border-radius: 4px; margin: 1.2rem 0; font-size: 1.05rem; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
    .kpi {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 1rem; text-align: center; }}
    .kpi strong {{ display: block; font-size: 1.6rem; color: #0284c7; }}
    .box {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 1.2rem; margin: 1rem 0; }}
    img {{ display: block; max-width: 100%; height: auto; border: 1px solid #e2e8f0; border-radius: 6px; margin: 1.25rem 0; }}
    iframe {{ display: block; width: 100%; height: 540px; border: 1px solid #e2e8f0; border-radius: 6px; margin: 1.25rem 0; }}
    footer {{ margin-top: 3rem; padding-top: 1rem; border-top: 1px solid #e2e8f0; font-size: 0.9rem; color: #64748b; }}
  </style>
</head>
<body>
  <h1>Impacto de los Atrasos Logísticos en la Satisfacción del Cliente (Olist)</h1>

  <div class="big-idea">
    <strong>Big Idea:</strong> Cumplir con la fecha prometida de entrega es el factor operativo más determinante de la reputación en el marketplace: los atrasos reducen en <strong>{caida} estrellas</strong> la calificación promedio del cliente (de {nota_tiempo} a {nota_atraso}) y concentran su mayor incidencia en estados del Noreste como <strong>{peor_est} ({peor_pct})</strong>.
  </div>

  <div class="kpis">
    <div class="kpi"><strong>{pct_atraso}%</strong>Tasa global de atraso</div>
    <div class="kpi"><strong>{nota_tiempo} / 5</strong>Nota promedio a tiempo</div>
    <div class="kpi"><strong>{nota_atraso} / 5</strong>Nota promedio con atraso</div>
    <div class="kpi"><strong>{peor_est} ({peor_pct})</strong>Estado más crítico</div>
  </div>

  <h2>1. Perfil de Calidad y Limpieza de Datos</h2>
  <div class="box">
    <ul>
      <li><strong>Cobertura inicial:</strong> {perfil['total_ordenes']:,} órdenes históricas (2016–2018), de las cuales {perfil['ordenes_entregadas']:,} ({perfil['pct_cobertura_entregadas']}%) tienen estado <code>delivered</code>.</li>
      <li><strong>Tratamiento de valores faltantes:</strong> Se excluyeron {perfil['nulos_fecha_entrega']:,} órdenes entregadas sin fecha efectiva de recepción registrada.</li>
      <li><strong>Control de valores atípicos:</strong> Se descartaron {max(descartadas_atipicas, 0):,} registros con tiempos de tránsito inválidos (≤ 0 días) o extremos (> 120 días), conservando <strong>{total_final:,} órdenes válidas</strong> para el análisis.</li>
    </ul>
  </div>

  <h2>2. Análisis Visual</h2>
  <img src="figuras/fig1_satisfaccion.png" alt="{t1}">
  <img src="figuras/fig2_tendencia.png" alt="{t2}">
  <img src="figuras/fig3_territorial.png" alt="{t3}">

  <h3>Exploración Interactiva por Categoría de Producto</h3>
  <iframe src="figuras/fig4_interactiva.html" title="Relación entre flete, tasa de atraso y satisfacción por categoría"></iframe>

  <h2>3. Hallazgos y Recomendación Operativa</h2>
  <div class="box">
    <p><strong>Hallazgos clave:</strong></p>
    <ul>
      <li><strong>Penalización severa por incumplimiento:</strong> La satisfacción cae {caida} estrellas cuando el pedido supera la fecha estimada, confirmando que la puntualidad pesa más que el costo del flete en la percepción del cliente.</li>
      <li><strong>Asimetría territorial:</strong> Los despachos interestatales hacia el Noreste y Norte presentan las tasas más altas de retraso, lideradas por <strong>{peor_est} ({peor_pct})</strong>, junto con picos estacionales críticos observados en la serie mensual.</li>
    </ul>
    <p><strong>Recomendación para Gerencia de Operaciones y Transporte:</strong></p>
    <p>Renegociar acuerdos de nivel de servicio (SLA) con operadores logísticos (3PL) en los 5 estados con mayor tasa de atraso, ajustar dinámicamente las promesas de entrega en rutas interestatales largas y activar alertas preventivas en categorías de alto flete cuando un envío supere el 80 % de su plazo estimado.</p>
  </div>

  <footer>
    <p><strong>Fuentes y licencia:</strong> Brazilian E-Commerce Public Dataset by Olist (2016–2018), licencia <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>.</p>
    <p><strong>Última actualización del pipeline:</strong> {fecha_actualizacion}</p>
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